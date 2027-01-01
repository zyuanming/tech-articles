# 来源、许可与验证

- Unicode Consortium, Josh Hadley (editor), [UAX #29 Unicode Text Segmentation, revision 47](https://www.unicode.org/reports/tr29/tr29-47.html), Unicode 17.0.0 (2025-08-17)，尤其§3.1.1默认扩展字素簇规则、§2 conformance与§6实现注记。规则编号/Unicode属性为标准事实；本篇独立改写讲解、程序与图。
- 四份官方17.0.0数据，经原网站直接下载到临时目录，全部重新检查SHA256：
  - [GraphemeBreakProperty.txt](https://www.unicode.org/Public/17.0.0/ucd/auxiliary/GraphemeBreakProperty.txt)：d6b51d1d2ae5c33b451b7ed994b48f1f4dc62b2272a5831e7fd418514a6bae89
  - [DerivedCoreProperties.txt](https://www.unicode.org/Public/17.0.0/ucd/DerivedCoreProperties.txt)：24c7fed1195c482faaefd5c1e7eb821c5ee1fb6de07ecdbaa64b56a99da22c08
  - [emoji-data.txt](https://www.unicode.org/Public/17.0.0/ucd/emoji/emoji-data.txt)：2cb2bb9455cda83e8481541ecf5b6dfda66a3bb89efa3fa7c5297eccf607b72b
  - [GraphemeBreakTest.txt](https://www.unicode.org/Public/17.0.0/ucd/auxiliary/GraphemeBreakTest.txt)：e2d134d2c52919bace503ebb6a551c1855fe1a1faec18478c78fff254a1793ec，766非注释测试行，1990标量、2756候选位置（含端点）、1224内部候选位置，全部实际通过。
- 上述数据文件著作权 © 2025 Unicode, Inc.；文件自带版权及许可指引。许可参见 [Unicode Terms of Use](https://www.unicode.org/terms_of_use.html) 与 [Unicode License V3](https://www.unicode.org/license.txt)，可在保留适用版权许可说明的条件下使用数据。四份原始文件未复制进仓库，临时下载文件保留原有版权声明与指向完整许可的链接（未额外下载完整许可文件）；程序需自行下载，JSON仅记录独立实验统计、人工案例的码点与哈希，未重发表官方测试行。20原创图均为人工示例、实际边界和计数图，无第三方字体字形截屏或排版引擎运行结果。
- Swift 官方 [Strings and Characters](https://docs.swift.org/swift-book/LanguageGuide/StringsAndCharacters.html)、[Character](https://docs.swift.org/latest/documentation/swift/character/)、[String](https://docs.swift.org/main/documentation/swift/string/)。支持Character与扩展字素簇关系、unicodeScalars/UTF-8/UTF-16视图及String.Index语义。本环境无Swift，因此Swift例为官方文档所述语义，Python验证17.0.0的数学分割与编码长度；不保证所有Swift/系统版本逐例相同。
- 实际Python 3、NumPy、Pillow、Matplotlib；默认扩展边界教学实现，无词句行分割、语言定制、生产性能或字体塑形承诺。AI辅助研究、写作、原创示意及程序，真实运行。
- 核心去重：开稿440篇已有UTF-8字节边界、piece table文本缓冲、字符串匹配等；它们主要解释编码、字符串储存及搜索。本篇只将字节视作坐标层之一，核心为Unicode默认扩展字素的规则优先级、语言与emoji上下文及编辑偏移。前置数字位置和文本编码，贯穿分解重音退格和混合文本偏移映射，读者可独立验证标准数据。不能推出所有平台退格策略、字形数量或字体支持。
