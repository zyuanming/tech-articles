# 来源与实验
- SQLite [Write-Ahead Logging](https://www.sqlite.org/wal.html)，end mark、读取快照、checkpoint、WAL复用及checkpoint starvation；[Isolation in SQLite](https://www.sqlite.org/isolation.html)，WAL模式快照隔离。
- SQLite [Database File Format §4](https://www.sqlite.org/fileformat2.html#walformat)，WAL 32字节文件头，24字节帧头，完整数据库页；帧头页号、提交数据库页数非零是事务结束。
- SQLite [PRAGMA](https://www.sqlite.org/pragma.html#pragma_wal_checkpoint)，PASSIVE不等待、返回值三列，TRUNCATE；[wal_autocheckpoint](https://www.sqlite.org/pragma.html#pragma_wal_autocheckpoint)，自动PASSIVE及阈值；[Transaction](https://www.sqlite.org/lang_transaction.html) 延迟BEGIN和事务结束。
- Python [sqlite3](https://docs.python.org/3.12/library/sqlite3.html)，isolation_level=None下显式BEGIN/COMMIT，Connection.in_transaction。
- experiment.py 实际使用本地临时文件，四组连接/提交/检查点独立重建：在0前pin（手动），在2后pin（手动），自动阈值1无长读，与自动阈值1有长读。固定4096页，SQLite 3.55.0，Python版本见JSON。程序仅使用自建数据库，无第三方真实数据，observed-wal.bin 是第一组第六次提交后未检查点的实际24,752字节数据，含随机salt所以独立重跑二进制SHA可不同；结构、帧、提交标记、长度和结果可复验。实际主库SHA比较同组前后但不把其他环境SHA视为必然一致。15原创图由render.py读取experiment.json生成，不是磁盘性能测试。无真实数据库配置修改。
