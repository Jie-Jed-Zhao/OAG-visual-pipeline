# Task063 · FH36 远侧发束与法师披肩

2026-12-26。人工接受 Task062 的 FH13、MH19、FH30、FH32 B、高光、接合、FH36 近侧减量与下颌负形。本次生产只涉及 FH36，已离线核验，待人工验收。法师只做诊断和试稿。正式 CP016 54/98 不变，离线覆盖 91/98，男发 27/27、女发 29/29，七款胡须未动。

[候选包](../artifacts/task063/package/) · [摘要及五文件 SHA-256](../reports/task063/summary.json) · [覆盖](../reports/task063/coverage.json) · [续跑日志](../reports/task063/resume.jsonl)

## FH36 生产

先看 [01 常规对照](../artifacts/task063/review/01.png)、[02 局部](../artifacts/task063/review/02.png)、[03 盗贼与法师](../artifacts/task063/review/03.png)。均为父包和新包分别回读。03 使用 F07、F02、F09。双辫和远侧尖束都在前层，去掉后发仍外挑。后层止于耳侧附近，无中层。[拆层](../artifacts/task063/head.png)的 R 表示去后层，FSH 表示去前发、投影和反光。投影附着于脸部，保留原样。

在 1024 原生层对发根轻收、侧束往内带、发梢略向下转，位移在辫根前归零。高光同场移动。初稿向下位移令 10 个 alpha ≥128 像素超出紧网格。最终将 360 参考坐标中的发尖下移系数从 10 调到 4，整体强度 0.85，两层均无须裁尖或改网格。[参数](../scripts/task063_art.py) · [适配](../reports/task063/fit.json) · [回读测量](../reports/task063/visual.json)

下颌原框透明像素 3871 保持，近侧与双辫下段前层 alpha 哈希相同。高光外扩两像素检查未见越界。CAVEAT · 720 裁区内额面边缘 x468、y331–342 有 12 个露肤增量达到 128 的像素，放大检查与原额面相连，未见孤立头皮缝。眼部框 alpha 最大差 59，达到 128 的差异数为零。[局部证据](../reports/task063/edge.json)

## 法师诊断和独立试稿

[04 发量控制](../artifacts/task063/review/04.png) · [04b 装配拆分](../artifacts/task063/review/04b.png) · [CP013 对照](../artifacts/task063/shoulder.png) · [历史测量](../artifacts/task063/mage/history.json)

女性 S1:44428 的肤色底 R:3057 与阴影 R:2767 在衣服下方，披肩、袖子、颈圈、法杖和胸扣同属 R:3001。核对 Task044 顺序，当前 F07 与既有离线装配逐像素一致。CP013 和 062 的两张肤色资源哈希相同，肩区 (194,585,836,902) 主图 alpha 差异为零。044 改变材质与金线对比，肩线早已存在。未发现离线层序、身体偏移或漏绘一件肩甲的证据。实际引擎投影未复核。

059 的浓密后发填住颈外空隙，但在衣服后方，并不遮住披肩主图。062 与 063 的双辫在前，远侧辫子遮住了窄肩面的一部分。短发、去发时近侧仍宽，法杖和横跨胸口的金线加强左侧重量。三分之四视角、近臂持杖、偏向远侧的胸扣都允许不对称。人工观察得到部分支持，减量让既有轮廓更显眼，不能由此推定肩关节错位。

[05 独立试稿](../artifacts/task063/review/05.png) · [06 跨发型](../artifacts/task063/review/06.png) · [06b 长发](../artifacts/task063/review/06b.png) · [07 组合](../artifacts/task063/review/07.png)

A 为现有装备。建议 B，在 1300 画布上远侧局部向外约 18 像素、肩尖稍降，金边随动，保留颈口与近侧垂褶。C 将外移系数增至 34，同时提起近侧褶线，短发下尖角更抢眼。FH27 和 FH06 的后发改变肩线对比，B 仍能保留透视压缩。两版只保存在 [mage](../artifacts/task063/mage/) 下，未做图集、网格或压缩适配，未入包。07 左列是生产回读，右列为实验。另保留既有法师孤立图形观察项，本轮未扩修。

## 工程边界

[白名单](../artifacts/task063/allow.json) · [构建](../artifacts/task063/build.json) · [审计](../artifacts/task063/audit.json) · [采样](../reports/task063/mips.json) · [恢复](../artifacts/task063/recovery.json) · [回归](../reports/task063/regression.txt)

Task062 最终五文件是直接父包。唯一变化文件 sharedassets2.assets.resS 的 SHA-256 为 10c4a33f133aef3521d96c5e37f74e552dcad598327c69b9bb08cf9adcda17a6。S2:1384、S2:2190 直接引用均只命中 S2:7522，图集占用无重叠。S2:81 修改 2411 个 BC3 块，mip 0–4 邻项保护区零变化，5 及更低分辨率保持父包字节。几何、UV、轴心不变。独立审计 2612 个指纹，恰好两项改变。340 个战斗对照、法师、FH32 B 及其余发型不变。回归 18/18。隔离逆差分 063 → 062 → 059 → 058 r3 → 055 → CP016 各 5/5。

工作盘在构建后断连。人工重接后重新核对父包、日志、候选及逆差分，独立审计和历史对照重新完成。[前](../reports/task063/before.json)与[后](../reports/task063/after.json)保护覆盖安装 A、独立备份、伴随文件、正式基线及离线父包。未部署、启动游戏、访问存档、提交、建检查点或使用外部生成。远距旧 mip、动态遮挡、染色及实机展示仍待验证。

恢复时在项目根运行 .venv/Scripts/python.exe -B scripts/task063_base.py 校验来源与日志。summary.json 的 SHA256 另列 44 项。生产脚本为 task063_art、build、audit、mips，诊断与审图为 mage.py probe、review.py hair、review.py mage、detail.py、long.py，均带 task063_ 前缀。finish.py 汇总。现有产物无需重建。trial1 是未采用的初稿。等待人工决定。

复盘议题留存 · 单一视觉组件改善可能使另一组件原先被遮蔽的问题显现。后续流程评估可考虑视觉依赖、遮挡和联合验收，本次不展开复盘。
