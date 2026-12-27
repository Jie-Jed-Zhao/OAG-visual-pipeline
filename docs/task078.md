# REPORT ← Codex @Task078

M3-5 · P2 固定角色与叙事美术调查 · 本地只读 · 2026-12-27

**[打开离线图录](../artifacts/task078/review/index.html)**　[五人横排](../artifacts/task078/review/fixed.png)　[34 组表情](../artifacts/task078/review/expressions.png)　[事件接触表](../artifacts/task078/review/narrative.png)　[续查索引](../reports/task078/resume.json)

建议从 **Daryl** 试一套有明确角色链、动作变化小且可对照双容器的静态样本。第二套用 **Alissa** 检查抱臂、侧脸和哭泣。此次仅完成盘点、评价和本地审图，未开展生产。图录可能包含剧情线索。

## 可复核基线

- 根目录 `__WORK_VOLUME__\OAG-Workspace`。HEAD `3b1787b7365a70cb5a320069c6beac8d20441baa`，父提交 `4b5db0ad1220ae4af887658cdf03bdf9f61d731d`。既有 AGENTS.md 差异和未跟踪维护材料保留。
- [基线](../reports/task078/baseline.json) 对文件名排序的小写 SHA-256 映射做紧凑 JSON 哈希。唯一父包 artifacts/task076/package 六件 `1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444`。安装 A 与独立恢复源各 6/6，均为 `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c`。沙箱内严格路径解析出现 WinError 5，保留检查在获准的主机环境完成。R、S1、S2 分别为 resources、sharedassets1、sharedassets2，CP018 的每条资源流只取同包。女法师 B 的 R:3001 沿用冻结网格。
- [身份](../reports/task078/identities.json) 从 [对象与反查](../reports/task078/inventory.json)、[场景、字段与本地化](../reports/task078/containers.json) 交叉核对。R、S0–4 与 level0–4 共 665,669 对象，映射行为 192,172，SpriteRenderer 4,991。六个序列化资源文件独立检索 6,326 个 Sprite。场景按 UI 层级与目标引用检查。用本地包自带同类 TypeTree 与三个引用类型描述补齐解析，未反编译。字段解码、树内引用与对齐偏移候选分列。
- CP018 已冻结通用静态 98 槽、单列光头、27 职和静态与战斗各 54 套、4 组职业附件。独立武器保留。下列差异仅为 mip0 网格遮罩后的逻辑 RGBA，不用 atlas 或流变化代替单图结论。

## A　记录、身份与画面

S2:8021 的 +44 数组为 5 人，+108 为 59 个 NPC。15 个 Character 逐条见 inventory.characters，其中 5 固定、6 测试候选、3 招募候选、1 基础对象。名称、token、数组成员、专像、模板与反查分别记录。23 个 CharacterTemplate 中 5 个自定义模板一一对应固定角色。其余未认定为新增身份。

|角色 / 默认职业|Character → 包装器 → 专像|NPC → 标准图|情绪槽 / 独立帧|战斗发 / 脸|普通脸静态、战斗变化|默认战斗躯干变化|
|---|---|---|---|---|---|---|
|达瑞尔 Daryl · Archer|S2:10937 → 10725 → 1631|S2:9064 → 1175|2 / 8|7483 / 7470|4/4，3/20|40/42|
|艾莉莎 Alissa · Mage|S2:9040 → 10724 → 1562|R:19888 → 3124|3 / 12|7484 / 7469|4/4，10/17|39/66|
|弥砂莎 Misasa · Rogue|S2:9089 → 10728 → 1598|R:19915 → 3662|1 / 4|7485 / 7479|5/5，0/10|38/64|
|塞琳 Selene · Priest|S2:9131 → 9134 → 2291|S1:45712 → 2063|3 / 10|7486 / 7467|专用脸无静态槽，0/4|20/40|
|艾兰 Elan · ShieldBearer|S2:10944 → 10726 → 2313|S2:9065 → 2192|4 / 16|7482 / 7468|4/4，17/17|35/35|

表内箭头省略的容器沿用该列首项，发脸均在 S2。五张 1024 方形专像及五张标准图均未改，达瑞尔和艾莉莎标准图各 2048×2015。五条专像链和这两张标准图同时匹配 Task072 的 A 指纹。第六张专像为同一人的另一状态。S2:10282 的 EventDecisionResults[0] 效果 24 经 +852 → S2:10727 +92 → S2:1776 MisasaNoMarkPortrait，AA 有对应事件链。触发、持续或实际替换未知。

