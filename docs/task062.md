# Task062 · M3 发型修正生产

2026-12-25。人工已选定结构，接受 Task060 接合、高光方向，评价为“明显改善，现在的发型表现相当清爽”。本次候选已产出并通过内部离线核验，待人工验收。没有实机验证、部署、提交或建立检查点。CP016 54/98 仍为正式基线，058 r3 65/98 为已接受离线父包，直接生产父包 059 和本包均为 91/98。男发 27/27、女发 29/29，剩余 7 款胡须未动。

[候选五文件](../artifacts/task062/package/) · [证据摘要与哈希](../reports/task062/summary.json) · [覆盖](../reports/task062/coverage.json) · [恢复日志](../reports/task062/resume.jsonl)

## 审图顺序

1. [03 下颌负形](../artifacts/task062/review/03.png)、[01 直接父包对照](../artifacts/task062/review/01.png)、[02 人工选稿与回读](../artifacts/task062/review/02.png)。02、03 标为 061 的列是实验预览。059 和 062 均从对应包独立离线装配。
2. [04 五处接合](../artifacts/task062/review/04.png)、[05a 深发](../artifacts/task062/review/05a.png)、[05b 深发](../artifacts/task062/review/05b.png)、[05c 朱红](../artifacts/task062/review/05c.png)。
3. [06 五款配色](../artifacts/task062/review/06.png)、[08 装备与续接](../artifacts/task062/review/08.png)、[07a 男发](../artifacts/task062/review/07a.png)、[07b 女发](../artifacts/task062/review/07b.png)、[09 观察项](../artifacts/task062/review/09.png)。全览用加号标出全部 29 款改动。

## 结构和接合

|人工选择|实际生产|
|---|---|
|FH13 D|保留耳后短束、偏分和颈侧空间，选稿已含发根修补，只应用一次。|
|FH36 D 加负形修正|从未垫色的 D 后发重建下颌开口，保留前发、刘海与双辫，近侧散发向肩后延伸并收尖。|
|MH19 D|保留高峰、侧扫和马尾张力，尾部在左、下裁区边缘渐接原生长度。|
|FH30 D|保留锯齿刘海，移植错落的侧束与阴影。|
|FH32 B|仅改后发 S2:1600，保留低强度反光。720 裁区回读 alpha 平均绝对差相对 B 为 0.138，相对 D 为 5.701，量程 255。D 仅作排除对照。|

FH36 画面右侧局部框 (383,464,495,580) 中，扣除前景遮挡后，原 D 后发贡献约 3827 像素，另加补片仅约 50。撤去补片仍有整块发色。[分层测量](../reports/task062/jaw.json)与[拆层图](../artifacts/task062/jaw.png)支持同时重画后发。修正后同框装配 alpha 小于 128 的像素从 0 增至 3871。露出实际背景，未画固定底色。已看冷白、深发、棕色、银发深肤及 Rogue、Mage 装配。其余区域的透底按角色关系判断。

MH06 只补耳上三角，保留额边分束。MH39 原前发方案有 55 个 alpha ≥128 像素越槽，改用 S2:1463 中层，保留前束描边。[局部比较](../artifacts/task062/join.png)依次为父包、试补前层、试补中层。FH08 修补高束下楔形，FH41 合拢上方月牙，保留下方细分束。FH06 耳上三角仍值得单独评审，仅改其高光。MH19 额边保留，MH37 和 MH46 对照未动。详见[回读局部检查](../reports/task062/detail.json)。

## 高光

核对 56 款静态槽。45 个独立 Glow 中，强度较高的 37 个逐款筛看，修改 26 个。保留底稿随色笔触，未重做 Task056 C。每个 Sprite 的处理及依据在[白名单](../artifacts/task062/allow.json)，强反光初筛见[调查图](../artifacts/task062/survey.png)。

