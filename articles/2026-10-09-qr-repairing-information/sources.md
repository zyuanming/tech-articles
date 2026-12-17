# 图片与参考来源

本文原创正文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。第三方图片、引用与商标保持各自权利，不受本文正文的统一许可覆盖。复用图片前请阅读其原站许可；收录不代表素材获得任意再授权。

## 图片署名与许可

- 原昌宏肖像：日本学士院ホームページ；依日本学士院所采用的文部科学省利用规则（CC BY 4.0兼容）使用，原图未修改。若分发Project Nayuki编码器源文件，须同时保留其MIT版权及许可全文；生成的教学二维码图与上游源码区分。

## 参考来源

以下是本文相关公开资料；资料链接本身不代表其全部配图获得复用许可。

- https://www.qrcode.com/en/history/
- https://www.qrcode.com/en/about/error_correction.html
- https://www.qrcode.com/en/about/version.html
- https://www.nayuki.io/page/creating-a-qr-code-step-by-step
- https://github.com/nayuki/QR-Code-generator
- https://www.japan-acad.go.jp/japanese/news/2023/031301.html
- https://creativecommons.org/licenses/by/4.0/
- https://commons.wikimedia.org/wiki/File:Masahiro_Hara_202303.jpg
- https://github.com/nayuki/QR-Code-generator/blob/master/python/qrcodegen.py
- https://www.japan-acad.go.jp/japanese/about/site.html
- https://www.mext.go.jp/b_menu/1351168.htm

## 白块对照（本地解码）

原始 hello-qr.png 为 1600×1120；二维码起点像素 (450,250)，一格 32×32 像素，坐标从左上起。保持外围留白不变，分别将模块索引 x/y [14,21) 和 [0,7) 的各 49 格设为白色，以 ZXing-C++ Python 绑定读取；前者仍返回 HELLO/H，后者在默认参数下无识别结果。未修改归档原图，也未验证相机、打印或一般产品成功率。另用同一解码器分别读出掩模图的两份 HELLO/H，以及容量对比图的四份同一纯文本，L/M/Q/H 分别为 25/29/29/33 格。

进一步核对右下白块：直接按模块中心采样，解出版本 1、H 级、掩模 0。49 格中 28 格由黑变白；依数据放置顺序解掩模并重新分组，与原图相差的码字位置（从 1 起）为 1、2、5、6、7、8、11、12。以 GF(256) 的 0x11D 多项式核对码字；残差校验覆盖 17 个根，未向纠错过程提供错误位置。此项核对假定模块位置已知，不代替解码器定位或印刷与拍摄实测。
