# 来源与复现

- Bruce D. Lucas、Takeo Kanade (1981), [An Iterative Image Registration Technique with an Application to Stereo Vision，IJCAI原论文](https://ijcai.org/proceedings/1981/0127.pdf)，pp. 674–679；[CMU Robotics Institute作者出版记录](https://publications.ri.cmu.edu/an-iterative-image-registration-technique-with-an-application-to-stereo-vision-ijcai)。支持空间梯度、局部图像配准、迭代修正的原始思想。本文只针对人工纹理平移，不涉及三维重建或真实世界追踪；未复用论文图、例子或源码。
- OpenCV 4.13.0官方 [Optical Flow](https://docs.opencv.org/4.13.0/d4/dee/tutorial_optical_flow.html)支持亮度恒常、一阶光流约束、窗内共享运动、正规方程和多尺度LK概念；仅引用基础原理，没有使用其示例视频、人物/车辆素材、图、示例代码或库实现。
- 20幅原创静态人工纹理或数学图。数值输入由自定义连续灰度公式采样、已知相邻帧平移、常量/竖纹、人工加灰度与覆盖反例组成，无真实图像、视频、人员、车辆或设备追踪。Python3.12.16、NumPy/Pillow/Matplotlib/Noto Sans CJK，固定随机种子3418；正常方程、独立np.linalg.lstsq/SVD、已知解和真实人工位移量对照均实际运行，详细结果见results.json。AI辅助研究、撰写及绘图。
- 开稿时433篇catalog查重：已有Harris角点、相位相关全局平移、H.264运动预测及Sobel等。本文核心是局部亮度恒常Taylor约束、窗内正规方程和局部平移增量估计，不是重复角点检测、频域平移或整块运动补偿。前置知识为数组、灰度、导数/简单线性方程，数学手算与实际生成纹理相互对应；不声称真实视频测量效果、完整生产级配准、多尺度实现、对象追踪或任何针对真实目标的应用。