- E 共 16 个。FH01、FH02、FH06、FH08、FH09、FH13、FH16、FH17、FH21、FH27、FH36、MH02、MH06、MH09、MH10、MH19。长弧或强横带沿发束渐弱，保留不等强度反射。
- C 共 10 个。FH05、FH07、FH11、FH22、FH30、FH35、MH05、MH07、MH14、MH28。较短或已有分段的亮笔柔化，避免再切成虚线。
- 另 11 个因细短、较弱、已有断续或需保留局部材质而维持。FH03、FH25、FH29、FH34、MH03、MH04、MH08、MH20、MH23、MH31、MH33。8 个低强度层、10 个无独立层的款式及 FH44 Misc 均未调光。
- 回读中 alpha ≥24 的高光在发色遮罩外扩两像素后未检出越界。FH17 E 与 MH14 C 相对 060 对应局部 alpha 平均绝对差为 0.27 和 0.51。小尺寸 MH14、MH28 亮笔偏淡，建议人工留意。

## 生产与复核

[预检](../reports/task062/plan.json) · [引用](../reports/task062/consumers.json) · [原网格适配](../reports/task062/fit.json) · [构建](../artifacts/task062/build.json) · [审计](../artifacts/task062/audit.json) · [mip](../reports/task062/mips.json) · [逆恢复](../artifacts/task062/recovery.json) · [回归](../reports/task062/regression.txt)

依据 1300 装配原点 (210,110) 反映射局部图层，MH19 原生 1300，其余结构款 1024。保留裁区外内容或重建长发续接。原图集槽位、尺寸、轴心和定位不动。FH36 后发 S2:1481 和 MH19 前后发 S2:1591、S2:2125 的新轮廓超出旧紧网格，按槽矩形重建两三角形，复用原缓冲长度。柔光边缘限制到对应网格。25 张纹理按 BC3 块写入，接合限定在差异框，累计 170086 块。仅 sharedassets2.assets 与 sharedassets2.assets.resS 发生变化。与父包对比，2612 个指纹中 41 个静态 Sprite 颜色或透明度变化，41 个均有 alpha 变化，精确匹配白名单。340 个战斗对照零变化。回读与画稿的局部 alpha 平均绝对差最大 1.19，无绝对差达到 128 的像素。

静态直接引用均指向预期发型记录。按对齐指针筛查的间接角色候选包括 TestTwoHander、RecruitMage、RecruitPriest、RecruitShieldbearer、TestShield、TestRogue。它们引用通用发型记录，未改角色数据，实际性别槽、菜单与使用情况需实机确认。

WARNING · mip 0–4 对邻项留保护区，变动纹理数依次为 25、25、25、24、18。mip 3 个别局部相对完整下采样 alpha 平均绝对差约 17.78。mip 5 及更低分辨率字节不变，远距可能回到旧轮廓或反光。MH04 历史远距问题仍在。矩形网格的透明边缘、动态装备遮挡、中层次序、染色、特殊角色和战斗外观仍需另行实机核查。

隔离内存逆差分 062 → 059 → 058 r3 → 055 → CP016，四级各 5/5。历史回归 18/18。[生产前](../reports/task062/before.json)和[生产后](../reports/task062/after.json)均验证安装 A、独立备份、伴随文件、CP016、058 r3 与 059。至终检 712 秒，外部生成调用与费用为零，实际额度未知。

## 恢复入口

项目根目录运行 `.\.venv\Scripts\python.exe -B scripts/task062_base.py` 核对父包、保护状态、恢复记录与候选文件。另按 summary.json 的 SHA256 核对脚本、报告、原生图层和图版。已有包无需重建。draft 只保留早期 MH39 前层越界试验，禁止用于发布。生产脚本按 base.py start、survey、plan、art、build、audit、mips、review、detail、finish 排列，后九项文件名均为 scripts/task062_名称.py。仅在新工作副本中重建。验收前不部署，未授权下一任务。
