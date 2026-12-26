# 资料、实测与注入测试说明
- [Python 3.12 time 官方文档](https://docs.python.org/3.12/library/time.html#time.monotonic)：日历时间、单调计时、参考点未定义、get_clock_info 的 adjustable/monotonic/implementation/resolution。文中时间单位为秒，真实采样纳秒转换为毫秒显示。
- [Linux clock_gettime(3)](https://man7.org/linux/man-pages/man3/clock_gettime.3.html)：CLOCK_REALTIME 可被突变或平滑校正，CLOCK_MONOTONIC 不受突变影响但可平滑校正且不计入系统挂起；CLOCK_BOOTTIME 计入挂起。
- [Apple ContinuousClock](https://developer.apple.com/documentation/swift/continuousclock.md)、[SuspendingClock](https://developer.apple.com/documentation/swift/suspendingclock.md)：系统休眠分别继续/停止累计；时间点的本地参考比较限制。未在苹果设备运行 Swift 测试。
- experiment.py 的确定性模拟仅把偏移数字注入纯函数，未变更任何系统时钟，未触发真实挂起、线程卡顿或权限操作。simulations.json 可通过 python experiment.py --simulate-only 精确复现；实际系统短采样用 python experiment.py 生成，时长会因调度不同而变化。actual-clock.json 记录原始纳秒、时钟属性、系统和版本；采样顺序不同，不声称硬件性能测试。
- back、jump、forward、callbacks、suspend 按确定性测试数据绘制；clock-info 与 actual 取自真实 Linux Python 调用结果。均为原创数据图，无第三方截图。Noto CJK 字体仅用于文字。正文及原创图按本库 CC BY 4.0；AI 辅助研究、代码、绘图与文章编辑。
