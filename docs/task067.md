# Task067 · 发型接合定点修正

2026-12-26。人工已完成 066 整体审图，满意整体及胡须表现。本轮九款已修正，待人工定点验收。正式基线 CP016 54/98，离线 98/98。唯一候选为 [r3 六文件](../artifacts/task067/r3/package/)，直接来自 065。外层 package、review 是首轮试版，r2 只有中间稿。不得混用。

[01 总览](../artifacts/task067/r3/review/01.png) → [04 MH01 与正常对照](../artifacts/task067/r3/review/04.png) → [02 耳鬓](../artifacts/task067/r3/review/02.png) → [03 额角与后颈](../artifacts/task067/r3/review/03.png) → [05 自然发色](../artifacts/task067/r3/review/05.png) → [06 保持原样](../artifacts/task067/r3/review/06.png)。01–04 同框左 065、右 067，冷白深肤、MF07 或 FF07。05 为弓手 MF07 与法师 FF01。06 为未改项。全部从实际包回读。

|目标|S2 Sprite|取舍|
|---|---|---|
|MH01|1308|后侧直折局部内收，补耳上下接合。保留两枚外挑尖角与前额遮眼。|
|MH05|1551、1943|沿耳弧延续鬓根，远尖与投影同步收回。|
|MH06|1733|只补耳上细线。未贴平前垂长束。|
|MH08|1780|接上耳顶和耳下发束，保留不规则尾尖。|
|MH14|2019、1254|收拢远额短束与投影，接近耳发根，复查 MF07 眉眼。|
|MH38|1605|仅移中间层远侧发根，保留外翻尖束。|
|FH05|1597、1298|沿耳上缘接回鬓角，校正远侧发尖与投影。|
|FH06|1158|合拢三角开口。后发与马尾已连续，保留后侧原画。|
|FH07|1220|补耳上与耳后至后颈的断口，保留颈部下方留空和不对称轮廓。|

[回读测量](../reports/task067/r3/review.json)按 1300 画布、alpha <128。FH06 与 MH06 原问题框分别 106→0、6→0。九款耳区 [425,450,510,625) 无封闭透底。远额 x680–749、y430–484 逐行查轮廓间空隙，MH14、MH38、MH05、FH05 由 47、49、17、14 行降为零。首轮回读发现发尖移后旧投影越缘，MH01、MH08 耳后有细缝。r2 调整投影和接合，r3 再顺耳缘收窄 MH08 补片、补齐 MH01 下端。放大仍可见短折线及 BC3 细锯齿。正常尺寸未见新增明显遮眼或失去耳形。

[56 款局部筛查](../artifacts/task067/screen.png)复用 066 高反差图，九款与 065 重装裁区逐像素相符。FH01、MH07 耳上同类透底清楚，耳区封闭透明像素合计 213、354，建议另行判断。MH24、MH18 是向外敞开的发际缺口，意图不明。均未修改。MH02 人工确认正常，保留。FH36 现状可接受，保留 063 版本及 064 B 内移提示，兼顾近侧、下颌负形、辫根、上下重量与轻微前倾感。FH32 保持 061 B。

## 工程交接

[摘要与身份](../reports/task067/summary.json) · [逐款状态](../reports/task067/coverage.json) · [白名单](../artifacts/task067/r3/allow.json) · [构建](../artifacts/task067/r3/build.json) · [回读](../artifacts/task067/r3/audit.json) · [采样](../reports/task067/r3/mips.json) · [恢复](../artifacts/task067/r3/recovery.json) · [回归](../reports/task067/r3/regression.txt)。

集合 SHA-256 为 `be7e4f3ef4bac67b8a2b0b6a7384e9bae32273db4843eac39750a7cb76b6cdf9`。仅 sharedassets2.assets 及其 resS 改变。七张纹理共 3486 个 BC3 块，八个前发、一个中层、三个投影。MH05、MH08、MH14、FH07 旧紧网格裁到修正区，改用原槽矩形网格，保持轴心、UV、分辨率和槽位。直接引用均只命中对应外观行。2693 项指纹差集恰好 12 项，340 个战斗对照不变，未改身体、耳、脸、胡须或 Mage B。包内 resources.assets 必须与 resS 配套。相对原生画稿 alpha 差达到 128 的像素为零。

CAVEAT · mip 0–4 邻项保护区解码变化零，mip 5 起未动。局部 mip 4 平均 alpha 偏差最高约 30/255，远距可能保留旧边。MH04、法师历史孤立图形和动态装备、特殊角色消费等仍未实机验证。

隔离逆恢复 067 → 065 → 064 两级各 6/6，再独立撤回 064 的 8 处配套文件修改。064 → 063 → 062 → 059 → 058 r3 → 055 → CP016 各级 5/5。安装恢复只用原版 A。[前](../reports/task067/r3/before.json)与[后](../reports/task067/r3/after.json)核对父包、CP016、安装 A、独立备份和原始配套文件。回归 18/18。未部署、启动游戏、访问存档、提交或创建检查点。

[进度](../reports/task067/resume.json) · [r3 增量记录](../reports/task067/r3/resume.jsonl)。已有包只核验，根目录用 .venv/Scripts/python.exe -B scripts/task067_base.py。生产脚本前缀 task067_，顺序 base start、screen、art save、plan、build、audit、review、recovery、mips、test、finish。保留所有逆差分。下一步仅人工定点审图。
