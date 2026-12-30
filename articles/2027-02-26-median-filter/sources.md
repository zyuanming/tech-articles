# 图像、方法与计算条件

- NASA/JSC, Apollo 11, [AS11-43-6416](https://commons.wikimedia.org/wiki/File:AS11-43-6416.jpg)，NASA公有领域原始照片，[NASA图号](https://images.nasa.gov/details/AS11-43-6416)。引用仓库既有原始JPEG，不生成重复副本；原件3900×3900灰度图，SHA1 095ceb26a35c0dae651844fa8660b51783374cb6。15个自制图中涉及原照的图使用原文件中央(1822,1822)-(2078,2078) 256×256裁剪；人工添加椒盐/高斯噪声并演算结果，不是NASA实拍噪声。原图和衍生影像数据保持原公有领域身份，原创注解正文CC BY 4.0。
- [SciPy median_filter 官方文档](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.ndimage.median_filter.html)、[uniform_filter 官方文档](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.ndimage.uniform_filter.html)：奇数窗口中值、均值、窗口尺寸、nearest边界规则。本篇3×3及5×5、同一输入非原地更新，边缘复制。Python3.12.16、NumPy2.3.5、SciPy1.17.0、Matplotlib3.10.8。
- 15个原创图及其数值基于本篇脚本；随机种子20261231，单通道浮点灰度，不直接以模型结论推广到彩色/真实产品。AI辅助研究、写作、绘图及验证。
