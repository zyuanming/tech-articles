# 来源和实验边界
- [FIDE Laws of Chess](https://handbook.fide.com/chapter/E012023)，3.1、3.6、3.9：己方占格、马的几何走法、王的安全。
- [Stockfish bitboard.h](https://github.com/official-stockfish/Stockfish/blob/master/src/bitboard.h)、[position.h](https://github.com/official-stockfish/Stockfish/blob/master/src/position.h)，现代开源引擎采用位棋盘的源文件入口；不声称本实验与 Stockfish 指令实现相同，不复制代码。
- [Knight on chess board V&A Waterfront](https://commons.wikimedia.org/wiki/File:Knight_on_chess_board_V%26A_Waterfront.jpg)，Nkansahrexford，2014-09-29，CC BY-SA4.0，原图未修改；EXIF方向保留。
- [Knight Chess Piece](https://www.metmuseum.org/art/collection/search/464233)，The Metropolitan Museum of Art，17.190.231，英国约1250年；[原图权利](https://commons.wikimedia.org/wiki/File:Chess_Piece_in_the_Form_of_a_Knight_MET_DT225439.jpg) CC0 1.0。本文未声称当时的棋规与现代一样。
- Python render.py 本地实算与独立坐标枚举验证全部64个格、1024固定种子随机位棋盘；位运算固定64位、逻辑右移。只验证几何攻击及示例占据过滤，不是完整合法棋步生成/速度基准；附 experiment.json 及 figure-metadata.json。13幅自绘图，无引擎截图。
