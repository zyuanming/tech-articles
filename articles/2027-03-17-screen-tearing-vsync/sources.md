# 来源与图像授权

## 官方技术依据

1. Khronos Vulkan, [VkPresentModeKHR 参考页](https://docs.vulkan.org/refpages/latest/refpages/source/VkPresentModeKHR.html)；IMMEDIATE、FIFO及MAILBOX的呈现请求和垂直消隐行为；FIFO为规范必支持，MAILBOX及IMMEDIATE取决于具体surface支持，MAILBOX替换尚待处理的呈现请求而非未提交的普通已完成渲染帧，参见 [WSI](https://docs.vulkan.org/spec/latest/chapters/VK_KHR_surface/wsi.html)。本文自己的CPU策略不实现 Vulkan API、窗口合成、缓冲资源同步或完整交换链，只将FIFO及latest这一部分行为独立构造，避免把模型数字当实际驱动性能。
2. Khronos Vulkan Samples, [Choosing the right number of swapchain images](https://docs.vulkan.org/samples/latest/samples/performance/swapchain_images/README.html)：呈现模式、交换链图像数及队列已满时的阻塞，说明缓冲图像数量和呈现策略不同。
3. Microsoft [IDXGISwapChain::Present](https://learn.microsoft.com/en-us/windows/win32/api/dxgi/nf-dxgi-idxgiswapchain-present)、[Variable refresh rate displays](https://learn.microsoft.com/windows/win32/direct3ddxgi/variable-refresh-rate-displays)：实际呈现参数、平台条件及不同同步路径。本文不将具体DXGI配置视为跨平台通用方案。
4. VESA [DisplayPort Adaptive-Sync公告](https://vesa.org/featured-articles/vesa-adds-adaptive-sync-to-popular-displayport-video-standard/)；[DisplayPort Adaptive-Sync白皮书](https://www.vesa.org/wp-content/uploads/2014/07/VESA-Adaptive-Sync-Whitepaper-140620.pdf)；[Adaptive-Sync Display CTS r1.1a](https://vesa.org/wp-content/uploads/2023/05/Adaptive-Sync-Display-CTS-r1.1.pdf)。刷新与渲染不同步、固定刷新下的等待或旧图重复，以及可变刷新/帧倍增条件。本文假想48–120Hz范围是教学参数，非具体产品规格或认证数据；7ms有效扫描时间人为选择，超范围事件只标边界，不模拟具体补偿机制。

## 真实照片

- `originals/photos/crt-monitor.jpg`：[Korea Data Systems Visual Sensations VS-7E CRT Monitor (Made June, 1991).jpg](https://commons.wikimedia.org/wiki/File:Korea_Data_Systems_Visual_Sensations_VS-7E_CRT_Monitor_(Made_June,_1991).jpg)，作者 **CorporateHobbies1911**，2026-06-27拍摄，2026-06-29上传，自有作品，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)；[下载JPEG原件](https://upload.wikimedia.org/wikipedia/commons/5/53/Korea_Data_Systems_Visual_Sensations_VS-7E_CRT_Monitor_%28Made_June%2C_1991%29.jpg)。原文件2486×2268、814870字节；SHA-1 `7eb246b2b720c45934bdda5a2ae031fc134a5bb3` 与Commons文件页一致；SHA-256 `ac924acd54ad1f5226bec99a85c595a2fc2954edd14683580107dfc9bf929de7`。文件名标1991、说明文字标1999，年代信息并不一致，正文不声称具体生产年份。只作为真实CRT显示器物件照片，屏幕无已知撕裂，非本文设备、非任何实测。下载后文件原字节不改，正文直接引用不在assets里另存一份。

## 原创实验配图与复现

- 全18张正文图中，除上列1张照片，其余17幅 `assets/01.png`、`02.png`、`04.png` 至 `18.png` 均为本文原创Python生成的CPU测试画面、人工分数时序与实际实验结果。没有转载游戏截图、真实撕裂照片、驱动性能图或标准中的图。
- 固定模型60Hz精确周期50/3ms、有效15ms、消隐5/3ms、120行均匀扫描，以每行中点决定来源，事件等时优先切换。缓冲内容为已完成的不可变测试帧。行源由事件时刻二分找得，独立算法以每个事件之前的严格早于中点的行数（精确分数和ceil）确定边界。80组7207行完全一致。FIFO、latest固定就绪序列的独立参考用累计就绪数校验；不考虑有限队列资源导致的反压。实际不同系统的读出/呈现机制、扫描方向、像素响应与第一张图到达策略并未测量。VRR取独立7ms有效扫描模型、允许48–120Hz，参数与固定模型不同。没有生成音频。
- `experiment.py`，`results.json`，`figure-metadata.json` 对应真实运行数据和逐图职责；Python、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK字体用于生成。

原创文字与数值图遵循仓库正文CC BY 4.0，照片仍按原CC0授权；第三方文献仅链接，不转载。
