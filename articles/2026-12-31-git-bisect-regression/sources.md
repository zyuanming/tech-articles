# 来源与图像权利

- [Git 文档：git-bisect](https://git-scm.com/docs/git-bisect)：命令语义，退出码、skip、reset 和提交历史搜索。仅链接，未复制文档图像或大段原文。
- [Pro Git 在线书籍：Debugging with Git](https://git-scm.com/book/en/v2/Git-Tools-Debugging-with-Git)：调试手法参考。仅链接，没有使用原书插图。
- experiment.py：AI 辅助编写的原创可复现实验，在独立临时教学 Git 仓库生成 16 个连续提交。实际运行环境 Git 2.56.1；日志路径对临时脚本与 Python 路径作规范化，测试输出、顺序、提交 SHA 和差异保持实际结果。另设三个不进入 Git 历史的负例，校验缺文件、缺函数、错误返回类型均退出125。作者日期/名称为实验预设，并非真实产品事故。
- measurements.json、bisect-log.txt：实际运行记录。render.py：以 Pillow 读取结果并绘制 7 幅原创图，程序化布局；不是实际终端截图。
- actual-run、actual-diff：真实实验输出的排版图。rounds-1、rounds-2：真实测试顺序的教学可视化。bug、exit-codes、nonmonotonic：原创教学示意，非真实产品画面；nonmonotonic 反例未宣称实测。
- 所有新图、正文及实验代码允许按本仓库的 CC BY 4.0 内容许可转载；外部文献另有权利归属，本篇无复制的第三方图片。配图生成使用 Noto CJK 字体。
