# 图片与参考来源

本文原创正文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。第三方图片、引用与商标保持各自权利，不受本文正文的统一许可覆盖。复用图片前请阅读其原站许可；收录不代表素材获得任意再授权。

## 图片署名与许可

各图的作者、来源、许可和修改情况见正文图注与文末图片来源。

## 参考来源

以下是本文相关公开资料；资料链接本身不代表其全部配图获得复用许可。

- [CPython 3.15.0rc3](https://www.python.org/downloads/release/python-3150rc3/)，2026-10-02
- https://docs.python.org/3.15/whatsnew/3.15.html#pep-810-explicit-lazy-imports
- https://peps.python.org/pep-0810/
- https://docs.python.org/3.15/reference/simple_stmts.html#lazy-imports

## 后补验证

- [CPython 3.15.0 正式发布页和源码校验值](https://www.python.org/downloads/release/python-3150/)，2026-10-09。
- 2026-12-17 使用与发布页 SHA-256 一致的 XZ 源码包，在 Linux x86-64 编译并运行 CPython 3.15.0。六次独立子进程，使用 `-E -S -B`，默认延迟导入模式。三条正常路径全部返回 0；移走报表模块后，不读名字的帮助路径仍返回 0，延迟导出、普通导入分别在首次使用和导入语句处返回 `ModuleNotFoundError`。观察的是 stdout 中的输出顺序、stderr 的报错位置和退出状态，未测耗时。历史候选版试稿未运行解释器的记载与这次后补测试分开。
