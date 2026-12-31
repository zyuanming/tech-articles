# 来源、实验范围与复现

- [Python 3.12 official threading documentation: Condition Objects](https://docs.python.org/3.12/library/threading.html#condition-objects)：wait释放关联锁、返回前重新获取；notify/notify_all不释放锁、无等待者时不积累通知；典型谓词循环、wait_for及超时返回值。
- 本篇独立Python 3.12.16真实线程示范程序（threading.Condition, Event, Thread, deque）和独立抽象程序枚举。没有复制第三方代码或图。所有18张图为作者原创实际事件轨迹与教学状态示意。
- 运行 python reproduce.py，需要NumPy（绘图辅助）、Matplotlib、Pillow、Noto Sans CJK。Condition关联锁保护并发时的队列访问及日志记录，线程join完成后再最终核验，协调Event使生产者依照准备阶段进行入队，不依靠sleep猜调度；Thread daemon与Event/join看门狗用于失败检测，不是算法通用超时。if例程使用诊断guard，未执行空队列的非法操作。主动空通知不是自发虚假唤醒，检查-等待间隙仅作抽象示意而没有故意制造挂起。每次执行的C1/C2胜出及轨迹可能不同，所有断言与定量总数以当前结果文件为准，不是性能测试。
