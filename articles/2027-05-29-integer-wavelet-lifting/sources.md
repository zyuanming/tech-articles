# 出处、实验、图片及实现边界

- [ITU-T T.800 (06/2019), Information technology – JPEG 2000 image coding system: Core coding system](https://www.itu.int/rec/T-REC-T.800-201906-S/en)，[标准PDF](https://www.itu.int/rec/dologin_pub.asp?id=T-REC-T.800-201906-S%21%21PDF-E&lang=f&type=items#page=129)，尤其关于整样本对称延拓、参考网格坐标及 5/3 可逆小波提升、9/7 不可逆小波的规定。本文独立手算及实现零起点的一维公式，二维自行采用先行后列的教学程序，不宣称实现标准JPEG 2000码流或任意坐标相位的位兼容。
- [OpenJPEG src/lib/openjp2/dwt.c](https://github.com/uclouvain/openjpeg/blob/master/src/lib/openjp2/dwt.c) 的可逆5/3正逆计算、边界端值、cas奇偶相位和单元素分支；[OpenJPEG编码器说明](https://github.com/uclouvain/openjpeg/wiki/DocJ2KCodec) 支持实际可逆5/3作为无损编码配置之一。本文未复制实现源码，未进行完整JP2编码或性能测试。
- 真实照片：United States Coast Guard, [USCGJones Point 2.jpg](https://commons.wikimedia.org/w/index.php?title=File:USCGJones_Point_2.jpg&oldid=1318388919)，档案日期1961-10-09，修复前Jones Point灯塔，美国弗吉尼亚州Alexandria。美国联邦政府作品，[PD-USGov-USCG](https://commons.wikimedia.org/wiki/Template:PD-USGov-USCG)，公有领域。[原件JPEG](https://upload.wikimedia.org/wikipedia/commons/2/29/USCGJones_Point_2.jpg) 801×617，沿用本库[原件](../2027-03-09-sobel-scharr/originals/photos/jones-point.jpg) 并核验 SHA1 c7392271a3d198a7fbf5f428ac310adb322b1a93。图1、2、14、15、16、18、19为该照片的灰度转换、计算可视化或重建/误差；未改变原件。低频显示截断到8位、高频按128+3d显示并截断、误差按128+10e显示并截断，仅供观看，内部实际系数和重建结果采用有符号int64且不执行显示截断。原照片本身是JPEG，恢复的是解码后的灰度样本，不是源JPEG码流或无压缩相机原件。
- 其它12幅为原创计算和教学示意。真实图801×617，共494217个8位灰度样本，实际分解3级再逆变换，逐点最大误差0、原始与恢复字节SHA-256相同；另用一级系数阈值6清零高频反例、实际分带经验熵和整数范围，不能直接当作JPEG 2000码流压缩率。固定种子20270102的1650个1D序列、289个2D及289个三级往返测试、独立标量镜像参考均通过。图角色/尺寸、具体数值见figure-metadata.json、results.json；AI辅助选题、写作及原创绘图，程序实际运行。
- 开稿核对457篇 catalog，旧有JPEG/DCT、Laplacian金字塔、FFT等相邻主题；新稿核心是整数5/3交替提升、取整后可逆及临界采样多尺度子带，而非重复旧变换或压缩原理。


