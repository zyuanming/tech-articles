# 原始资料、照片来源与实验边界

- 美国联邦公路管理局（FHWA）, [Nighttime Visibility Sign Retroreflectivity FAQ](https://highways.fhwa.dot.gov/safety/other/visibility/nighttime-visibility-sign-retroreflectivity-frequently-asked-questions)，微玻璃珠、微棱镜、车灯条件中的交通回归反射；[Roadway Delineation Practices Handbook](https://highways.dot.gov/media/9001#page=32)，三面角依次改变三个方向分量。本文未复制其插图。
- NASA, [The Apollo Experiment That Keeps on Giving](https://www.nasa.gov/missions/apollo/apollo-11/the-apollo-experiment-that-keeps-on-giving/)，Apollo 11/14/15阵列数量、平均地月距离、月球远离速度。NASA ILRS, [Apollo 11/14 retroreflector mission](https://ilrs.cddis.eosdis.nasa.gov/missions/satellite_missions/current_missions/ap11_reflector.html)，100个 fused silica corner cubes。
- JPL [Apollo 11 Experiment Still Going Strong after 35 Years](https://www.jpl.nasa.gov/news/apollo-11-experiment-still-going-strong-after-35-years/)，回归反射棱镜原理以及科学用途。本文不提供实际激光器设计或测距装置操作参数。
- 原创教学模型：draw.py 使用向量反射 v'=v−2(v·n)n，按光线到坐标平面交点选择最近正参数，有限开口用x+y(+z)=常数表示，结果存 calculation.json；二维坐标、三维正交反射与有限开口反例；1000个随机方向的理想法向翻转均完全等于原向量负值。此模型未考虑真实棱镜折射、反射效率、孔径衍射强度、测站位置或真实接收效率，不是现场测量或产品性能认证。观察角仅取假设距离和0.7米横向间距的几何计算。
- 正文及11幅原创图 CC BY 4.0，AI辅助研究、写作、绘图与验证。

## 四幅原始照片

- originals/photos/bicycle.jpg — [Retroreflection bicycle.jpg](https://commons.wikimedia.org/wiki/File:Retroreflection_bicycle.jpg)，Anton Rakitskiy，2008，作者释放至公共领域且给予自由使用。原始 2048×1536 JPEG，SHA-1 8cf15c9ad4053119cc0c06cd5cf0b823df340228；未改动。
- originals/photos/road-marker.jpg — [Retroreflektor auf Leitpfosten.jpg](https://commons.wikimedia.org/wiki/File:Retroreflektor_auf_Leitpfosten.jpg)，Accountalive，2009，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，1944×2592 JPEG，SHA-1 40e4ea457435cac03a52db585340a4f8388218be；未改动。
- originals/photos/corner-cube.jpg — [Corner-Cube.jpg](https://commons.wikimedia.org/wiki/File:Corner-Cube.jpg)，Kkmurray，2007，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)，1500×1200 JPEG，SHA-1 cc7e125c3aacc324931347b8b8a40d118ad05be3；未改动，保留原许可。
- originals/photos/apollo11.jpg — [Apollo 11 Lunar Laser Ranging Experiment.jpg](https://commons.wikimedia.org/wiki/File:Apollo_11_Lunar_Laser_Ranging_Experiment.jpg)，NASA 1969年7月20日 AS11-40-5952，[NASA原始影像目录](https://images.nasa.gov/details/AS11-40-5952)，美国政府公共领域，2349×2373 JPEG，SHA-1 1b29f10f8bfc90a466d4a146eeedeeafc24b65fd；未改动。
