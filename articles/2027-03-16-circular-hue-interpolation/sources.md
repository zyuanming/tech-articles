# 来源与图像说明

- W3C CSS Color Module Level 4，2026-12-07 Candidate Recommendation Draft，[固定版本](https://www.w3.org/TR/2026/CRD-css-color-4-20261207/)。参见 sRGB、HSL、Powerless Color Components §4.4.1、Color Interpolation §§13.4、13.6.1–13.6.4。本文对shorter/longer/increasing/decreasing使用规范的角度差方向规则；180°平局保留原方向，相同端点的longer取+360°。明确输入角度归一到0（含）至360（不含）。未复制规范图片或实现全文CSS插值，本文渐变仅不透明颜色，S、L等分量普通插值，自动转换中被识别为无效的色相必须成为missing分量，手动指定的无效分量仍正常参与插值，实际缺失分量按§13.4借用另一端；示例仅说明明确无固有色相的端点处理。sRGB线性光转换用标准分段传递函数。
- Python [colorsys](https://docs.python.org/3/library/colorsys.html) 标准库官方文档；独立用于HLS/HSV转换和RGB→HSV的交叉核验，HLS的参数顺序与HSL不同。
- 数值模型：`experiment.py` 内部用显式C、60°扇区、X、m计算HSL/HSV的编码sRGB，最终使用NumPy round-to-nearest-even将通道乘255转换为RGB8（因此0.5×255舍入成128）。主色条使用257个等距采样点；所有129600对整数角度的四种方向规则用独立枚举整圈偏移校验，2048组三分量（2000固定随机及48边界）用独立colorsys参考。两种RGB插值分别为编码sRGB及线性光RGB后重新编码，不模拟感知均匀性、观看适应或印刷/显示器实测。

## 公开照片及实际衍生图

- `originals/photos/rose.jpg`：[Red Flower rose.jpg](https://commons.wikimedia.org/wiki/File:Red_Flower_rose.jpg)，作者 **Omina006**，2024-05-03，作者自有作品，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。[下载JPEG原件](https://upload.wikimedia.org/wikipedia/commons/b/bb/Red_Flower_rose.jpg)，2160×3840，1,211,499字节，SHA-1 `25ec2ff168d1bb4bcd3ff8402466a18c70d3fb54` 与原站文件页记录一致，SHA-256 `8f03752a7347c01d36cc965f59206f27e3283010d894ee1573c6750401118c21`。下载后原文件字节未修改，正文直接引用，无另存重复图；无ICC配置文件，实验明确假设解码RGB为sRGB编码值。
- `assets/15.png`、`16.png`、`17.png`、`18.png`：在上述CC0照片上真实处理，按原件xyxy裁剪[1000,1050,1900,1680)，LANCZOS缩小到360×252；转换HSV、阈值选择（S≥0.35,V≥0.12,圆周红色距离≤25°）、绘制掩膜及色相分布、选中像素H增加120°后取模，S V未更改，未选中69308像素的输入输出RGB字节完全相同。它们是原始照片数值衍生结果而非重新生成照片，颜色不是色度实测、实际物体颜色或语义分割标签。
- `assets/01.png` 至 `assets/13.png` 为原创色彩数值模型、圆弧示意和实际色带；全部18正文图的职责、尺寸见 `figure-metadata.json`。来源原图、实际衍生和原创数值图明确区分。

生成环境：Python、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK字体。`results.json` 保存独立验证和原始处理记录。原创文字及实验绘图按仓库正文许可CC BY 4.0，CC0原照片保留其原许可。
