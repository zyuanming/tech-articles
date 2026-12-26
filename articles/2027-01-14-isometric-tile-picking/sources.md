# 资料、实验和素材许可
- [Godot TileSet](https://docs.godotengine.org/en/stable/classes/class_tileset.html)：ISOMETRIC 形状、DIAMOND_DOWN 布局中两个地图轴下右、下左；其他布局和 offset axis 不宜直接套用本文公式。
- [Godot TileMapLayer](https://docs.godotengine.org/en/stable/classes/class_tilemaplayer.html)：map_to_local 返回格中心并忽略单独纹理偏移，local_to_map 的输入是局部点，以及 to_local 转换。
- [Godot CanvasItem](https://docs.godotengine.org/en/stable/classes/class_canvasitem.html#class-canvasitem-method-get-local-mouse-position)：局部鼠标坐标方法。
- 实际 Godot 4.8 stable official (6b1d9928d) headless，project.godot 与 probe.gd 自编。cd 到文章目录运行 godot --headless --path . --script probe.gd 生成 godot-results.json；python experiment.py 独立计算输出 measurements.json。121 格中心、484 点、4 个额外坐标及变换输入实际返回，未测试共享边界的精确取舍、真实窗口输入或 GPU 图形渲染。未标记瓦片/美术素材为引擎对象实拍。
- map、axes、forward、inverse、bbox、engine、transform 均为依据实际坐标、数学结构与实证数据自行绘制的原创图。地砖是教学软件图示，不使用商用游戏或 Godot UI 截图。Noto CJK 字体仅用于图中文字。
- 正文、原创素材按本库 CC BY 4.0；AI 辅助资料研究、代码、绘图和文章编辑。
