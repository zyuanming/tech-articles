# 来源与图示权利

- [Hugging Face Tokenizers 官方 Quicktour](https://huggingface.co/docs/tokenizers/v0.23.3/en/quicktour)、[Hugging Face LLM Course BPE](https://huggingface.co/learn/llm-course/en/chapter6/5)：BPE训练、分词与字节词表说明。独立编写教学语料、推导和测试代码，不复制官方课程的示例训练文本或图片。
- [PyPI tokenizers 0.22.1](https://pypi.org/project/tokenizers/0.22.1/)：[Hugging Face 上游源码仓库](https://github.com/huggingface/tokenizers)，上游 Apache-2.0 许可证；依赖由读者通过 requirements.txt 安装，不把第三方软件包或源码复制入库。
- experiment.py：AI 辅助编写的原创真实开源库本地实验，使用全部256种字节的初始字表和合成语料训练三套 ByteLevel+BPE 分词器，无下载模型、无真实用户数据；没有特殊token、normalizer、额外前缀空格；ByteLevel默认 use_regex=True，预切分控制实际记录 cat!a 与 cat a，不跨预切分边界。ByteLevel的可逆字节符号映射是标准实现方式，脚本以全部256个映射集合与实际库字表比较，并用解码断言检查实测输入。
- 生成的三份实际分词器文件（toy-tokenizer.json、english-tokenizer.json、chinese-tokenizer.json）为本实验原创语料的实际训练结果，并非第三方模型资产。measurements.json 保存实际 token raw string、字节、ID、解码及逐轮独立频率计算；不声称每个现有模型具有相同 token 数或编码。
- 全部8图为真实训练/编码数据的原创可视化或流程说明，未复制第三方图。原创正文、训练结果、示例与图按仓库 CC BY 4.0 内容许可，排版使用 Noto CJK。
