# 参考来源与图像权利

- Smithsonian NMAH, [Fresnel Lighthouse Lens](https://americanhistory.si.edu/collections/object/nmah_844143)，1822年的设计与Bolivar Point历史实物；NPS, [Fresnel Lens](https://www.nps.gov/articles/fresnel-lens.htm)，设计完成年份、尺寸等次、Jones Point五等透镜、聚光原理；NPS, [Lighthouse History at Point Reyes](https://home.nps.gov/pore/learn/historyculture/stories_maritime_lighthouse.htm)，一等透镜与灯塔历史；NPS [Cape Hatteras Fresnel Lens](https://home.nps.gov/caha/learn/historyculture/fresnellens.htm)，实际折反射式棱镜与闪光结构；[Jones Point Lighthouse](https://home.nps.gov/gwmp/learn/historyculture/jonespointlighthouse.htm)。
- Adolphe Ganot, *Natural Philosophy for General Readers and Young Persons* (1872), p.328, fig.257，[原教材扫描](https://books.google.com/books?id=sKELAAAAYAAJ&pg=PA328)；历史图来自该教材扫描。
- 图片原始文件均直接保留字节：
  - cape.jpg: Stephen West, Jan 2005, Cape Willoughby, 1136×793, 205624 bytes，SHA1 5304113ef248916b0492f18c62538fa97eac2653；作者释入公有领域，[原来源](https://commons.wikimedia.org/wiki/File:Cape_Willoughby_Lighthouse_Fresnel_lens.jpg)。
  - ganot.png: Adolphe Ganot, 1872, 492×578, 90202 bytes，SHA1 fc9774d4d632da8bbcdfb5244a37d059a41e3eb7；公有领域，[原来源](https://commons.wikimedia.org/wiki/File:Fresnel_lighthouse_lens_diagram.png)。上游数字化处理包括去图注、清理白区污点、亮度调整、射线锐化；本次未修改Commons字节。图中的m、n为反射镜条带。
  - jones.jpg: Daderot, Oct 2 2013, 3648×5472, 4199181 bytes，SHA1 865c75657a442d81a14fd32c4ca15ea9cee3a368；[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.en)，[原来源](https://commons.wikimedia.org/wiki/File:Fresnel_lens,_5th_order,_used_in_Jones_Point_lighthouse,_1800s_-_The_Lyceum_-_Alexandria,_Virginia_-_DSC03500.JPG)。
- 模型计算：Python3.12，标准折射定律 n1 sin θ1=n2 sin θ2。同一组四条采样射线根据入口高度及200 mm距离确定入射角，折射率1.5，第二界面计算局部法线方向；不声称构成无像差实际镜片。另一个独立的球面几何模型 R=100 mm、A=80 mm、边厚4 mm，体积积分 2π∫r t(r)dr；四环以每环外缘厚度为4 mm 进行平移，仅保留局部球面斜率，不代表完整光路等价，也不代表任何历史装置的实测数据。draw.py、calculation.json 保留可重复计算及图；部分图刻意放大厚度方向并标注。
- 正文及12幅原创解释/模型图 CC BY 4.0；3幅来源图各沿用原许可。AI辅助研究、写作、绘图及验证。
