# 依据、实际实验与范围

- ITU-T [H.264 Recommendation](https://www.itu.int/rec/T-REC-H.264) 及[2024历史版完整标准](https://www.itu.int/rec/dologin_pub.asp?id=T-REC-H.264-202408-I!!PDF-E&lang=f&type=items)，参考帧、帧内/帧间预测、运动补偿和编码语法。本文没有复制标准图。
- [FFmpeg libx264 选项说明](https://www.ffmpeg.org/ffmpeg-codecs.html)，[FFprobe](https://www.ffmpeg.org/ffprobe.html)。
- 本文所有15幅图与两份无声MP4均为作者原创数据：draw.py实际通过FFmpeg 7.1.6-0+deb13u1（ffmpeg -version 实际读取）；运行参数见脚本，固定seed 260230。calculation.json保存真实ffprobe帧类型和包字节、容器文件字节、RGB逐帧解码MAE/PSNR，实际 16×16 RGB SAD 扫描和只搬移物体的预测反例。不是H.264运动向量/残差位流解析；简单教学模型不冒称真实编码器内部输出。相同CRF18并非等质量对照，源RGB与YUV转换后RGB之间的误差包含颜色格式变换。两视频未添加音乐或音频。
- AI辅助研究、写作、原创数组/配图生成及验证。正文和原创图 CC BY 4.0；可复跑脚本及原创测试视频供读者核验。
