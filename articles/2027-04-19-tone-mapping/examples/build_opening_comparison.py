"""A deterministic synthetic luminance scene; no photographs or HDR display.
Run with Pillow and NumPy. Both panels use exactly the same linear scene.
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from tone import code8, clamp01, reinhard

W, H = 800, 320

def make_scene():
    rng = np.random.default_rng(17)
    noise = np.zeros((H, W), dtype=np.float32)
    for height, weight in [(5, .48), (12, .27), (26, .15), (55, .07), (110, .03)]:
        grid = rng.random((height, int(height * W / H))).astype("float32")
        noise += weight * np.asarray(Image.fromarray(grid).resize((W,H), Image.Resampling.BICUBIC))
    y, x = np.mgrid[0:H, 0:W]
    # A bright outdoor view with cloud banks and a dark interior window frame.
    clouds = np.clip((noise - .27) / .46, 0, 1)
    cloud_shape = np.clip((clouds - .30) * 2.5, 0, 1)
    sky = 1.15 + .30 * (1 - y / H) + 14.55 * cloud_shape ** 2
    sky = np.clip(sky, 1.0, 16.)
    # The frame lies inside the window scene, not on top of the encoded images.
    frame = (x < 34) | (x >= W - 34) | (y < 26) | (y >= H - 34) | (abs(x - W//2) < 10)
    sky[frame] = .18 + .04 * np.sin(y[frame] / 19) ** 2
    return sky, frame

def encode(scene, curve):
    return np.asarray([code8(curve(float(v))) for v in scene.flat], dtype=np.uint8).reshape(scene.shape)

def build(out):
    scene, frame = make_scene()
    clip, mapped = encode(scene, clamp01), encode(scene, reinhard)
    assert np.all(clip[~frame] == 255)
    assert len(np.unique(mapped[~frame])) >= 25
    assert clip.shape == mapped.shape
    assert [code8(clamp01(v)) for v in (2, 8, 16)] == [255,255,255]
    assert [code8(reinhard(v)) for v in (2, 8, 16)] == [213,242,248]
    canvas = Image.new("RGB", (840, 790), "#f4f5f6")
    draw = ImageDraw.Draw(canvas)
    font_path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    font = ImageFont.truetype(font_path, 32, index=2)
    for y, label, pixels in [(12,"A  直接截断：窗外一片白",clip),
                              (405,"B  色调映射：保留云的明暗",mapped)]:
        assert draw.textlength(label, font=font) <= W
        draw.text((20,y), label, font=font, fill="#18212b")
        canvas.paste(Image.fromarray(pixels).convert("RGB"), (20,y+55))
    canvas.save(out, optimize=True)
    metadata = out.parent.parent / "examples" / "figure-metadata.json"
    old = json.loads(metadata.read_text()) if metadata.exists() else []
    row = {"path": "assets/" + out.name, "width": canvas.width,
           "height": canvas.height, "min_label_px": 32,
           "effective_min_at_354px": round(32 * 354 / canvas.width, 2),
           "purpose": "同一合成窗景直接截断与 Reinhard 映射的视觉差异",
           "identity": "原创二维灰度教学示意（非照片、非 HDR 显示实测）"}
    old = [r for r in old if r["path"] != row["path"]]
    metadata.write_text(json.dumps([row] + old, ensure_ascii=False, indent=1) + "\n")

if __name__ == "__main__":
    build(Path(__file__).resolve().parent.parent / "assets" / "00-window-comparison.png")
