# 来源与实验

- Basler [Electronic Shutter Types](https://docs.baslerweb.com/electronic-shutter-types)：全局与卷帘电子快门各行曝光时序、逐行不同开始/结束、运动物体形变；[Line Source](https://docs.baslerweb.com/line-source) Flash Window：最后行起曝和第一行结束之间才有全部行共同曝光的时间窗口。本文使用抽象行起曝间隔，并不描述任何真实型号的确切读出/曝光机制或时序。
- Richmilliron [Turboprop Rolling Shutter](https://commons.wikimedia.org/wiki/File:Turboprop_Rolling_Shutter.jpg)，2011-08-09，CC BY-SA3.0，[EXIF记录iPhone3GS与1/1335秒]；不是本次测量。
- Arjot [Rolling shutter.jpg](https://commons.wikimedia.org/wiki/File:Rolling_shutter.jpg)，2020-06-09，CC BY-SA4.0；智能手机拍吊扇，作者标为示例，未确认具体时序。
- BrayLockBoy [Afton Down](https://commons.wikimedia.org/wiki/File:Rolling_Shutter_Effect_at_Afton_Down%2C_21_August_2018.jpg)，2018-08-21，CC BY-SA4.0，作者称从行驶车辆拍摄；页面自述车速与EXIF速度字段有矛盾，因此正文不引述速度。文件有paint.net软件字段，保留Commons发布版本而非声称相机原片；未反演速度或扫描方向。
- Kalleboo [Lightning rolling shutter](https://commons.wikimedia.org/wiki/File:Lightning_rolling_shutter.jpg)，EXIF 2006-08-15，CC BY-SA3.0。仅展示一段亮度改变；原图上传版均未修改。来源、权利、尺寸和SHA256见figure-metadata.json。
- 模型实际Python/NumPy 360×240、第一到最后行起曝差20ms，Δt=20ms/239；每行曝光1ms（对照10ms），全局曝光选扫描中点开始，用41个等距子区间中点平均。横移V5000px/s、起始x80、宽24px；顶底中点分别82.5/182.5，扫描改5ms则差25，曝光跨度50/5，与整图形变不同。风扇2D固定半径100、三片角宽0.26rad、5或20圈/s，首末中点角差36/144°，非真实物体/相机。瞬间光脉冲12ms、每行4ms半开时间窗，逐行有效96–143（48行），全局10–14ms均有效。未测真实拍摄。experiment.json记录输出数组散列、选中行及参数，render.py实跑。11原创新模型图、4张真照片，共15张。正文原创CC BY 4.0，不改变第三方权利；AI辅助素材检索、文字图表，模拟数值实际执行。
