# 来源与图片说明

## 公开扫描原图与相关衍生图

- 原件 `originals/photos/typewriter-letter.jpg`：[Wikimedia Commons 文件页](https://commons.wikimedia.org/wiki/File:First_letter_on_a_typewriter_1829.jpg)、[原始 JPEG](https://upload.wikimedia.org/wikipedia/commons/9/9d/First_letter_on_a_typewriter_1829.jpg)。文件页注明日期1829-05-25，来源 *Michigan History*, Volume 8 (1924), p. 414，作者字段标为 John O. Sheldon；图像落款可见 John P. Sheldon，两者不同，正文不据此确定信件作者名字。文件页标公有领域（[Public Domain Mark 1.0](https://creativecommons.org/publicdomain/mark/1.0/)），内容系1829年信件、1924年刊物出版复制图；不涉及版权尚存的现代作品或新扫描中的创造性改编。上传者 Doug Coldwell，2010-11-04；Commons 文件历史将当前1274×982版本备注为 cleaner image（较清洁的图）。1924年美国刊物出版的复制图已超过版权期。原文件尺寸1274×982、362400字节，下载原件SHA-1 `c779d990f802575f634eb748bb77f4b4dfe0c55e`，与文件页公布校验和一致；SHA-256 `a36c310b21925d2d13b408d89cae69ebaf3491f46bf331fe4b7b44f4a8c7b81e`。下载文件未再修改（并不表示它历史上从未经过清理），正文直接引用，无重复文件。
- `assets/01.png`, `03.png`, `04.png`, `18.png`, `19.png`：对上述公有领域扫描原图使用 Pillow 转灰度并裁剪 `[10,205,400,320)` （xyxy），按灰度<215生成前景掩膜，以SciPy运算，绘制对照/统计。明确是对原图的实验衍生结果，非照片原件。
- 其余图为本文原创二值网格、形态学输出与边界对照，无第三方素材。全部19张正文图（包括1张原件）位于 `figure-metadata.json` 对应条目，原图未在 assets 目录另存。

## 算法官方资料

- SciPy [Binary erosion](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.binary_erosion.html) 及 [Binary dilation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.binary_dilation.html)：结构元、origin 和 border_value。
- SciPy [Binary opening](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.binary_opening.html)、[Binary closing](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.binary_closing.html)：组合顺序及定义。
- SciPy [Multidimensional image processing](https://docs.scipy.org/doc/scipy/tutorial/ndimage.html)：形态学操作、孔洞填充等相关概念。

实验由 `experiment.py` 生成，固定种子20261231。采用非反射偏移检查腐蚀 p+B 全部在前景中，膨胀 p−B 检查任一前景。随机40组的15120个输出逐格匹配；原件衍生开闭输出各44850像素与独立参考一致。四连通块统计使用 SciPy ndimage.label 的默认十字结构。其数目既非字符数也非OCR准确率。Python运行使用 NumPy 2.3.5、SciPy 1.17.0、Matplotlib 3.10.8、Pillow、Noto Sans CJK字体。

原创文字、程序绘图按仓库正文许可 CC BY 4.0；公有领域原件保留其原有权利状态。
