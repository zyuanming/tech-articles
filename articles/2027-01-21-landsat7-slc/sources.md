# 来源及实验

- [USGS Landsat 7任务页](https://www.usgs.gov/landsat-missions/landsat-7?page=1)，2003-05-31 SLC故障，前进运动补偿，约22%缺失、保留观测的几何与辐射有效性。参照 [USGS Fact Sheet 2005-3130](https://pubs.usgs.gov/fs/2005/3130/FS-2005-3130.pdf#page=4) 与 [USGS Fact Sheet 2015-3081](https://pubs.usgs.gov/fs/2015/3081/fs20153081.pdf#page=2)。任务页同时支持常规16天重复周期、2024-01-19结束科学数据获取、2025-06-04正式退役。未断言故障机械根因。
- [USGS逐波段缺口掩膜说明](https://www.usgs.gov/faqs/what-are-landsat-7-slc-gap-mask-files)，Level-1产品中的GZIP压缩GeoTIFF 0/1定义；有数据不等于一定通过其他质量检验。彩色多景来源掩膜为另一展示。
- [Landsat 7 SLC Gap-Filled Product Development](https://www.usgs.gov/publications/landsat-7-scan-line-corrector-gap-filled-product-development)；多景位置差、局部直方图匹配。本文只模拟已经对齐网格的缺口替换，不复现USGS过程。
- [Great Salt Lake Utah 对照](https://www.usgs.gov/media/before-after/great-salt-lake-utah)；两个传感器日期2013-03-29、轨行38/31，裁剪可视化照片，不是辐射定量对比。
- [USGS回顾文章](https://www.usgs.gov/centers/eros/news/landsat-7-brought-jobs-science-art-and-memories-usgs)交叉确认索尔顿湖主景2003-09-17、轨行39/37；原图页面顶部显示2002-09-16，与详细说明不一致。供体具体日期未经验证。
- 七张原图均从USGS标注Public Domain的各图片详情页直接获取，链接、权利、下载字节SHA256及尺寸见figure-metadata.json。原图文件保留未修改（可能是USGS先前发布的缩略或裁剪版本，不是原始传感器像素数据）。
- 8张原创图，render.py实跑；几何带宽86、边偏移35、中央缺口0、边缘宽70，单位仅为示意像素。12格实验用Python逐位置优先保留A，A缺失且B有效时补B；结果及反例见experiment.json。水陆图为人为假设，不是实际遥感影像或数据。正文原创CC BY 4.0，不改变第三方权利。AI辅助检索、撰写、绘图，模型实际执行。
