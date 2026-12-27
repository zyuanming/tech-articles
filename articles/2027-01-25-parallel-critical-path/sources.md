# 来源、实测、模型条件

- [GNU Make Parallel Execution](https://www.gnu.org/software/make/manual/html_node/Parallel.html)（-j表示作业槽），[GNU Make Rule Syntax](https://www.gnu.org/software/make/manual/html_node/Rule-Syntax.html)依赖规则；[Types of Prerequisites](https://www.gnu.org/software/make/manual/html_node/Prerequisite-Types.html)常规前置完成及时间戳关系。本文运行版本GNU Make 4.4.1，作业为自制休眠任务而非实际项目构建、非线程/编译性能基准。
- [Python 3.12 graphlib](https://docs.python.org/3.12/library/graphlib.html)，TopologicalSorter/get_ready/done/静态顺序及CycleError；完成事件解锁后继，不要求分批执行。
- MIT OCW [Theory of Parallel Systems minicourse, work and critical path lower bounds](https://ocw.mit.edu/courses/6-895-theory-of-parallel-systems-sma-5509-fall-2003/9cf3ee7891b56e3e966928ba8dced3f3_minicourse.pdf#page=3)，工作量、跨度、处理器下界。作者重新绘图，不复制教材图表。
- 模型：A3、B2、C4、D2、E2、F1，边A→C,D，B→E，C,D,E→F；同速工作位，任务单槽且不可切分，无其他资源/通信/调度开销；就绪字母顺序时p1/2/4/8 makespan 14/8/8/8。拆C为独立C1,C2各2并保留相关依赖，p4=6。手写调度器执行并保留区间、graphlib批次和检测的环，见run-experiment.py和experiment.json。
- 实测：本机实际运行GNU Make -j1/-j2/-j4各3轮；每轮新的临时目录，6个配方执行Python worker.py，模型单位150ms休眠后写.done；事件开始/结束使用Linux同系统单调时钟、JSONL单次append，测整个make进程启动至退出。检查全部依赖先完成才启动及并发槽上限。保存整理后的每次试验相对开始/结束时刻、峰值、整体中位耗时，临时目录中的绝对单调纳秒原始JSONL随目录删除；具体时间因运行环境异动，不外推真实编译性能。
- 15幅原创图（13模型解释/2实测图），render.py取experiment.json绘制，未生成伪造截图。正文原创CC BY 4.0。AI辅助研究、文字、图，数学模型及GNU Make实验实际执行。
