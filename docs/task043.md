# Task043 ｜ 男性 Archer 职业装备试生产

M3 进行中。基线 CP013 `3abb11f`。唯一推荐候选为 [r1/v2 五文件包](../artifacts/task043/r1/v2/package/)。离线工程检查通过，未部署、未运行游戏，美术待 Human 与 Mira 审阅。图片、原生对象和存档衍生记录仅保存在本地。

## 审阅入口

![原版、CP013、Task043 弓箭手](../artifacts/task043/r1/v2/plates/01-overview.png)

先比较中栏与右栏，判断本轮装备对完整角色的贡献。左栏另含通用组件差异。主样为存档男性 H29 / F02 / B09，灰发、红眼、木弓。编号为资源编号，未换算 UI 序号。

| 图 | 建议关注 |
|---|---|
| [01 完整形象](../artifacts/task043/r1/v2/plates/01-overview.png) | 职业辨识度，动静态配色，头部与新装备的精细度是否协调 |
| [02 原始立绘画布](../artifacts/task043/r1/v2/plates/02-portrait.png) | 每栏 1300 × 1300，按 100% 查看箭羽、肩袖、金属和弓身 |
| [03 局部放大](../artifacts/task043/r1/v2/plates/03-detail.png) | 箭袋口、背带连接、近肩、胸甲高光及护腕 |
| [04 战斗六姿态](../artifacts/task043/r1/v2/plates/04-poses.png) | 特别检查攻击时手与弓的接触、受击下摆、施法时胸带方向 |
| [05 战斗尺度](../artifacts/task043/r1/v2/plates/05-scale.png) | 待机、攻击和受击，100 与 50 像素每世界单位 |
| [06 四组兼容性](../artifacts/task043/r1/v2/plates/06-fit.png) | H29/F02/B09、H01/F03/无须、H12/F05/B04、H24/F06/B02，后三组有离线换色 |
| [07 立绘 UI 近似](../artifacts/task043/r1/v2/review/07-ui.png) | 沿用 Task040 裁框，337 × 491。有须和无须各一组 |

离线观察中，B09 覆盖领巾上缘，箭羽仍从后发旁露出。无须组合显出明显深色颈下阴影，CP013 已有该形状。H01 仍遮挡部分眼睛。新袖章与胸扣重复使用箭羽图案，胸甲反光较强，请重点判断是否过于抢眼。半尺度下徽记细线已难辨，主要靠红衣、银甲、弓和箭袋识别。近似尺寸不代表实际相机、UI 缩放或远距 mip 效果。

## 调查证据与边界

以 [Task023 清单](../reports/task023/inventory.json)、当前安装序列化资源、[CP013 核验](../reports/checkpoint013/evidence.json) 和两个存档的只读解析为依据。[全职业轻量表](../reports/task043/coverage.json)列出每个职业的性别、槽号、动作分组、蒙皮数量、训练师和条件。[本地对象索引](../artifacts/task043/r1/inventory.json)保留文件前缀与 PathID。R、S1、S2 对应 resources、sharedassets1、sharedassets2。

- **资源组织**。27 个 CharacterClass 各有两个独立战斗根，静态每性别四槽，男性 63、女性 71 个非空引用，合计 134 个不同 Sprite。54 个根合计 2,283 个身体 Sprite，男女平均每套约 42.3 个。武器与头部另计。Ninja、DragonKnight、TowerKnight、Witch 另有头部附件引用，本次未推演其遮发规则。
- **图像复用**。[原版像素索引](../artifacts/task043/r1/reuse.json)覆盖 2,417 项，读取失败 0，空图 2。按蒙皮前网格遮罩、透明边裁切、预乘 RGBA 和尺寸比较，找到 16 对完全相同图像。其中 6 对跨性别，涉及 Saint、Beastmaster 两对、Mage、Knight、Impaler，其余 10 对为同性别同职业。没有跨职业精确命中。相同内容仍需保留各自坐标与引用，未做旋转、镜像或任意缩放搜索。
- **共享边界**。当前职业身体清单未发现跨根共用身体 Sprite。共用图集、公共头部、Hair / Face 挂点及可替换武器仍构成共享依赖。静态男女装备槽从一到四个非空项，数量相同也不能视为相同图像。男、女 Archer 的身体数为 42 和 76，Ranger 为 63 和 72，Beastmaster 为 56 和 54。不能按男性首件直接估算另一性别。
- **职业关联**。[直接引用](../artifacts/task043/r1/routes.json)显示 18 个训练师引用，TrainerArcher 同列 Archer 和 Ranger，TrainerMage 同列 Mage 和 HighMage，TrainerWarrior 同列 Claymore、ShieldBearer、Knight、Guardian。[技能条件](../artifacts/task043/r1/links.json)显示 RangerSkillTree 同列 Ranger 与 Beastmaster，HighMageSkillTree 同列 HighMage 与 Witch。[职业条件](../artifacts/task043/r1/requirements.json)在 20 个职业上找到 ObjectRequirements，Ranger 挂两个 AttributeRequirement，Beastmaster 通过 TraitRequirement 指向 AnimalSpeaker。未找到能证明上述职业存在强制先后顺序的直接职业引用。训练师和技能条件可用于选取对照组，不能认定为完整转职树。未读游戏程序集或推定具体解锁等级。
- **现有存档**。111 与 autosave 的已招募职业统计相同，8 人中男性 ShieldBearer、Claymore、Archer 各一名，女性 Rogue 一名、Mage 两名、HighMage 和 Priest 各一名。后两者带自定义立绘标记，原生静态验证受限。未核实可出战、技能解锁、其他槽或实际转职。现场以当前队伍为准。

