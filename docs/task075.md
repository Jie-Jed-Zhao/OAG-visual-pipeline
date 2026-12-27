# TASK075 · P1 全职业离线衣装

**COMPLETE · OFFLINE_VERIFIED · INTERNAL_ART_REVIEWED · ART_ACCEPTED 待 Human · RUNTIME_NOT_TESTED**

[本地审图入口](../artifacts/task075/review/index.html)　[逐套台账](../reports/task075/ledger.json)　[例外](../reports/task075/exceptions.json)　[恢复](../reports/task075/resume.json)

## 最短审图路线

先看三张立绘 [01–09](../artifacts/task075/review/all-09F.png) / [10–18](../artifacts/task075/review/all-18F.png) / [19–27](../artifacts/task075/review/all-27F.png)，再看战斗 [01–09](../artifacts/task075/review/battle-09F.png) / [10–18](../artifacts/task075/review/battle-18F.png) / [19–27](../artifacts/task075/review/battle-27F.png)。有疑问才查索引的前后对照或原尺寸图。用编号、部位、姿态报告，例如「05F 枪刃」。[七套参考](../artifacts/task075/review/reference.png) 已更新至圣者 C。[指南](class-art-production-guide.md) 保持三尺度和职业差异要求。

总览采用局部近景。索引提供每套 1300 方图与同框 2600×1300 左父右新对照，独立头饰见压力图。战斗为候选读取的默认件与代表头脸装配，每个姿态独立缩放，衣装按节点原始排序与挂点投影。完整姿态名查 [poses](../reports/task075/poses.json)。source0–4 是父包定位用图，qa 是工作诊断，均不作为最终验收图。

## 覆盖与制作选择

|维度|本轮|保留与边界|
|---|---|---|
|静态|47 套，T1/T2/T3 为 9/23/15，男 25 女 22。47 主图、7 Front|保留 09M、10F、11F、12F、13M、15F、24F。73 个肤色槽原样|
|战斗|50 根，男女各 25。268 组，2076 件中改 1482 件，保护可染 594 件|09M、10F、12F、13M 四根 207 件完整保留。54 根合计 2283 件、289 组|
|职业附件|06 忍者、22 龙骑士、26 银辉骑士、27 魔巫女。静态 7、战斗 4|男女共用各自战斗附件，魔巫女帽静态也共用。按对象键去重|
|人工待审|47 静态、50 战斗、4 组附件，合计涉及 50 个职业性别组合|失败和隔离均 0。独立武器、图标、专像、正式检查点不在生产范围|

[工艺脚本](../scripts/task075_art.py) 以原结构为基底，职业材质曲线与局部重画并用。A 局部精修 21 套，B 局部结构重绘 26 套。保留外轮廓、动态肤色、武器握点和袖口层次。18M、20F、22M 经父包试装、Alpha 对照和实包回读后采用 074 试稿。其余按性别单独放置裁片、甲面、折痕和高光。08 的冷蓝毛领与 21 的暖皮革猎装、23 的暗紫裂月和 25 的靛青衣襟按不同视觉重点处理。旧稿的局部线条、原有解剖与形体限制仍可能可见。

[战斗覆盖](../reports/task075/coverage.json) 每姿态依次记录身体渲染引用、拟改且已回读的不同身体件、保留染色件。新 268 组全部有衣装更新。按职业提炼材质、接缝、甲片反光与色带，49 个选定零件另加定位细节。14M 使用骨色与暗红材质、边缘处理，未另加独立定位点。姿态未逐张重画。姿态和换装的选择、动画、着色器、屏幕实际缩放未模拟。四附件见 [附件证据](../reports/task075/attachment.json)。

## 优先例外

1. [头身位置](../artifacts/task075/review/rest.png) 在攻击、跳跃、受击等序列化姿态中可分离、遮挡或交叠。父包与候选同法比较 [44 组](../reports/task075/rest.json)，尺寸、合成 Alpha 与顺序一致。只确认离线现象，不推断实机。沿用 024 的三角形栅格与 043/044 的装配思路，扩展离面旋转与非等比缩放。[权重](../reports/task075/skinweights.json) 中 05M、21F、22M 龙怒待机、27F 共 4 个渲染器有 50 个零权重顶点，预览回落到节点投影。骨骼及网格未改。
2. [忍者、龙骑](../artifacts/task075/review/fit-22F.png) / [银辉、魔巫女](../artifacts/task075/review/fit-27F.png) 强制叠发时可穿盔，浓须穿面罩或帽檐压发。没有据此修改头发、胡须或运行时选择规则。女大法师主图、前景和魔巫女帽各见 8 个 Image +88 预置引用。其余对齐命中含字体、材料与事件中的数值候选，未据此推断新行为。
3. [前景](../artifacts/task075/review/front.png) 的先后关系取静态近似。17M 仅 01，22F 仅 02，不补空槽。[肤色](../reports/task075/skin.json) 为深浅同装对照下方区域 y≥850，0 可以是仅颈部着色。[37 套可染掩膜](../reports/task075/skinMasks.json) 均有未被衣装完全盖住的像素。07 握柄区为固定色，肤色层只到颈部附近。[最高分辨率跳块](../reports/task075/skip.json) 位于 07F 战斗 S1:2678 左缘，仅触及一列。近看仍需注意枪刃边线和握点。
4. [位阶](../artifacts/task075/review/tiers.png) 中 08、21 毛领节奏，22、26 甲片硬度，24M 祭衣气势与 24F 的相对位阶交 Human 判断。小尺寸部分装饰会消失。尚未作人工最终接受。

