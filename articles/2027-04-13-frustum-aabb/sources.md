# 来源、图形与复现

- Unity Scripting API: GeometryUtility.TestPlanesAABB（Unity官方中文文档）：<https://docs.unity3d.com/cn/current/ScriptReference/GeometryUtility.TestPlanesAABB.html>。支持用平面测试AABB进行视锥可能性判断且无限延伸平面会在视锥边缘造成假阳性的说明；本文自行实现，不冒称运行Unity API，不复制文档图或代码。
- Microsoft DirectXMath BoundingFrustum / BoundingBox containment API：<https://learn.microsoft.com/en-us/windows/win32/api/directxcollision/nf-directxcollision-boundingfrustum-contains%28constboundingbox_%29>。说明三维包围盒与视锥的分类问题存在于实际图形库；不假定该库的内部测试与本文相同。
- 全部18图为本篇原创程序的几何模型图或数值结果。首图为三维盒的xz投影，其他图按标签为投影/3D示意；不是真实游戏画面或GPU性能。AI辅助写作、代码、图像与核验，实际运行实验，正文许可遵循仓库LICENSE-CONTENT。
- Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK Regular。运行 `python reproduce.py`。相机坐标为x右、y上、z前，视锥由 z∈[1,5] 与 |x|≤z、|y|≤z 构成。法向未归一化，平面函数内侧非负，严格负最大值排除；边界闭合。随机种子716、1800三维AABB、10800盒面极值与八角逐项交叉验证、额外500任意线性函数试验（整数法向，101个退化盒、未抽到全零法向），另有3个确定性常量函数验证（零法向不定义有效平面）。独立相交核仅适用本文对称轴对齐视锥，取盒x/y区间离零最小绝对值并与z范围共同判断闭合交集。随机坐标半整数，相关计算精确可表示，实际浮点工程另需保守误差余量。程序统计检查次数而非运行速度。
- 414篇查重：无视锥剔除/AABB正负顶点直接主题。旧齐次裁剪讨论单三角形在透视除法前的裁剪，SAT讲凸多边形相交，空间哈希为广相位碰撞；本文研究相机范围保守拒绝AABB、两支撑角极值及半空间假阳性边界，不开发游戏。
