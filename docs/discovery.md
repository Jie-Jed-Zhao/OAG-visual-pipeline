# Discovery 与项目初始化记录

记录日期：2026-12-02（Pacific/Auckland）。范围：Task 002 本地只读调查及 Task 003 最小项目初始化。本文未将候选工具建议描述为已执行或已验证的资源分析。

## 证据来源与方法

Task 002 使用 PowerShell 枚举文件、读取版本元数据和现有 JSON/XML/CSV；未启动游戏、加载游戏程序集执行、反编译或提取资源。Task 003 复查空工作区/Git，调查许可文件并建立项目环境。没有联网复核。

路径缩写：

- `GAME` = `__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild`
- `DATA` = `GAME\Our Adventuring Guild_Data`
- 工作区 = `__WORK_VOLUME__\OAG-Workspace`

注意安装文件夹名称为 Adventurer，EXE/Data 名称为 Adventuring。以下 `Assets/...` 是 catalog 内部标识，不是磁盘上的散装文件路径。

## Confirmed Findings：本地已确认

| 发现 | 证据 |
| --- | --- |
| 游戏与工作区路径存在 | `Get-Item` / `Get-Location` 返回上述路径 |
| Unity 2021.3.16f1 | `GAME\UnityPlayer.dll`、`GAME\Our Adventuring Guild.exe` 的 ProductVersion 为 `2021.3.16f1 (4016570cf34f)`；FileVersion 为 `2021.3.16.4200023` |
| Windows 64 位目标，附带 Mono 运行时和托管程序集 | `DATA\StreamingAssets\aa\settings.json`：`m_buildTarget=StandaloneWindows64`；存在 `MonoBleedingEdge` 下的 `mono-2.0-bdwgc.dll` 和 `DATA\Managed\Assembly-CSharp.dll`（2,499,072 字节） |
| 包含 2D Animation、IK、URP、Timeline 等程序集 | `DATA\Managed` 及 `ScriptingAssemblies.json`；程序集存在不证明目标角色使用它们 |
| 应用标识 | `DATA\app.info`：`TheGreenGuy` / `Our Adventuring Guild` |
| Addressables 版本配置为 1.21.8 | `DATA\StreamingAssets\aa\settings.json` 的 `m_AddressablesVersion` |
| 自定义肖像目录分男女，均为空 | `Get-ChildItem -Force -Recurse`：`DATA\CustomPortraits\Male`、`Female` 各 0 项 |

### 资源组织

根目录有游戏 EXE、UnityPlayer.dll、UnityCrashHandler64.exe、MonoBleedingEdge、Data 目录，以及 `Our Adventuring Guild_BurstDebugInformation_DoNotShip`。未分析该调试信息目录内的符号内容。

Data 包含 `Managed`、`Plugins`、`Resources`、`StreamingAssets`、`CustomPortraits`、`CustomPartyBackgrounds`、`CustomPartyEmblems`、`CustomTranslation`、`CustomTranslationTemplate`。

- 常规 Unity 数据：`globalgamemanagers`、`level0–4`、`resources.assets`、`sharedassets0–4.assets` 与相应 `.resS/.resource`。本轮匹配到的 23 个顶层资源/场景文件合计 2,762,466,313 字节。
- Addressables：`StreamingAssets\aa\catalog.json`、`settings.json`、`AddressablesLink\link.xml`；`StandaloneWindows64` 下有 12 个 bundle。
- `defaultlocalgroup_assets_all_6f0febe18f12f003f31c475d8d33d372.bundle`：696,559,134 字节。
- `dlc_package_assets_all_33a5642fad1a8da55b8698073f33f0f9.bundle`：249,465,964 字节。文件存在不说明 DLC 使用许可状态。
- 其他 bundle 名称包括 fonts、localization、builtin shaders；名称仅是定位线索。
- Data 中未找到检查范围内的散装 PNG/JPG/JPEG/PSD/anim/controller/prefab/FBX/spine/atlas 文件；不能据此断言所有可视资源格式已被穷尽。

### 角色与动画线索

`DATA\StreamingAssets\aa\AddressablesLink\link.xml` 是已有的类型保留清单，不是反编译结果：

