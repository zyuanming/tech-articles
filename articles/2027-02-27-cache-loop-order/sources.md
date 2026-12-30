# 参考资料与复算范围

- Intel, [Intel 64 and IA-32 Architectures Optimization Reference Manual Volume 1, 文档248966-048](https://cdrdv2-public.intel.com/671488/248966-Software-Optimization-Manual-V1-048.pdf)，3.6.10 Locality Enhancement 说明缓存局部性、循环交换、分块、预取等优化方向。未引用具体CPU性能比。
- Intel, [Loop Optimizations Where Blocks are Required](https://www.intel.com/content/www/us/en/developer/articles/technical/loop-optimizations-where-blocks-are-required.html)，分块和连续地址访问的机制。
- 15幅均为本文自己生成的模型数据及真实运行计时图；没有真实硬件外观图，因为本文比较的是受控数据排列及地址轨迹，不能用照片代替结果。模型单级只读缓存、64B对齐、4B单元、LRU组内替换，无预取、TLB、写入和硬件计数器。真实C实验不同于64×64模型：x86_64云环境，GCC Debian14.2.0-19，编译命令 cc -O2 -fno-tree-vectorize bench.c -o bench，数组4096×4096，初始化在计时之外，计时包含读数组与求和函数；计时结束后再打印校验和。CPU型号/sysfs配置在此环境不可确认，结果不保证复跑时相同。
- Python/NumPy/matplotlib生成图像，原始CSV和结果JSON保留；AI辅助研究、写作、绘图及复验。正文及原创图采用CC BY 4.0。
