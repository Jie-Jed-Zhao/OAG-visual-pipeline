# Task013 — 原生外观系统调查

调查日期：2026-12-08。**下一步建议：以 Beard01 为样本，开展工作区内的静态／战斗双组件离线美化实验。** 已找到明确的参数入口、双资源映射和图集定位；本轮不再扩展全系统调查。

## 已确认的机制

以下是本地程序集静态分析与序列化资源证据，不是游戏运行验证。R = `resources.assets`，S2 = `sharedassets2.assets`，G = `globalgamemanagers.assets`；PathID 始终附所属文件。

### 静态立绘：UI Image 分层赋图与着色

`PortraitUI.setCharacter` 的原生分支依次执行：职业服饰 → 性别／备用头型 → 肤色 → 脸部、眼色和附加物 → 发型、发色及胡须，最后隐藏无 Sprite 的 Image。它使用 `UnityEngine.UI.Image.set_sprite` 和 `Graphic.set_color`，不是本次已定位路径中的“战斗模型截图”。尚不能据此排除其他界面存在缓存或另一路渲染。

证据：程序集字段与 IL（仅本地），`PortraitUI.setCharacter` IL 偏移 123–218、860；`changeArmor`、`changeGender`、`ChangeSkinColor`、`changeFace`、`changeHair`、`HideNullImages`。JSON 中 offset 为十进制字节偏移，方法保留 metadata token 与参数。

| 输入 | 静态消费方式 | 动态消费方式 |
| --- | --- | --- |
| `Character.Hair` / `HairColor` | `Hair` 的男女前／中／后层 Sprite；指定 Image 列表着色 | `Hair.HairPrefab` 实例化到 Hair 挂点；`HairMonoB` 的 Renderer 着色 |
| `Character.Beard` | `Beard.PortraitSprite` → `PortraitBeard`；加入发色 Image 列表 | `Beard.BattlePrefab` → Hair 挂点；`BeardMonoB.ChangeHairColor` |
| `Character.GetFace()` / `EyeColor` | 男女脸部 Sprite 列表 → 对应 Image；眼睛 Image 着色 | `Face.BattlePrefab` → Face 挂点；`FaceMonoB` 管理眼色和 Idle／Attack／Hit／Chanting 状态 |
| `Character.SkinColor` | `ColorBase` 给脸及服饰露肤底层；`ColorShade` 给脸、服饰和头发投影层 | `SkinColorBaseRenderers` / `SkinColorShadeRenderers` 及发型相关 Renderer |
| `Character.GetFaceExtras()` | `FrontOfFace`、`Helmet`、`FrontOfAll` 分派到不同槽；`HideHair` 控制遮发 | 按性别实例化 `FaceExtra.BattlePrefabMale/Female`；同样读取 `HideHair` |
| `Character.CharacterClass` / Gender | `CharacterClass` 男女服饰、前层、肤色底／阴影 Sprite | `CharacterClass.GetOutfit(Genders, Database)` 返回男女 Outfit GameObject；调用方完整装配链未追完 |
| `Character.EquippedWeapon` | 本次原生 `changeArmor` 读的是职业，不是 EquippedArmor；不能推定每件装备改变立绘 | `ChangeWeapon` 读取 `GetWeaponSprites` / `GetOffWeaponSprites`，交给主／副手 `WeaponAppaeranceUI.ChangeAppearance` |

`Character.GetFace` 可优先返回 `TempFace`，因此共享的是访问机制，不一定总是持久 Face 字段。上述静动态共享关系已有字段读取和方法调用证据，已超出 M0 的用户黑盒观察；但不代表两套画面总是同步更新，也不表示两套图像相同。

自定义立绘为另一分支：`setCharacter` 在 `GetCustomPortrat()` 或 `UserPortrait` 非空时走整图显示；`SpriteScriptableObject.GetSprite` 确实参与此路径。M0 中该类型的已知实例偏技能／效果，并不排除这个类型也服务肖像。自定义整图不经过上述原生脸／发／服饰合成分支；本轮没有验证导入行为或存档。Task007 的 PNG／人工验收证据保持原状。

### 已落实到资源的静态层结构

实例证据（仅本地） 中 S2:11439 `PortraitUI` 挂于 S2:3282。其前发 3 槽、后发 1 槽、五官 5 槽，FaceExtra 普通／前层各 10 槽。具体数量是这个实例的布局，不是全游戏通用规范。前发第一槽 S2:11676 同时被 `PortraitHairShadowSkinColorShade` 引用，不能把每一层都按发色重绘。

