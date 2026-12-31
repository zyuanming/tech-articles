# 来源与复现

- [Wikimedia Commons Canyon Overlook Trail NPS.jpg](https://commons.wikimedia.org/wiki/File:Canyon_Overlook_Trail_NPS.jpg)，National Park Service，2005-02-09，PD-USGov-NPS。https://upload.wikimedia.org/wikipedia/commons/7/7e/Canyon_Overlook_Trail_NPS.jpg ，324×432，61838B，SHA1 715af180dffeca5a9bff1b53e7acf0364c3c8468，与Commons imageinfo API一致。当前下载版本未作本地改动；图3–8及图17由原件灰度转换、Lanczos缩放、整数压缩对比及不同映射生成。
- [OpenCV 4.13.0 Histograms - 2: Histogram Equalization](https://docs.opencv.org/4.13.0/d5/daf/tutorial_py_histogram_equalization.html)：CDF均衡与全局/CLAHE处理区别、局部噪声与对比度限制；[Histograms API](https://docs.opencv.org/4.13.0/d6/dc7/group__imgproc__hist.html)说明等化映射及CLAHE接口。本篇的离散CDF_min公式和half-up舍入是独立定义的教学规则，不声称OpenCV逐位一致，未实现CLAHE或复制官方图片。
- 17幅原创计算图+1幅公版真照片。运行 python reproduce.py，使用NumPy 2.3.5、Pillow、Matplotlib、Noto Sans CJK。所有噪声为合成随机整数，非真实相机测量。比较噪声的洁净和带噪图均使用带噪图得到的同一LUT。另以独立Counter累计及Fraction舍入验证真实照片和随机小样本。全部直方图、LUT及随机数据位于results.json。全图灰度展示固定0–255，不按图逐幅自动拉伸。