**DISCONFIRM**　已知两张 NPC 图不能代表表情总数。59 条记录有 55 条设置标准图，去重 41 图，含 Invisible。42 份配置中 34 非空，163 个槽的槽内去重数相加为 547，13 张跨槽复用后为 534 张。标准图中 17 张与帧同像素。六张专像、41 标准图和 534 帧构成 581 个不同对象、564 种 RGBA。它们包含重叠用途，不能按图逐张计稿。

- 除 5 人外，27 条有明确人物形象、名称或称谓和台词引用，列固定叙事形象候选。例有霏欧拉 Fiola、法肯 Falken、伊登 Eden、诺拉 Nora、吉尔伯特 Gilbert。另列 Fran 有图无该表台词、魔巫女相关 3 条、剑与宝珠 2 条、通称士兵 1 条、通用图 7 条、透明占位 9 条、空标准图 4 条。此分类不确定全游戏独立人物总数。
- 圣谕者 / 莉莉、铁壁护卫 / 泰德里克各为同记录备用名。两条魔巫女同本地化键、不同图，神秘的女人与其中一条共图。Elan 的 ELAN_01 通过本地化 ID 连到 ELAN。人工观察的女主教奥拉未绑定；莱奥拉只命中子串，不能判断固定或生成。
- 169 Dialogue、661 DialogueScene、224 DecisionEvent、132 SimpleResultEvent、553 EventDecisionResult 按字段核出 145 张事件或背景图。另有候选与技能树、群像、职业插画。S2:2010、1186、2123 为与人物形象相似的事件图，可能沿用原构图；S2:1378、2178 的弥砂莎特写、S2:1184 与 1407 的握手等须另看手势和镜头。见图录的叙事部分。未据名称硬绑人。
- S2:8020 +52 得 182 BaseNonPlayableCharacter 和 8 EnemyBoss，138 条经 GUID 和子对象名接 120 张战斗肖像，52 条肖像 GUID 为空。扫描的 122 图中 BanditKingUltimate 和 Unknown 未被该数组直接绑定。S2:8096 的 Bodyguard_BattlePortrait 指向 AA:1917003224324467032，预制根为 AA:-3536704586798801411。165 根中 12 个另有随机装配路径线索。战斗记录含敌人、变体和分身，未当作新增队员。

## B　显示与验证边界

[显示矩阵](../reports/task078/display.json) 列 11 个场景、代表对象、24 组 Task013 历史方法及证伪所需的最小证据。386 个 PortraitUI 由 378 个场景对象和 8 个资源对象去重组成。实例、预置、实际调用与运行值须分开。

- 历史 setCharacter 的 IL 91–119 分支，123–218 原生组装，309–320 用户图，805–822 专像。36 个用户图居中槽预设不能充当专像数量。GetCustomPortrat 缺完整指令，未补写实现。详情、编成、招募、事件、回合与隐藏头像有入口线索，实际选图仍取决于类型、用户图与运行值。
- 55 条 NPC 记录在场景中有 6,110 次非空引用，含 585 次 HideNPC。460 行指向空配置，另 5 行在非空配置中缺同值槽，涉及 Alissa、圣谕者和 TrainerPaladin。Alissa 的 R:20909 第 4 行（零基）为 10，配置为 0、1、13。优先比对该行与相邻已匹配行的实际来源，未判漏画或故障。
- **人工观察**　Task077 确认过目标职业预览。Task078 后续确认 Daryl 与 Alissa 均可显示可用的进阶职业战斗外观。安装身份、具体进阶职业与部件保留未知。另次蓝发男弓手和女主教观察独立保留，序列化默认法师与后来主教可并存。
- **未来建议**　仅在另获验证授权后，以两人各一组可达的当前与目标职业画面对照，记录版本、职业、发梢、眉眼、颈缘、遮发、层序及职业根衔接。可避免为预览实际转职或收齐存档。两人均用普通脸，若可达再用 Selene 看特殊脸。预览不能证明完整实战同路、所有人物及职业组合、CP018 兼容或转职后专像切换。保留默认身份专像属美术取向。
- [战斗部件](../reports/task078/components.json) 与 [五人离线示意](../reports/task078/assembly.json) 复核 54 个职业根的发脸挂点。五个特殊 Hair、一个特殊 Face 均无静态槽，共 14 个战斗 Sprite 全未变。S2:1139 经 S2:5955、6092 同时属于 CustomFace01 和 Freckles。攻击与吟唱共用 S2:1079。FaceExtra 14 条含职业 4、饰品 6、特质 3 和 Freckles。龙怒脸及临时替换条件未证。示意使用默认职业、预制武器和静止姿态，未模拟动画、实际装备或进阶职业。
- [逐图差异](../reports/task078/coverage.json) 六件内定向核验 810 图，225 图有变。五个默认职业主图和四组职业附件均可见既有生产变化。职业和通用脸在对应路径选中时才间接受益。Daryl 两件未变躯干图无可见像素。未变项不自动成为待画清单。