| 行号 | 类型名称 |
| --- | --- |
| 10 | `AppearanceManager` |
| 22 | `BattleCharacter` |
| 80–82 | `Face`、`FaceExtra`、`FaceMonoB` |
| 86–87 | `Hair`、`HairMonoB` |
| 122 | `RandomAdventurerBattleCharacter` |
| 138、150 | `SimpleSpriteRendererSwapper`、`SpriteScriptableObject` |
| 190 | `Character/SkinColorStruct` |
| 228 | `UnityEngine.U2D.Animation.SpriteSkin` |
| 280–282 | `AnimationClip`、`Animator`、`RuntimeAnimatorController` |
| 296–300 | `Sprite`、`SpriteRenderer`、`SpriteAtlas` |

这些名称不能证明组件之间的引用关系、具体方法行为或玩家角色的实现。

`catalog.json` 的 `m_InternalIds` 共 1,219 项，其中可见：

```text
Assets/ScribtableObjects/NPCs/GenericAdventurerMale/AdventurerMale_NPCDialogueEmotions.asset
Assets/ScribtableObjects/NPCs/GenericAdventurerFemale/GenericAdventurerFemale_NPCDialogueEmotions.asset
Assets/ScribtableObjects/Prefabs/NPCs/Other/Bodyguard.prefab
Assets/Sprites/UI/NPCBattlePortrait/Others/Bodyguard_BattlePortrait.png
```

`ScribtableObjects` 保留原始拼写。NPCBattlePortrait 是命名线索，不能等同于战斗动态角色资源；同名 prefab 与肖像也不证明运行时关联。尚未把这些标识映射到具体 bundle 或对象。

`DATA\CustomTranslationTemplate\UITexts.csv` 的文本证据：

- 第 150–152 行：`HAIR_INDEX`、`FACE_INDEX`、`FACIAL_HAIR_INDEX`。
- 第 866 行：`SKINCOLOR_LABEL`。
- 第 437、656 行：自定义肖像自动缩放、定位、居中说明。
- 第 870–873 行：打开自定义肖像文件夹、PNG 格式建议、选择肖像等标签；大小为 `{SIZE}` 占位符，未从本地文本独立确认 1024×1024。

读取翻译 CSV 应明确使用 UTF-8；Task 002 最后一次使用默认编码的行上下文读取出现乱码/行偏移，该输出不作为证据，以上行号来自正确显示中文的 Select-String 输出。

## 用户提供的黑盒观察（本轮未复测）

游戏支持导入自定义肖像，建议 1024×1024 PNG。改变发型、胡须、发色、肤色、五官会同时影响原版静态立绘和战斗形象。此观察与本地类型名称相互支持，但不构成实现机制的确认。

## Hypotheses

1. 共享外观参数、分别生成两套表现：黑盒观察与 AppearanceManager/Hair/Face/SkinColorStruct 提供支持，尚不清楚共享数据、索引还是渲染组件。
2. 分部件 Sprite 与骨骼动画：SpriteSkin、Animator 及头发/脸部类型提供线索，可能只用于部分对象。
3. 原版立绘可能来自部件组合或另行渲染，尚不能排除独立图片/部件映射。
4. 自定义肖像可能是独立 UI 入口，不能推断其替换会改变动态战斗形象。

## Unknowns

- 外观字段、索引范围、颜色表示及两套表现的映射。
- 玩家 prefab、纹理、图集、材质及动画的具体位置与引用。
- 肤色/发色通过材质染色、纹理切换或其他机制实现。
- 动画是骨骼、逐帧还是混合；立绘如何生成。
- 肖像的透明度、裁切、命名、刷新时机及实际尺寸限制。
- 装备、头盔、表情与替换资源的耦合关系。

## 许可与知识产权边界

项目仅用于个人学习及私人、非商业美化，不以公开发布或商业化为目标。以下为用户已完成的外部调查摘要；本轮未访问链接、核对原文、时效或个案适用条件，也不作合法性结论：

