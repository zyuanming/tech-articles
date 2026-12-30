# 原始研究、图源及复算

- Stephen Hughes & Som Gurung (2014), [Exploring the boundary between a siphon and barometer in a hypobaric chamber](https://pmc.ncbi.nlm.nih.gov/articles/PMC3994459/), Scientific Reports 4:4741，[原刊页面](https://www.nature.com/articles/srep04741)，DOI [10.1038/srep04741](https://doi.org/10.1038/srep04741)。论文报告实验虹吸高度152±1cm，上下水箱水面高度差约40cm，回水泵维持水箱水量，25±1°C，海平面起始/39000英尺/40000英尺瀑布/海平面结束对应流量5.6±0.05、5.24±0.07、4.11±0.10、5.32±0.02 L/min，液柱在40000至41000英尺间分离；本文图12按报告的中央值重绘，而非重新测量原视频或原曲线。论文与补充视频 CC BY3.0。
- A. Boatwright, S. Hughes & J. Barry (2015), [The height limit of a siphon](https://pmc.ncbi.nlm.nih.gov/articles/PMC4667279/), Scientific Reports 5:16790，[原刊页面](https://www.nature.com/articles/srep16790)，[DOI](https://doi.org/10.1038/srep16790)，脱气水15米虹吸，论文当地气压普通气穴判据9.94±0.01m（忽略速度项）。[2017 Corrigendum](https://pmc.ncbi.nlm.nih.gov/articles/PMC5411809/)（[原刊页面](https://www.nature.com/articles/srep46792)），此前报道24米密度差流动实验不属于经典高度差虹吸；正文明确区别。本文不转载2015原图。
- Harvard Natural Sciences Lecture Demonstrations, [Siphon](https://sciencedemonstrations.fas.harvard.edu/presentations/siphon)，虹吸两端高度、压力与水柱连续性基础说明。本文不建议用嘴吸管。
- draw.py 采用理想稳定不可压无黏单相模型：ρ=997kg/m³，g=9.80665m/s²，标准示例p0=101325Pa，25°C蒸气压用2014论文3.15kPa；上游大容器水面速度忽略，同气压自由出水口低H，直径恒定，v=√(2gH)，静压p=p0−ρgz−ρgH，顶部z=h。局部及沿程损耗均忽略；压强低于饱和蒸气压时普通含气水常发生气穴，张力下脱气水的极限不同，图8负值只是无损耗连续模型外推而不表示普通水实际负压状态。图9仅普通水气穴量级判据。2014真实实验是带回水循环的装置，图12采用其原报告值而非用简单自由出口模型拟合。calculation.json保存全部数值。正文及12张原创示意/计算图 CC BY4.0；AI辅助研究、写作、配图与验证。

## 真实照片和科学视频截帧

- originals/photos/siphoning.jpg — [Siphoning.JPG](https://commons.wikimedia.org/wiki/File:Siphoning.JPG)，KVDP（2008年上传记录为Genetics4good），自愿释放为公共领域且给予无条件使用；SHA1 6588c24b4f788dead6d7f030e002e4d19bc49bcc；源图未修改。原图为发酵后液体虹吸转移，仅用作物理现象展示。
- originals/photos/s3-24s.png — Hughes S, Gurung S (2014)，[补充视频 Water fall at 40000 feet](https://commons.wikimedia.org/wiki/File:Exploring-the-boundary-between-a-siphon-and-barometer-in-a-hypobaric-chamber-srep04741-s3.ogv) 原件SHA1 8e98eb7397324b7ec9af0293c17e6f346a66abc0，[CC BY3.0](https://creativecommons.org/licenses/by/3.0/)。用FFmpeg从24秒处抽取单帧PNG，1280×720，未做裁剪、亮度或内容修改，不包含声音。
- originals/photos/s4-34s.png — Hughes S, Gurung S (2014)，[补充视频 From 40000 to 39000 feet closure of the waterfall](https://commons.wikimedia.org/wiki/File:Exploring-the-boundary-between-a-siphon-and-barometer-in-a-hypobaric-chamber-srep04741-s4.ogv) 原件SHA1 e764ea96497509d7fc91ab9ee4befbe2308443dc，[CC BY3.0](https://creativecommons.org/licenses/by/3.0/)。从34秒处抽取单帧PNG，1280×720，未做裁剪、亮度或内容修改，不包含声音。原视频通过作者原页链接查看，本项目不转载完整视频。

抽帧命令为 FFmpeg 7.1.6 的 `ffmpeg -ss 24 -i s3.ogv -an -frames:v 1 s3-24s.png`（s4相应取34秒）；文件SHA-256分别为 880e3e4a30f2a8f8ad41cc6c2794e81b9339c79af7997cc5c8484463e3c72e9d 和 89fd096a757e97f8d4dc3b01650ec69fb8e3b9fd69cbcbebf7c22fdeab3a844f。没有对画面重新合成。