## C　制作估量与风险

**WARNING**　六件外另有 AA 与 DLC。二者均在 `__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data\StreamingAssets\aa\StandaloneWindows64\`。目录索引为上级 catalog.json。详细哈希、CAB、引用、流区间见 containers.json、[bundles](../reports/task078/bundles.json) 和 [replicas](../reports/task078/replicas.json)。

- AA 为 defaultlocalgroup_assets_all_6f0febe18f12f003f31c475d8d33d372.bundle。DLC 为 dlc_package_assets_all_33a5642fad1a8da55b8698073f33f0f9.bundle。已查 534 个对话帧、122 个战斗肖像、9 个标准图对象。另 199 个对象均与六件内对应图同像素，含 3 专像、48 对话相关图和 148 事件或背景图。
- Daryl、Misasa 在 AA 有独立 Character 和专像链，另有无印记版。14 NPC、240 Base 包内记录按 ID 回接，未据此加人。合计抽查 1,674 个 Sprite 对象，按尺寸与当前 RGBA 去重 1,274 种，含职业、战斗、物件与候选。相同哈希不等于同一可写对象。需先区分使用哪个容器、是否要同步与如何独立恢复。CP018 六件和现有恢复源未覆盖包外写入。包外变更需新增授权、独立基线、目录和依赖核验、恢复方案。未扩包。

[制作单元](../reports/task078/production.json) 以 [帧差](../reports/task078/variants.json)、[姿态一](../artifacts/task078/review/poses1.png) 和 [姿态二](../artifacts/task078/review/poses2.png) 为依据。以下为嵌套方案。姿态数为目测可共用构图的工作假设，槽内还有表情、开闭口、手势和遮挡细修。技术位置含同图候选，实际修改数待核。

|方案|主构图约数|专像输出|槽 / 帧|不同像素 / 关联位置|
|---|---:|---:|---:|---:|
|最小有价值样本 Daryl|1|1|2 / 8|9 / 18|
|五名固定队员|7|6|13 / 50|56 / 125|
|建议 M3，另加 Fiola、Falken、Eden、圣谕者|20|6|49 / 184|193 / 367|
|扩至全部非空组|73|6|163 / 534|557 / 801|

- 默认高分辨率母稿可二次构图出专像，若透视或细节不够，五人各另备一幅胸像。Misasa 两版共享主体，印记独立。五人战斗另计 6 组部件联检，14 张保留优先。扩展可再看 4 条仅标准图、2 通用图、事件特写与具名战斗肖像，不把背景、独立武器和全敌人库列入必做。不给无依据的工时或点数。
- **Daryl → Alissa → Misasa → Selene → Elan**。首样身份链清楚，蓝发、神态、肩甲和腰侧手势可识别，2 槽 8 帧对首帧最大差约 0.46%。可先练跨构图和双容器核对。第二样最大差约 30.46%，抚胸、抱臂、侧脸哭泣分开，另有缺键与跨包副本风险。后续顺序分别检验印记状态、共享雀斑、同姿态多情绪。首两人各集中审一次，常规开闭口可连做，特殊状态和共享件另设审图点。
- 额外四组按场景记录引用 586、449、411、410 行和姿态差异优先，覆盖侍者、年长导师、宗教人物与强情绪。行数包含隐藏行，不能推算游玩频率。保留年龄阅历、面部特征、个性、情绪强度与标志服装道具。保持轻盈精致的幻想插画与原 Q 版，检查颅形透视、发流重力、接合、负空间、轮廓层级和职业位阶。未强求转职逐套专像。

## D　审阅、验证与续查

图录 `__WORK_VOLUME__\OAG-Workspace\artifacts\task078\review\index.html`。证据入口 `__WORK_VOLUME__\OAG-Workspace\reports\task078\resume.json`，检查结果 [validation.json](../reports/task078/validation.json)。脚本在 `__WORK_VOLUME__\OAG-Workspace\scripts\task078_*.py`。项目根目录执行 `.\.venv\Scripts\python.exe -B -X utf8 scripts\task078_validate.py check` 可只读重验。限定本地结构、缩图和代表性装配，未做浏览器实机截图或游戏验证。未访问存档，未写安装、旧报告、父包、恢复源、维护材料、检查点或 Git，未开始 Task079。