S2:7487 `Hair_01` 明确映射：

- 战斗 Prefab → S2:3559。
- 男性前发列表 → S2:2052 Shadow、1308 Base、1342 Glow；女性前发列表 → 1322 Shadow、1488 Base、1989 Glow。
- 中层空引用，后层空列表；不能把空值当作损坏。

[样本层级](sample.json) 保存 S2:3282 的 RectTransform 子树；顶层顺序为后发、服饰肤色底、服饰肤色阴影、服饰、脸、前发、Front、Helmet。最终遮挡仍受子层级、激活状态及材质影响，不能只按字段声明顺序重建。

这次在六个新增容器中找到并完整消费了 450 个选定类型对象：52 Hair、14 Beard、1 HairDatabase、383 PortraitUI。未找到 FaceDatabase；未做全游戏缺失判断。大量 PortraitUI 来自 level1/2/3 的场景实例，不等于不同立绘模板。扫描范围、文件哈希及空错误列表见 sources（仅本地）、errors（仅本地）。

### 动态装配：挂点、Prefab、Renderer 与原有骨骼结构

`AppearanceManager.initAppearance` 顺序为脸／附加物、眼色、脸状态、头发／胡须、发色、武器、肤色。`ChangeHair` 清理 Hair 挂点的现有子对象，再实例化 HairPrefab 和非空 Beard.BattlePrefab；`ChangeFace` 对 Face 挂点进行相应处理。`changeGender` 在本程序集里只有 `ret`，不能凭方法名把它当作性别装配实现。

R:22136 的完整字段（仅本地） 把 M0 层级证据推进到实际挂点：所属物体仍是 R:7527 `BardClass_Female`，Hair → R:7539，Face → R:7535，主手 WeaponAppaeranceUI 5 个、副手 0 个，肤色底／阴影 Renderer 各 10 个，Character 为待运行时绑定的空引用。完整消费 384/384 bytes。

M0 已确认的 Animator、SpriteRenderer、SpriteSkin 绑定继续成立；本轮没有解析 SpriteSkin 自定义骨骼字段，也没有证明所有发／脸组件都采用骨骼变形。Beard01 样本仅有 Transform、SpriteRenderer 与 BeardMonoB，没有发现该样本子树挂载 SpriteSkin。

## 最小样本：Beard01 的两条资源链

S2:7446 `Beard01`：ID `f1faec71-798f-41a8-b8bf-a91b197a84fc`，Weight 10，完整消费 108/108 bytes。

| 用途 | 已确认引用链 |
| --- | --- |
| 立绘 | S2:7446.PortraitSprite → S2:1422 `Beard01_Portrait` → SpriteAtlas S2:7012 `Beard_SpriteAtlas` → 按 RenderDataKey 匹配 → Texture2D S2:101 |
| 战斗 | S2:7446.BattlePrefab → S2:2769 `Beard_01` → 子物体 S2:2791 → SpriteRenderer S2:5851 → Sprite S2:1067；根挂 S2:11588 → G:2487 `BeardMonoB` |

证据：实例（仅本地）、Sprite 原始结构（仅本地）、[图集与层级](sample.json)。**静态 Sprite 1422 与战斗 Sprite 1067 不同**；不能仅因子物体名含 Portrait 就判断资源共享。共同选择项与颜色参数已确认；两张贴图是否重用像素尚未解码比较。

立绘 Sprite 的逻辑 rect 为 1024×1024，pivot (0.5, 0.5)，100 pixels/unit；图集实际区域约 (189.0761, 771.0762, 114.8876, 77.8972)，textureRectOffset 约 (437.0761, 481.0761)，包含 97 个顶点的网格。其直接 `m_RD.texture` 为空，实际纹理由 Atlas RenderDataMap 提供。S2:101 为 512×1024、11 mip；stream 指向 `sharedassets2.assets.resS` 的 offset 74995120、size 699088。本轮只记录这个定位，没有读取 resS 像素。

战斗 Renderer 的 sortingOrder 为 110；子 Transform 的 localPosition 约 (0.085, 0.785, 0)，scale (1,1,1)。这些数值是样本约束，不宜套用到其他胡须。

R:18776 `Beard00` 现已按 `BaseScriptableObject.ID + Weight + 两个 PPtr` 完整消费 108 bytes；两资源引用均为空，Weight 140。这解释了 Task005 基类解析仅读 40 bytes 的缺口；结构支持“无胡须”解释，但名称和空引用不构成运行验证。保留旧错误文件，不回写历史结论。

