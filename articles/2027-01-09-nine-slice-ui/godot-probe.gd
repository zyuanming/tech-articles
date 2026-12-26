extends SceneTree

func _initialize():
    call_deferred("probe")

func probe():
    var image = Image.load_from_file("res://panel-source.png")
    var patch = NinePatchRect.new()
    patch.texture = ImageTexture.create_from_image(image)
    patch.patch_margin_left = 16
    patch.patch_margin_top = 16
    patch.patch_margin_right = 16
    patch.patch_margin_bottom = 16
    root.add_child(patch)
    var cases = []
    for target in [Vector2(240, 100), Vector2(24, 100), Vector2(32, 100), Vector2(33, 33)]:
        patch.size = target
        cases.append({"requested":[int(target.x),int(target.y)], "actual":[int(patch.size.x),int(patch.size.y)]})
    var minimum = patch.get_minimum_size()
    var result = {"engine":Engine.get_version_info().string, "mode":"headless dummy renderer; no pixel capture", "min_size":[int(minimum.x),int(minimum.y)], "cases":cases}
    print("PROBE_JSON:" + JSON.stringify(result))
    patch.queue_free()
    quit()
