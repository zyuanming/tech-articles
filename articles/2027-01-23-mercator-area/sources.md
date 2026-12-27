# 事实依据、实验和素材

- John P. Snyder, U.S. Geological Survey, [Map Projections: A Working Manual (Professional Paper 1395)](https://pubs.usgs.gov/pp/1395/report.pdf)：Mercator及Cylindrical Equal-Area投影章节（球体公式、保角局部比例、恒向线）；[USGS How are different map projections used?](https://www.usgs.gov/faqs/how-are-different-map-projections-used)，用途、极地失真，及其他投影的范围。Snyder给出等面积、保角的不同性质；本文将地球近似半径6371km球体，不做地理测绘。
- Natural Earth [Admin 0 Countries 1:110m 5.1.1](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/)，[Terms of Use](https://www.naturalearthdata.com/about/terms-of-use/)确认公有领域，[version 5.1.1 原始GeoJSON](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.1/geojson/ne_110m_admin_0_countries.geojson)完整原文件存于 originals/data/countries.geojson；数据结构中的CONTINENT=Africa区域面与ADMIN=Greenland分别用于计算，数据局限包括粗尺度海岸、小岛及边界分类，不作行政面积或政治主张。地图不勾画国界。边线经纬线性加密至最大步长0.25°再投影，按外环鞋带面积减内环面积，R²乘等面积坐标面积为球面模型近似地表面积。Mercator面积是图面面积，两块地域全在±85范围；地图均省略南极洲。实验JSON与原始数据SHA记录在experiment.json。
- [1569 Mercator map composite](https://commons.wikimedia.org/wiki/File:Mercator_1569_composite.jpg)，Gerardus Mercator，源为法国国家图书馆[Gallica 版](https://gallica.bnf.fr/ark:/12148/btv1b7200344k/)，公有领域。
- [1574 portrait engraving](https://commons.wikimedia.org/wiki/File:Gerardo_Mercatore_-_Gerardus_Mercator.jpg)，Frans Hogenberg，版刻设计1574，Commons资料另注Leiden/1595，上传版公有领域。两原始图未修改。
- [USGS projections manual](https://pubs.usgs.gov/pp/1395/report.pdf)球面恒向线和大圆弧性质。假定两个航点(-45,20)、(30,60)，不代表实际航行；恒向线距离由球面纬差与投影纬差的比值计算，大圆弧用三维单位向量夹角，曲线球面插值。13张原创图，2张历史公开图，图集、图片来源权利SHA见figure-metadata.json。正文原创CC BY 4.0，不改变第三方权利。AI辅助查证、写作、绘图，数值模型实际运行。

- [OGC WebMercatorQuad TileMatrixSet Annex D](https://docs.ogc.org/is/17-083r4/17-083r4.pdf#page=119)，EPSG:3857及纬度±85.0511287798°，区别于本文球模型绘图±85°。