## 替换边界与推荐实验

**推荐下一任务只做工作区内的 Beard01 双组件离线对照，不直接改安装文件。** 理由是它只有一个立绘 Sprite 和一个简单战斗 Prefab，跨系统映射清楚，比三层发型、五官状态或蒙皮服饰更容易隔离变量。

具体实验：读取已定位的立绘纹理及战斗 Sprite 1067 的纹理链，各导出一个私用样本；按原逻辑画布还原基准，制作仅改变轮廓内部明暗／线条的版本，保持 alpha 轮廓及占用区域，输出基准／修改版的双组件并排对照。至少用两组相同发色分别预览两套组件，检查着色后是否仍协调。离线色乘只能作为近似预览，不能替代实际材质渲染。

保留约束：

- 保持 Beard ID、选择权重、两条引用及所有 FileID/PathID 归属；不把美术实验扩展成随机生成规则修改。
- 保持 Sprite 逻辑 rect、pivot、pixels/unit、alpha 定位、原网格可见区域；扩大轮廓可能超出现有网格，不能仅换像素。
- 若后续测试资产副本写回，必须同时保留 Atlas RenderDataKey、packing/UV/offset、纹理格式／mip／stream 定位及其他图集区域。第一次实验不做图集重新打包。
- 战斗侧保留 Transform、Renderer 排序／材质和 BeardMonoB 的着色绑定。服饰若另做实验，还须核对骨骼、bind poses、权重、SpriteSkin 与 Animator 路径。

成功条件是两个离线样本只在指定组件区域变化，alpha 与定位不变、共享发色下外观一致；所有输出可直接丢弃回退。这仅验证美术兼容性，不证明游戏加载替换成功。游戏接入方式尚无已验证可逆入口；安装目录写入、启动游戏测试或注入不在本任务授权内，接入前需单独确定具体授权。本轮不实施所推荐的下一任务。

## 技术缺口与可复核范围

- 已确认“参数／类型映射共享”，未确认整套外观更新事件、缓存、生命周期及所有调用方；职业 Outfit 的上游创建路径未追完。
- Face 和 FaceExtra 的字段／IL 已读，未完整解析具体 Face 数据实例；不据此宣称覆盖全部五官或装备系统。
- 原生素体包含性别头型 Sprite、职业露肤层、发型投影和战斗肤色 Renderer，不是本轮发现的单一“素体贴图”。具体身体蒙皮及全部服饰资源仍有缺口。
- 程序集读取使用现有 PowerShell 的 `System.Reflection.Metadata.PEReader`，只读元数据签名及 IL；未执行游戏程序集、未安装反编译器／新依赖、未生成还原 C#。IL 导出省略异常处理区域和部分非相关方法体，适用于这里的直接字段／调用证据，不能当作完整控制流分析器。
- 自定义资源解析只实现已核对字段的有限 schema，并要求完整字节消费、已知脚本引用和本地目标存在；这不等于通用 TypeTreeGenerator。资源解析使用已装 UnityPy 1.25.4，未运行旧测试入口或覆盖旧结果。

本地 HEAD 已核对为 `827aa64ec5669c222f9ba8be037a98033ec88cab`；R/G 当前 SHA-256 与 Task005/006 一致，跨文件历史映射可继续使用。`docs/current-state.md` 的 M1 待关闭文字滞后于用户本任务提供的正式关闭状态；本轮保留原文。程序集及新增资源哈希随各 sources 文件记录，无外部资料引用。未改游戏、存档、既有美化成果或治理／checkpoint，未 commit/push。

验证结果见 `validation.json`：452 个自定义对象全部完整消费；111 个已导出方法体的显式分支目标均落在指令边界；Python 脚本语法检查、报告 13 个本地链接检查通过。已跟踪文件差异和暂存区均为空。检查中一次报告读取因系统默认 GBK 编码失败，显式使用 UTF-8 后通过；不影响资源解析结果。

新增脚本：[元数据／IL](../../scripts/task013_metadata.ps1)、[R 样本字段](../../scripts/task013_resources.py)、[新增容器实例](../../scripts/task013_containers.py)、[Beard01 图集与层级](../../scripts/task013_sample.py)。输出全部位于本报告目录；没有新增图像 artifacts。`metadata/` 是初读结果，`metadata-expanded/` 补入基类、颜色和武器类型，报告以后者为准；两次均保留。脚本拒绝覆盖既有输出，重新运行应指定新的 metadata 输出目录，其他脚本需明确改用新的输出路径。
