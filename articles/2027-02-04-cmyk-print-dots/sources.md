# 来源与实验
- RIT Image Permanence Institute [Illustrated Glossary: Dot Patterns](https://www.rit.edu/ipi/dp3/illustrated-glossary-dot-patterns)，AM/FM、网点覆盖和rosette；[Digital Printer Colors](https://www.rit.edu/ipi/dp3/newsletter-archive/v27/digital-printer-colors)，CMY/CMYK墨色及不同打印系统。
- Yale University Art Gallery [Photography in Ink: Relief and Intaglio Printing](https://printedpicture.artgallery.yale.edu/the-book/photography-in-ink-relief-and-intaglio-printing)，三色难以产生合适黑色及黑色版历史。
- MIT CSAIL [Thermochromorph: Dynamic Relief Printing with Thermochromic Inks](https://hcie.csail.mit.edu/research/thermochromorph/thermochromorph.html)，CMYK通道、每色不同网角0/15/75/45和半色调分版；不复制论文图。
- University of Maryland Baltimore County [CMYK Halftone](https://artprint.umbc.edu/wp-content/uploads/sites/513/2019/04/CMYK-Halftone.pdf)，其他工艺网角、网点设定不同。
- Psiĥedelisto, [CMYK closeup](https://commons.wikimedia.org/wiki/File:CMYK_closeup.jpg)、[CMYK under a microscope](https://commons.wikimedia.org/wiki/File:CMYK_under_a_microscope.jpg)，2018-02-24，同一印刷照片放大及更高倍率，CC0 1.0。
- vv_lebelie, [CMYK Process Ink](https://commons.wikimedia.org/wiki/File:CMYK_process_ink.jpg)，2006-07-26，CC BY 2.0。四种真实油墨实物。
- Hankwang, [CMYK raster print](https://commons.wikimedia.org/wiki/File:CMYK_raster_print.jpg)，2007-08-14，CC BY 2.5（多许可证择此）。作者描述为新闻纸天气报告、网格错位约2点，本版本为其原上传的增强对比版本，本文不再修改。
- 本文4幅来源图未改动，尺寸SHA见figure-metadata.json。11幅原创图由render.py实际生成：理想白纸反射率1、黑墨0，分档400点按距离增长，80/200/320点；线性平均0.8/0.5/0.2，sRGB231/188/124。720×480自制图案转换线性RGB；K=1−max(R,G,B)，对应C/M/Y归一分量，解析逆式最大差约1.11e−16；以网格中心采样每层覆盖率，周期12像素、15/75/0/45角、二值掩码叠印。24×24线性分块平均与原图同尺寸平均的三通道平均绝对误差0.014660837；非实际色差。恒定目标覆盖38%同/异角组合为几何示例，离散实际覆盖并不保证相等；品红掩码整体右移5px，零填左侧，43869像素变化。仅理想反射模型，不替代印刷ICC/色谱、纸墨校准、实际网点增大、色差计算。原创正文/图CC BY4.0，不改变第三方许可。