未来如另获部署和运行授权，可按实有角色抽看一个 Front 持枪组、一个头盔组、一个可染施法组。各抽待机、攻击或受击、施法与一次换装，能遇到再看跳跃、龙怒或地图。无法遇到的样本记 RUNTIME_UNAVAILABLE。无需全职业存档。

## 工程、身份与恢复

[输入](../reports/task075/input.json) · [前置白名单](../reports/task075/plan.json) · [构建](../reports/task075/build.json) · [实际变更](../reports/task075/audit.json) · [前后指纹](../reports/task075/fingerprints.json) · [逆恢复和 mip](../reports/task075/reverse.json) · [正向重放](../reports/task075/replay.json)

- 正式 CP017，HEAD 4b5db0ad1220ae4af887658cdf03bdf9f61d731d。Task070 六件 1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11。直接父包 074-R1 为 995bb2ab86fd9281c6b42cb57d47fad3fb8a2bd31f542289fbd6a6985275e9b8。
- 唯一交付包 [artifacts/task075/package](../artifacts/task075/package/) 身份 **66349412f7cffe03e53d13ebbabd6f6121ee0d1256f8e97d112f41897a134c1c**。只改 resources.assets.resS、sharedassets1.assets.resS。三个序列化文件和 sharedassets2.assets.resS 未变，保留 Mage B。P0 98/98、男备用光头、默认武器与历史资源继续保护。安装 A 及 029/069 独立备份均复核为 829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c。
- [生产脚本](../scripts/task075.py) 按 13 个白名单分组、26 张纹理累计。每次集成核六件，按原图集槽位合并。独立重载比对 2710 个 Sprite，其中 1547 个命中计划、1163 个保护不变。比对中含前期保护样本和本轮同图集邻居，未逐一遍历全部游戏资源。仅写 BC3 颜色半块 3087604 个。mip 0–4 邻居保护区与 Alpha 零差异，分别跳过 1、246、1577、2464、2202 个候选块。更远 mip 保留原状。压缩和远距简化存在色差。
- 工作区根目录只读复核用 `.venv\Scripts\python.exe -B -X utf8 scripts\task075_replay.py`。脚本从 074-R1 内存重放首轮和返工版，逐文件对照并校验交付审图。回退直接选择 074-R1，未部署，无需恢复安装。patch 每条为小端 Q8s8s 偏移、旧色、新色，整体 zlib 压缩。首轮使用 patch；最终版按 [revision](../reports/task075/revision.json) 对其中 11 张改用 patch2，二者都相对 074-R1。保留第一轮台账、证据与变化稿，未重复存整包。
- 需要重建缺失候选时，先复核 [resume](../reports/task075/resume.json) 与 [review](../reports/task075/review.json)。从现有 art、patch、patch2 和报告执行 `.venv\Scripts\python.exe -B -X utf8 scripts\task075.py integrate`，再以同一命令前缀分进程执行 verify、views、poses、contact、compare、locate、extraCheck、index。保留所有历史工具和输入，避免重跑初始建账和绘制入口。不同内容的未知候选会被拒绝。无需写游戏或 Git。

## 实际投入

本地从初始白名单记录到索引生成约 29 分钟，含审图和返工，未涵盖前置阅读与最终复核。27 套静态有返工，其中 17 套一轮、10 套两轮。3 组附件另调整一次。结算时 Task075 产物约 2.38 GB，主要空间为单一六文件包。最值得保留的批量经验是先按对象键保存绘制结果，再按纹理合并；只看缩图容易漏掉重复肩章、枪刃缠线和飞刀尾端重影。外部服务调用 0，费用 0。未访问存档、启动游戏、部署、建立检查点或启动后续任务。
