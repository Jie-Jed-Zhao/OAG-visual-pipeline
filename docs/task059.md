# Task059 · M3 通用发型收尾

2026-12-25，离线工程核验通过，等待人工审图。正式 CP016 仍为 54/98，Git `fddfb318183a0ac4dcbad9d7975c30fa378f8c66`。人工已接受的离线父包 Task058 r3 为 65/98。本批新增男发 14、女发 12，候选男发 27/27、女发 29/29，通用发型 56/56，总计 91/98。余 7 款胡须未动。

[候选五文件目录](../artifacts/task059/package/) · [摘要与 SHA-256](../reports/task059/summary.json) · [覆盖明细](../reports/task059/coverage.json) · [恢复日志](../reports/task059/resume.jsonl)

唯一变化文件 `sharedassets2.assets.resS` 的 SHA-256 为 `9b75dd916ec184bf70f683053585993a20386db14bea5f14d8abc3c5139db51d`。其余四文件与 r3 一致。未部署、未启动游戏、未访问存档、未提交或建立检查点。

## 人工审阅

1. [03 男发冷白](../artifacts/task059/review/03.png)和[04 女发冷白](../artifacts/task059/review/04.png)覆盖全部新增款。重点看 MH19、MH33 后披与肩甲，MH20、MH46、FH17 遮眼，FH27 卷度。
2. [06 接合](../artifacts/task059/review/06.png)及[09 深色分缝](../artifacts/task059/review/09.png)。FH41 左侧束间露肤最明显，MH46 有细缝，MH37 有小点。父包已有，边缘有描线，保留原束间留白。是否符合审美由人工判断。
3. [05 多色](../artifacts/task059/review/05.png)、[07 装配前后](../artifacts/task059/review/07.png)、[08 立绘与战斗](../artifacts/task059/review/08.png)。检查深色层次、编发末端、职业装备和战斗辨识度。
4. [01 男发全览](../artifacts/task059/review/01.png)及[02 女发全览](../artifacts/task059/review/02.png)检查差异性。加号标识本批。

九页均从重载包装配，对照格取 r3。中层放在头部描线之上、五官之前，来自离线观察，实际 UI 顺序待验证。工作目录的 guide、first、middle 只用于预览诊断，最早的 guide 缺中层，first 的头部描线压在中层上。以 review 目录为准。

## 证据与取舍

- [映射](../reports/task059/map.json)核对 r3 的 47 个 Hair 对象、男女前中后数组、预制体与渲染器。对照 055 和 058，余项唯一引用静态 97、战斗 86。处理静态染色前层 26、中层 10、后层 22，保留投影和反光。战斗按组件染色数组核实，52 个唯一发色 Sprite 各处理一次。H01/02/03/04/05/06/08/09/29 共享关系保留，MH03 C、MH04 E、H08 战斗未变。
- [补充引用检查](../reports/task059/indirect.json)覆盖两份 sharedassets 和伴随 resources 的相关对象。RecruitPriest 引用 FH13，TestShield 引用 MH39，经通用槽继承外观，未改角色自身。未确认运行时是否使用。对齐字节搜索还命中物品、升级和任务等记录中的 1000、2000，结合类别及相邻字段判断为数值巧合，未当成已证实的 Sprite 引用。静态检查不能穷尽运行时加载。
- [逐款发流](../scripts/task059_flow.py)按原分束绘制，056 C 同一干净输入生成无笔触底稿与完整笔触稿，只混合一次，后者占 40%。MH47 剃短侧面保留颗粒，不加长笔。战斗沿用 030 的小尺寸色阶处理。首件 MH14、MH19、MH33、MH37、FH27、FH43 先看组合冷白与暗色。26/26 初稿保留，画稿返工 0，无统一削薄或几何调整。修正本批预览中层遗漏及顺序，审计排序对未索引的 S2:1609 等回退到 ID。
- [计划](../reports/task059/plan.json)与[事前白名单](../artifacts/task059/allow.json)记录 UV、网格、图集邻项及画稿摘要。[构建](../artifacts/task059/build.json)只写 BC3 颜色半块，保留同目录 .undo。[独立回读](../artifacts/task059/audit.json)从 CP016 控制集并入通用槽及图集用户，复核 r3 的 2612 项，含 340 战斗控制。变化 58 静态、52 战斗，与白名单相等，alpha 变化 0。五官、鼻、身体、装备、胡须与历史发型保持。
- [mip 检查](../reports/task059/mips.json)覆盖 41 张纹理，0–4 级邻项及一像素边缘无变化。S2:825 和 S2:26 第 4 级无可见增量。5 级起保留父包字节，本批无布局移动。MH04 旧布局远距采样、淡出和跨级跳变仍待实机。BC3 细线仍有量化。[战斗装配](../reports/task059/battle.json)取 8 款各 4 个序列化姿态，菜单、实际过滤、动画曲线与动态遮挡未验证。
- [回归](../reports/task059/regression.txt)18/18。[内存逆差分](../artifacts/task059/recovery.json)逐级至 r3、055、CP016 均 5/5。安装恢复仅用原版 A。[生产前](../reports/task059/before.json)和[生产后](../reports/task059/after.json)核对 CP016、r3、安装 A、独立备份各五文件及安装 resources.assets。
- 首次保护脚本开始至末次保护检查约 13 分 03 秒，不含前期阅读和收尾文档。外部生成 0 次，费用 USD 0，人工干预 0。058 交接足以恢复身份、材质和回滚链。余项多了实质中层，旧装配不能直接套用。

## 复核与重现

在根目录执行 `.\.venv\Scripts\python.exe -B scripts/task059_base.py` 复核保护状态、日志与摘要引用。已有完整候选无需重建。若中断按 resume.jsonl 末行继续，复用前核对画稿摘要。包目录存在而无 build 时保留残件，使用独立工作副本从已验画稿重建，不覆盖已有包。

从干净工作副本重现时保留所有历史输入，两个 task059 输出目录应为空。以下各项按顺序使用同一项目 Python 和 `-B scripts/task059_` 前缀，断言须开启。

1. `base.py`、`map.py`、`plan.py`、`art.py first`。查阅首件，另用 `probe.py` 可重现早期诊断。
2. `art.py all`、`build.py`、`audit.py`、`mips.py`、`consumers.py`。
3. `review.py`、`review.py units`、`detail.py`。检查九页后执行 `finish.py`，该入口包含历史 unittest 回归及保护复核。复现运行的耗时、人工审阅和试作记录需按当次事实另记。
