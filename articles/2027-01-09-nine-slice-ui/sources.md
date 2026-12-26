# 来源与图示权利

- [Godot NinePatchRect 官方文档](https://docs.godotengine.org/en/stable/classes/class_ninepatchrect.html)：patch margins、伸缩/平铺/Tile Fit 的接口含义。
- [UIKit resizableImage](https://developer.apple.com/documentation/uikit/uiimage/resizableimage%28withcapinsets%3Aresizingmode%3A%29)、[SwiftUI resizable](https://developer.apple.com/documentation/swiftui/image/resizable%28capinsets%3Aresizingmode%3A%29)、[Android Drawable resources](https://developer.android.com/guide/topics/resources/drawable-resource.html)、[Android Studio 9-patch 工具](https://developer.android.com/studio/write/draw9patch)：实际框架的九切/可伸缩位图API；本文未复制官方文档配图或大段原文。
- experiment.py：AI辅助的原创软件图像实验，Pillow 绘制64×48 RGBA面板；分割、双线性缩放、原像素复制角块计数，多尺寸与平铺对照，严格正的中心尺寸条件；measurement JSON与NPZ保存实际数据，panel-source.png为原创美术源纹理，无游戏素材或截图。
- godot-probe.gd/run-godot-probe.sh：在已有 Godot 4.8-stable (official) 的 Linux 环境启动临时 headless 项目，使用真实 NinePatchRect 节点设四边16，读最小值32×32及实际 size；无头 dummy 渲染器不进行像素捕获，godot-measurements.json 为实际结果。上游游戏引擎仍依原许可，本文只提供调用代码，未复制或打包引擎。
- 7幅图由软件实际图像、源坐标示意和Godot实际布局数值程序绘制。原创正文、代码、图板与图片采用仓库CC BY 4.0内容许可，Noto CJK字体用于排版。
