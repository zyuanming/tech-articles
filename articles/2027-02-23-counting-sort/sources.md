# 来源及数据可复现说明

- NIST [Counting sort](https://xlinux.nist.gov/dads/HTML/countingsort.html)，计数排序及累计计数；MIT OCW 6.006 [Comparison Sort, Counting and Radix Sort](https://live.ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/cb7df5fee9cb62e0810616491cdd1194_MIT6_006F11_rec07.pdf)，计数排序复杂度、稳定性、累计计数及比较排序下界适用条件。所有具体小数组与数据来自本篇独立实验。
- NASA/JSC, Apollo 11, [AS11-43-6416](https://commons.wikimedia.org/wiki/File:AS11-43-6416.jpg)，NASA公有领域轨道月面照片；[NASA图号](https://images.nasa.gov/details/AS11-43-6416)，Commons来源索引 Lunar and Planetary Institute Apollo Image Atlas。Commons原图3900×3900，mode L，2853959字节，SHA1 095ceb26a35c0dae651844fa8660b51783374cb6，保留原始JPEG未修改。正文第1原创计算图将原图(1694,1694)-(2206,2206)裁剪为512×512像素并置于带标题画布，真实灰度字节未增强；图11实际直方图，图12为排序后灰度值按行重新排布的计算图。NASA照片与衍生影像数据保持原公有领域身份，原创解说图画布/注释和正文CC BY 4.0。
- Python3.12、Pillow、NumPy，固定种子20261230测试500组。原数组 bincount 的每个桶整数直接重复生成排序数组，与np.sort所有262144个灰度值比较相同；稳定版独立500组逐条与Python sorted比较相同；原始裁剪/排序后灰度字节SHA256在calculation.json，真实照片既不是程序自行合成也不是重复排序的假数据。
- O(n+k)针对整数直接索引、可负担键域，不宣称实测速度或所有排序场景更快。AI辅助研究、写作、绘图及验证。