### 为什么选 Archer

CP011 男盾卫和 CP012 女 Rogue 已有首件。Archer 能同时观察既有 H29、B09 与未列入 CP013 男性五官批次的 F02、肩后箭袋、弓弦和独立动作。女性 Mage 有两名角色、66 个身体对象，是后续长发与施法验证的优先选择。Claymore 男性仅一个静态槽和 23 个身体对象，适合验证简单结构。

### 首件装配和动作复用

静态职业 S1:44426，男槽依次为 R:3120、空、R:3322、R:3146。后两项按既有工艺作为肤色底与阴影，仅重绘 R:3120。离线从后发、身体染色层、装备主图叠到头部、发影、面线、五官、胡须和前发。静态弓属于主图。战斗根 S1:15733，按排序、Transform 和 SpriteSkin 权重装配。Bow_01 的 S2:1609 和 S2:1542 替代默认两段弓。AttackAlt 两个默认弓 Renderer 未列在已解析的武器列表中，其木弓替换按同名槽推定。姿态、表情映射、武器可见性及颜色仍需实机复验。

| 离线组 | 身体引用 | 生产处理 |
|---|---:|---|
| 基础、Casting1 | 18 + 18 | 各一空图。按排序配对后 14 对非空同尺寸，手、护臂及持箭部件另三对尺寸不同 |
| Attack | 3 | 一张主要身体加手臂及手部，弓另装 |
| Hit、Hostile_Casting、AttackAlt | 各 1 | 各自近整身图，逐一定位胸带与衣摆 |

[分层图](../artifacts/task043/r1/map.png)与[配对测量](../artifacts/task043/r1/v2/sample.json)表明，14 对相同尺寸图层的加权透明度交并比为 0.9666–0.9986，预乘四通道平均绝对差为 0.172–1.574（0–255）。适合共用调色和细节坐标，仍需逐件抽查。没有把 42 个对象当成 42 次独立设计，也没有将一张待机图强行套到所有动作。

## 生产和验证

采用本地矢量路径绘制及分材质映射。保留原红衣、银胸甲、暖色领巾、箭袋和皮具，加入箭羽徽记、斜背带、护腕分片和边缘高光，战斗版简化纹样。v1 审阅发现受击金边落至裤腿，v2 独立修正下摆、调整红色判定并减弱边缘高光。未改性别、转职、头部、武器独立资源、网格、骨架或序列化文件。

[工程摘要与零调用台账](../reports/task043/summary.json) · [构建](../artifacts/task043/r1/v2/build.json) · [审计](../artifacts/task043/r1/v2/audit.json) · [姿态与审阅绑定](../artifacts/task043/r1/v2/plates.json)

- 以 Task040/package 为只读父包。仅 resources.assets.resS 发生变化，12 张纹理、58,899 个 BC3 颜色块，最多处理前五级 mip，保留透明块并避开相邻网格保护区。更远 mip 仍可能回到原版细节。
- 独立进程重载比较 1,963 个 Sprite，实际变化正好为 1 个静态和 40 个战斗目标，全部透明通道一致。CP013 的 120 项保护指纹全部匹配，回归范围含男女盾卫、Rogue 及 Archer 身体和静态槽、木弓两段。未复跑完整历史动画套件。
- 逆差分逐项约束到目标纹理的颜色半块，在内存副本还原，五文件 SHA-256 全部匹配 CP013。安装与 Task029 备份匹配原版，Task040 匹配 CP013，111 和 autosave 前后摘要一致。无部署、存档写入、Git 提交或推送。
- Gemini 0 次，USD 0.00 / 1.00。无外发、无重试。未下载工具或安装依赖。该数字不衡量本地绘制和人工审阅成本。

## 后续建议与复核

优先试女性 Mage，两套存档组合验证长发与施法。随后以 Ranger 对照 Archer，测量同尺寸蒙皮部件、相似轮廓及武器挂点，再决定是否推广。按分件式、整身替换式和混合式分组估工。可先自动化分件配对、染色层保护和审阅图生成。背带方向、折叠衣摆、武器握持和材质反光仍需逐姿态人工判断。单件结果不能支持全量放行。

获得后续现场授权并另行准备部署与恢复清单后，建议用原生 Archer 检查角色详情、队伍缩略图、换装与实际木弓。先核对 H29/F02/B09 的胡须与领口，再看待机、射击拉弦、受击、可用施法及替代攻击的切换、弓弦遮挡和远距闪烁。不可触发的姿态保留未验。最后抽查原盾卫及 Rogue。不要把本包直接用于历史 Task041 部署入口。

复核从仓库根目录使用项目 .venv 的 Python 加 -B。现有审阅以 summary.json 中的七张图和 v2 哈希为准。仅在获准的独立工作副本、保留历史依赖且没有同名 Task043 输出时复建。脚本前缀为 scripts/task043_，依次运行 base.py r1、links.py、routes.py、requirements.py、reuse.py、render.py、build.py study、build.py build v2、audit.py v2、review.py v2、sample.py、summary.py。依赖相同存档配置与原版安装。v1 和早期 review 试排留档，最终 01–06 使用 plates 目录，07 使用 review 目录。