1. [Steam Subscriber Agreement Section 2.G](https://store.steampowered.com/agreement/?l=english)：据用户调查，对逆向工程、反编译、修改存在一般限制，并保留适用法律或其他许可允许的例外。
2. [New Zealand Copyright Act 1994 Sections 43、80、80A–80D](https://www.legislation.govt.nz/act/public/1994/143/en/latest/)：据用户调查，存在有条件的研究、软件观察、备份和互操作例外；不能仅凭个人/非商业目的认定条件均已满足。
3. [开发者 Steam 社区表态](https://steamcommunity.com/app/2026000/discussions/0/663845090710631856/)：据用户调查，开发者于 2025-11-10 表示不反对合法的非官方 Mod 开发；不能扩展为对任意反编译、资产分发或第三方内容的全面许可。

这些背景不解除当前操作限制。未经明确授权，不反编译、不提取原始资源、不修改游戏、不注入；不向外部服务上传原始资产或程序集，不绕过 DRM、DLC 或其他授权机制。

### 本地许可文件调查（Task 003）

对 GAME 递归、包含隐藏项的文件名搜索，模式为 `eula|licen[sc]e|terms|copyright|copying|notice|legal|readme`，未命中。

对 txt/md/html/htm/json/xml/csv/info/config 文本执行许可协议关键词搜索（排除 Burst 调试信息目录），包括 end-user license、terms of use/service、license/licence agreement、最终用户许可、使用条款、许可协议，未命中。

额外枚举 txt/md/html/htm/pdf/rtf：仅发现 Burst 的 `lib_burst_generated.txt` 和 `DATA\Plugins\Steamworks.NET.txt`。后者内容为作者、网址、Steamworks.NET 20.2.0、SDK 1.57 及 DLL 版本/大小信息，不是游戏使用许可正文。前者未读取内容。

范围限制：未搜索游戏目录外的 Steam 协议、在线条款、安装器、二进制内嵌文本或完整法律措辞。结论仅为“在上述查找范围内未发现独立许可文件或协议文本线索”，不代表不存在版权或许可限制。

## Candidate Approaches：美术替换路径

| 路径 | 当前判断与前置条件 |
| --- | --- |
| 原生自定义肖像 | 最明确的静态入口；不能保证动态形象同步改变；导入与游戏验证需另行授权 |
| 替换原有发型/脸部/身体组件 | 或可沿用参数系统；先确认图集、锚点、网格、骨骼及引用约束 |
| 两套表现制作成对资源 | 若确认资源独立，保留原有索引映射可能有利于一致性；目前没有映射证据 |
| 修改生成/加载逻辑 | 仅在资源层不足时评估；需要代码调查及开发授权 |

## 工具选型（暂定，未查询官方文档或试运行）

以下基于工具的一般用途提出候选，不声称已验证当前版本、Python 3.12 或本游戏兼容性。联网查询须先授权。

| 工具 | 适用目的与推荐顺序 | 技术限制 | 所需授权 |
| --- | --- | --- | --- |
| UnityPy | 首选候选：脚本化枚举 Unity 对象类型、名称及引用，先输出文本统计 | Python 3.12/目标 Unity 格式兼容性待核对；MonoBehaviour 字段可能受 type tree 可用性影响；大型文件内存开销及跨文件引用需评估；不直接证明运行时调用逻辑 | 查询官方文档；在 `.venv` 安装经核实版本和依赖；执行只读解析脚本；明确允许内存解包但禁止原始资源落盘导出 |
| AssetRipper | 第二候选：必要时借助对象/依赖浏览能力理解复杂资源 | 工作流可能倾向于恢复或导出工程；是否能严格满足不导出模式需先核实；重建工程不等于原项目，不能直接保证可回装 | 查询官方文档、下载及执行工具；任何工程恢复/导出必须单独授权，不属于最小方案 |
| ILSpy | 备选后续阶段：定向调查 AppearanceManager 等类型的参数流 | 反编译结果并非原始源码；不能单凭代码确认实际实例和资源绑定 | 查询官方文档、下载/执行，以及明确的定向反编译授权；当前禁止 |

本轮不采用这些工具，也不安装它们。优先验证 UnityPy 是否支持“仅对象元数据/引用”的最小任务；若它无法满足边界，停止并报告，不能自动切换为导出或反编译。

## Recommended Next Step：最小调查方案与授权分层

1. 先请求仅联网访问工具官方文档/官方仓库的权限，核对 Python 3.12、Unity 2021.3.16f1、只读解析模式、依赖和输出行为；不上传游戏文件、不下载安装。
2. 经审核后，再申请在 `.venv` 安装选定版本 UnityPy 及必要依赖，并允许在项目内创建一个范围明确的调查脚本及文本报告。核实可行后才实施，不预建额外目录或脚本。
3. 单独明确授权读取指定 Unity 容器、在内存解析/解压对象，仅记录对象类型、名称、ID、字段及引用关系。不得落盘导出纹理、Sprite、音频、程序集或 Unity 工程；若“内存解包”仍被视为禁止的资源提取，则本步骤保持暂停。
4. 从 `AppearanceManager`、Hair/Face、BattleCharacter 及肖像对象寻找一条最小引用链；先选一个基础资源容器试查，找不到再报告并申请扩大范围。默认不处理 DLC 包。
5. 输出“外观参数 → 立绘对象 / 战斗对象 → 资源引用”的证据表；字段缺失或关系不明即保留未知，不推定共同渲染路径。
6. 如必须查代码行为，另行申请仅针对相关类型的反编译授权；如需验证表现，另行申请游戏启动与黑盒测试。当前不请求修改、注入、导出或发布权限。

## Task 003 初始化基线

初始化前工作区为空，`git status` 和 `git rev-parse --show-toplevel` 均报告不是 Git 仓库。PATH 中没有 python/py 命令；注册表记录已有 Microsoft Store Python 3.12，获准在沙箱外验证为 Python 3.12.10，标准库 venv 可用，内置 ensurepip 提供 pip 25.0.1。不因此修改 PATH、全局包或执行策略。

项目仅创建 README、AGENTS、本记录、.gitignore、本地 Git 和 .venv；不提交 commit、不设置远程仓库。本轮实际环境验证结果以完成汇报为准。

## Task 004：官方工具调查与后续方案

调查日期：2026-12-02（Pacific/Auckland）。本节追加到历史记录之后；上文“未联网”“等待文档查询授权”“不提交 commit”等描述属于 Task 003 当时的状态。本轮已授权官方资料查询与初始本地提交，未授权安装、游戏二进制解析、反编译或资产导出。原有证据、假说及未知事项保留。

### 官方文档及源码确认的能力

| 工具 | 兼容性证据 | 对象/字段/引用能力与依赖 |
| --- | --- | --- |
| UnityPy（首选） | 官方组织声明支持 Unity 3.0 起的版本，覆盖 2021.3 系列；PyPI 的 1.25.4 文件列表提供 `cp312-cp312-win_amd64` wheel，适合本项目 Python 3.12 x64。范围声明不等于本游戏 2021.3.16f1 已实测。[U1][U2] | README 提供 `env.objects`、类型筛选、`peek_name()`、`parse_as_dict()`；自定义 MonoBehaviour 需可用 type tree。PPtr 源码使用 FileID、PathID 和 externals 查找跨文件对象，依赖文件缺失时可能失败。[U3][U4] |
| AssetRipper（备选） | 官方仓库声明 Unity 3.5.0–6000.4.X，且版本支持质量可能不同，包含 2021.3.16f1；不依赖 Python。[A1] | 官方界面文本有已加载文件、Information、Dependencies、Json/Yaml 等入口；这是界面能力线索，不是对本游戏字段完整性的验证。[A2] 配置支持 Level0 不加载脚本；默认 Level2 对 Mono 保留完整方法，不能把默认加载流程当作已核实的无代码分析流程。[A3][A4] |
| ILSpy（仅后续代码调查备选） | 官方定位是 .NET 程序集浏览器/反编译器，支持 Windows；Python 版本不适用。所查发布页的 11.2 要求 .NET 10；本机是否具备该运行时未检查。[I1][I2] | 可查看程序集类型、字段和代码关系；不是 Unity 序列化对象/场景引用枚举器。需要目标程序集及解析引用所需的依赖程序集；不使用 Unity type tree。[I1][I3] |

AssetRipper 的官方 Requirements 页面把 Unity Editor 列为使用条件，并区分源码构建所需的 .NET SDK；不能把构建 SDK 版本直接当成预编译包运行时要求。当前未锁定其 Windows 发布包，也未核实仅浏览是否仍需要 Editor；因此不承诺它在本机开箱可用，不建议为本轮目标安装 Editor。[A5]

UnityPy 的基本枚举/已有 type tree 解析不必先提供游戏 DLL。官方说明缺少 MonoBehaviour type tree 时，可选 TypeTreeGeneratorAPI 能从游戏程序集生成结构；需要额外安装并读取程序集，不包含在下一轮基础方案中。[U3] 项目依赖列表包含 lz4、brotli、Pillow、纹理解码相关包、fsspec、attrs、tpk_ar 等；基础安装即可能带来图像处理依赖，不能因为只做元数据调查便假定只安装一个纯 Python 包。`ttgen` 是可选依赖。此列表来自 master，实际固定发布版本的依赖须安装前重新核对。[U5]

Windows 文档提示 brotli 需要 Visual C++ Redistributable；本机是否满足仍待验证。若缺少运行库或无匹配 wheel，应停止并报告，不自动编译、降低 Python 版本或安装全局运行库。[U3]

### 内存读取、解包与输出边界

- **官方确认：** UnityPy 的加载/解析与显式保存是分开的 API；文档中的图片、JSON、资源文件导出示例另行调用保存或文件写入。[U3] 不应直接运行提取器 CLI 或照抄完整导出示例。
- **官方源码确认：** BundleFile 的 UnityFS 读取路径会解压数据块，并通过 `b"".join(...)` 合并为内存缓冲区。[U6] “只输出名称”不等于“只读取头部”或“只解压该对象”。
- **工程推断：** 压缩输入、解压缓冲区、解析后的对象和临时副本可能同时占内存；696 MB 的本地 bundle 不能当作 696 MB 的内存上限。尚无本游戏峰值或可靠固定倍数。先单文件、单进程，记录峰值，不能一次加载整个安装目录。
- **官方线索：** AssetRipper 区分 Load/View 与 Export；源码默认 StreamingAssetsMode 为 Extract，发布记录包含内存优化。[A2][A4][A6] 这不证明“打开即导出”，也不证明“加载绝无临时写入或脚本处理”。预览转换、缓存及代码处理行为须在选定版本另行核实。没有查得适用于本游戏的确定 RAM 下限。
- **工程判断：** ILSpy 的元数据浏览/反编译与项目导出也不是同一行为；即使不保存源代码，反编译仍受项目授权限制。它的内存开销受程序集、依赖及分析范围影响，本轮无量化测试。

### 推荐与必须实测的事项

推荐 UnityPy 作为第一阶段工具：可限制输入文件、逐项记录对象 ID、字段与引用，适合形成可复核的证据表。先查序列化关系，再考虑代码调用关系。AssetRipper 用于后续确需人工浏览时的备选；ILSpy 仅在资源证据无法回答逻辑问题且另获授权后使用。

以下均为待验证：UnityPy 1.25.4 在现有 Store Python 虚拟环境的导入与原生依赖兼容性；本游戏是否保留 type tree；目标对象所在文件；外部引用解析成功率；加载过程中读取范围与峰值内存。官方 master 源码会变化，本文源码观察不应被视为对 1.25.4 所有实现细节的固定保证。

**工程推断：** `AppearanceManager` 等可能以 MonoBehaviour 出现，而非直接成为 Unity 内建对象类型。应从 MonoBehaviour 的 `m_Script` 指向 MonoScript 的类名、命名空间、程序集名定位，不能只搜索对象 `m_Name`；`Hair`/`Face` 也可能是嵌套序列化数据而非独立对象。只有找到相应字段/引用后才确认其角色。

### 下一轮最小可行方案（尚未执行）

1. 授权后仅在 `.venv` 安装固定版本 UnityPy（候选 1.25.4）及经核对的必要依赖，优先 wheel；不安装 `ttgen/full`、AssetRipper、ILSpy 或全局运行库。记录实际依赖版本，先运行导入验证。
2. 仅新增一个调查脚本及一份文本报告，不引入框架。先以 `DATA\resources.assets`（69,545,712 字节）为试查输入；这是范围有限的候选，不声称其中必有目标。使用文件白名单，阻止自动扩大扫描或依赖加载范围。
3. 枚举 ID、类型、名称、外部文件声明和 type tree 可用性；对相关 MonoScript/MonoBehaviour 仅读取识别字段。禁止 `.image`、音频解码、save/patch/export、完整对象 JSON dump。输出允许字段的摘要，不输出二进制、完整字符串内容或原始数据数组。
4. 如果结构可读，追踪一组目标的序列化 PPtr：记录来源文件 + PathID、字段路径、目标 FileID/PathID、解析状态。先记录外部引用，遇到白名单外文件不自动读取；报告具体所需文件后再扩展。将未解析引用与空指针分开，不把共同引用误认为共享运行逻辑。
5. 用独立进程运行，设置时间/内存停止条件（建议 120 秒、进程内存达到 2 GiB 或可用内存不足 2 GiB 时停止；属工程保护阈值而非工具最低要求，启动前按本机可用内存复核）。记录耗时、峰值与失败原因；不加载 DLC 包。
6. 缺少 type tree 时停在结构不可读结论，不自动装生成器或读取游戏 DLL。目标未出现时报告未命中；需要场景/sharedassets/bundle 时先给出下一份具体文件及理由。调查成功标准为获得一条可复核引用链，或明确定位下一项证据缺口，不要求强行证明共享系统。

### 所需新增授权与问题

- **安装权限：** 允许下载并仅安装 UnityPy 固定版本及其审核后的依赖到 `.venv`，不更改全局环境。
- **执行及输入权限：** 允许执行上述本地脚本，只读解析白名单 Unity 二进制；如以后扩展到 bundle，需要明确允许内存解压，但不导出原始资源。读取不等于自动获得 DLL 分析权限。
- **输出权限：** 允许在项目内创建脚本、依赖版本记录和一份白名单元数据报告；不输出资产内容或程序集。
- **仍需单独授权：** 游戏程序集结构读取/type tree 生成、任何反编译、额外工具、原始资源导出、游戏/存档修改、全局环境修改、注入或上传。
- **调查限制：** 部分 AssetRipper 页面/源码猜测路径返回不可访问或 404，未据其推断功能；运行包依赖和无脚本浏览配置未完全确认。实际工具兼容性、RAM 开销、字段和引用均尚未运行验证。

### 官方来源（本轮访问，未下载软件包）

- [U1：UnityPy 官方组织支持范围](https://github.com/UnityPy-Org)
- [U2：UnityPy PyPI 发布及 wheel 列表](https://pypi.org/project/UnityPy/1.25.4/)
- [U3：UnityPy README：对象 API、type tree、Windows 注意事项](https://github.com/K0lb3/UnityPy/blob/master/README.md)
- [U4：UnityPy PPtr 跨文件解析源码](https://github.com/K0lb3/UnityPy/blob/master/UnityPy/classes/PPtr.py)
- [U5：UnityPy 依赖及 Python 版本元数据](https://github.com/K0lb3/UnityPy/blob/master/pyproject.toml)
- [U6：UnityPy BundleFile 解压实现](https://github.com/K0lb3/UnityPy/blob/master/UnityPy/files/BundleFile.py)
- [A1：AssetRipper 官方仓库及 Unity 支持范围](https://github.com/AssetRipper/AssetRipper)
- [A2：AssetRipper 官方界面文本](https://github.com/AssetRipper/AssetRipper/blob/master/Localizations/en_US.json)
- [A3：AssetRipper ScriptContentLevel](https://github.com/AssetRipper/AssetRipper/blob/master/Source/AssetRipper.Import/Configuration/ScriptContentLevel.cs)
- [A4：AssetRipper ImportSettings](https://github.com/AssetRipper/AssetRipper/blob/master/Source/AssetRipper.Import/Configuration/ImportSettings.cs)
- [A5：AssetRipper Requirements](https://assetripper.github.io/AssetRipper/articles/Requirements.html)
- [A6：AssetRipper 官方发布记录](https://github.com/AssetRipper/AssetRipper/releases)
- [I1：ILSpy 官方 README](https://github.com/icsharpcode/ILSpy/blob/master/README.md)
- [I2：ILSpy 官方发布及运行时要求](https://github.com/icsharpcode/ILSpy/releases)
- [I3：ILSpy 程序集解析器](https://github.com/icsharpcode/ILSpy/blob/master/ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs)
