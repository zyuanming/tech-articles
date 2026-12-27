# 来源与实验
- University of Minnesota School of Physics and Astronomy [Cylindrical Water Lens](https://spademos.umn.edu/6A65.57)，半杯水与两支箭头方向变反的实际课堂演示。
- University of Virginia [Home Lab 5: Refraction of Light](https://discovery.phys.virginia.edu/~ral5q/csaapt/Book%201%20LIght%20and%20Optics%20Labs%2001-14.pdf#page=75)，圆柱水透镜在一个方向会聚、与球形透镜成像不同。
- UC Davis [Science Expo activity write-ups](https://tahoe.ucdavis.edu/sites/g/files/dgvnsk4286/files/inline-files/2019%20Science%20Expo%20Activity%20Write-Ups%20DRAFT.pdf#page=72)，水杯箭头交叉折射演示；University of Kentucky [Physics of Light](https://www.pa.uky.edu/sciworks/courses/light/lens1.htm)，折射与透镜的距离、圆柱形容器。
- JrPol, [R-DSC00449-WMC.jpg](https://commons.wikimedia.org/wiki/File:R-DSC00449-WMC.jpg)，2015-02-22，CC BY-SA 4.0，实际圆水杯中的彩色斜条纹。原图未修改。
- Federico Poni, [Just a refraction.jpg](https://commons.wikimedia.org/wiki/File:Just_a_refraction.jpg)，2017-05-16，CC BY 4.0，真实透明液体中勺子折射，原图未修改。
- Just In AR, [Refracția printr-o picatură de apă.jpg](https://commons.wikimedia.org/wiki/File:Refrac%C8%9Bia_printr-o_picatur%C4%83_de_ap%C4%83.jpg)，2019-11-21，CC0 1.0，真实水滴折射照片，原图未修改。
- render.py：二维无杯壁圆截面、空气1、水4/3、半径R=1、眼x=8R；反向追迹到纸平面x=−6R及−1.5R，数值逐界面核验81条光路，261条横向视线采样，限定中心平面视线坐标±0.60R，验证近纸严格正向/远纸严格反向；额外记录±.62/±.65近纸映射边缘微回折；45°入射折射32.02776°，入射高.01R的平行光轴交点1.99993R。近轴差分扫描过零在2.65R至2.70R之间，线性插值约2.67R（采样间隔.05R），不是实际杯壁参数或普适焦距。条纹测试由同一个人工纹理仅做横向坐标映射，非完整3D光学仿真或实拍。原图SHA与尺寸见figure-metadata.json。原创正文和图CC BY4.0不改变第三方照片权利。
