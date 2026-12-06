# Discovery 与项目初始化记录

> 历史记录：各节保留当时的观察、未知事项与临时授权，不代表当前状态或新的执行许可。当前交接入口为 [current-state.md](current-state.md)。早期工具未验证、类名未知等结论已由后续 Task 005/006 推进；Task 005 旧覆盖输出描述已被 Harness 的独立运行目录机制取代。Task 007 原始交付报告中的“待人工验证”描述交付时点。Human 和 Supervisor 已确认该 PoC 通过游戏内人工验收，观察结果见当前交接入口。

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

## Task 005：首次对象级调查（2026-12-02）

### 执行范围与可复现环境

已在现有 `.venv`（Python 3.12.10、Windows x64）安装并实际运行 UnityPy 1.25.4，`pip check` 通过。未安装 TypeTreeGenerator、AssetRipper、ILSpy 或全局运行库。仅解析 `DATA\resources.assets`，未加载 DLL、DLC、其他资源容器或伴随 `.resS` 文件。无资源导出、游戏修改、注入或上传；AGENTS.md 保持不变，未创建 commit，基线仍为 `8604e6f`。

安装最初强制全部 wheel，因 `tpk_ar` 无匹配 wheel 失败。随后仅允许该必要依赖从官方 PyPI sdist 构建，得到纯 Python wheel，安装成功。[官方 tpk_ar 发布页](https://pypi.org/project/tpk-ar/)说明其用途为 TPK 解析器；它不是可选 TypeTreeGenerator。

实际版本：UnityPy 1.25.4、tpk_ar 0.2.4、lz4 4.4.5、brotli 1.2.1、Pillow 13.0.0、texture2ddecoder 1.0.6、etcpak 0.9.15、astc-encoder-py 0.1.12、fmod_toolkit 0.1.3、pyfmodex 0.7.2、fsspec 2026.9.0、attrs 26.1.0、archspec 0.2.8；pip 保持 25.0.1。完整固定版本见 [requirements-lock.txt](../reports/task005/requirements-lock.txt)，来源 URL、下载哈希与环境见 [install-report.json](../reports/task005/install-report.json)。锁定的是已安装运行环境；sdist 的临时隔离构建依赖未完整固定，不声称构建 wheel 可逐字节重现。

获准环境中重装的等效命令（本轮已执行安装，不需重复）：

```powershell
.\.venv\Scripts\python.exe -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: --no-binary=tpk-ar --no-cache-dir -r reports/task005/requirements-lock.txt
.\.venv\Scripts\python.exe -m pip check
```

重复调查命令（覆盖本轮生成报告，保留文档）：

```powershell
.\.venv\Scripts\python.exe -I -B scripts/run_inspection.py
```

[inspect_assets.py](../scripts/inspect_assets.py)固定单一输入，以 bytes 加载，不向 Environment 提供游戏目录；不调用外部指针 dereference、图像/音频解码、patch/save/export。Python audit hook 阻止其他游戏文件打开、游戏文件写入、网络连接和子进程。此钩子为脚本防误用约束，不是对任意原生扩展的系统级安全沙箱。自定义字段仅在嵌入结构可用时尝试读取；最终两个故意的兼容性探针保留实际失败信息，不保存完整对象字典。

[run_inspection.py](../scripts/run_inspection.py)使用标准库 Windows API 监控实际解析进程；启动前可用内存须至少 2 GiB，运行中每约 50 ms 检查实际进程工作集/私有内存及可用物理内存，达到 120 秒、2 GiB 进程阈值或可用内存低于 2 GiB 时终止。一个监控进程管理一个解析工作进程，虚拟环境可能另有系统启动器；不并发解析资源。阈值为采样保护，可能短暂超出，非内核硬配额。

### 已确认结果与证据索引

| 结果 | 证据 |
| --- | --- |
| UnityPy 实际识别目标版本 2021.3.16f1 | [summary.json](../reports/task005/summary.json) |
| 输入 69,545,712 字节，SHA-256 `8da30d4d44fb862b659125a345e8b74e6bfb8ade138c71d50d9adc32a3961cd1` | 同上；哈希针对本轮唯一输入 |
| 共 22,828 个对象 | [objects.json](../reports/task005/objects.json)，包含 PathID、类型、名称、大小、嵌入结构状态；候选是名称筛选，不是已验证角色分类 |
| 4,423 GameObject、4,247 MonoBehaviour、3,265 Sprite、1,018 Texture2D、751 SpriteRenderer、116 Animator、100 AnimationClip、37 AnimatorController | summary 类型统计；此文件未发现 MonoScript 对象 |
| 文件关闭嵌入 Type Tree | `embedded_type_tree_enabled=false`；内建对象可由 UnityPy 自带结构读取，不代表自定义字段可读 |
| 4,247 个 MonoBehaviour 均可读取基础头部，m_Script 全部指向 FileID 1 | [references.json](../reports/task005/references.json)；全部引用目标都尚未加载 |
| 37,053 条引用记录 | references；仅选择的结构类型及 MonoBehaviour 头部，不是所有资源的完整引用图 |
| 外部声明：FileID 1=`globalgamemanagers.assets`，2=`sharedassets0.assets`，3=`Library/unity default resources`，4=`Resources/unity_builtin_extra` | [externals.json](../reports/task005/externals.json)；仅记录声明，没有打开目标 |
| 最终运行退出码 0，耗时约 1.84 秒 | [monitor.json](../reports/task005/monitor.json)；实际 worker PID 与 launcher PID 分开 |
| 监测到的工作集峰值 260,063,232 字节（约 248 MiB），采样私有内存峰值 242,343,936 字节 | 同上；开始可用约 3.98 GiB、最低采样可用约 3.69 GiB，未触发保护；不推广为 bundle 内存预测 |
| 报告计数、PathID 唯一性、本地引用目标完整性、单输入访问及脚本语法校验通过 | [validation.json](../reports/task005/validation.json)，另记录最终脚本哈希 |

### 第一组可复核引用链

下列 PathID 均属于 resources.assets，除非明确标注外部。精简证据见 [appearance-evidence.json](../reports/task005/appearance-evidence.json)；完整边可按 source_path_id 与 field 在 references.json 定位。

1. **胡须命名对象与外部脚本定义：** MonoBehaviour `Beard00`（18776）→ `m_Script`（FileID=1、PathID=2862）→ 外部 `globalgamemanagers.assets`。该对象 `m_GameObject` 为零指针。已确认的是名字、对象类型、指针与文件声明；尚不知目标 MonoScript 类名，不能直接把它认定为 Hair/Face/Beard 数据类。
2. **Hair 层级：** GameObject `Hair`（5122）→ `m_Component[0].component` → Transform 10950 → `m_Father` → Transform 9620 → `m_GameObject` → GameObject `Head`（5556）。父 Transform 的 `m_Children[1]` 回指 10950。证明这组资源存在头部/头发命名层级，不证明它是玩家角色或运行时使用哪个发型。
3. **显示资源引用：** GameObject `BattleCharacterPedestals`（5170）→ `m_Component[1].component` → SpriteRenderer 17524 → `m_Sprite` → Sprite `BattleCharacterPedestals`（2646）。同一 Renderer 的 `m_Materials[0]` 指向 Material `Shader Graphs_Dissolve`（134）。这是底座命名对象，不能当作人体/外观系统已打通的证据。

另发现 `Face` 命名 GameObject，以及 `Armor_01_Portrait_Male`、`HighMage_Portrait_Male_Front`、`SkinColorBase`、`SkinColorShade` 等 Sprite 名称。只读取元数据，没有查看图片，因此无法确认视觉内容或它们的组合方式。185 个候选包含 `Crosshair` 等关键词误匹配，不应作为外观对象总数。

### 实际阻碍、诊断与未解决事项

[errors.json](../reports/task005/errors.json)记录两个自定义结构探针失败：

- Beard00（18776）：`Expected to read 108 bytes, but only read 40 bytes`。
- GlassesOfTrueSeeingFaceExtra（18779）：`Expected to read 168 bytes, but only read 60 bytes`。

结合关闭的嵌入 Type Tree、未配置生成器以及 UnityPy 基础头部读取行为，当前基础结构不能完整解释这些对象。未将剩余字节自行猜测为发型索引、颜色或 Sprite 引用；未读取程序集生成结构。名称读取成功与自定义字段读取成功是两个不同结论。

诊断记录：第一次全 wheel 安装失败见 [install.log](../reports/task005/install.log)，成功重试见 [install-retry.log](../reports/task005/install-retry.log)。最初 PowerShell 监控脚本被未签名执行策略拒绝，随后移除，改用 Python 标准库监控，未改执行策略。第一次监控误采 Windows venv 启动器，结果保留为 [monitor-launcher-invalid.json](../reports/task005/monitor-launcher-invalid.json)，不得用于性能判断。最终版增加 PID 握手，确保监控实际 worker。一次读取报告的辅助命令因 PowerShell 引号处理失败，未影响资源或报告；最终校验已通过。

本轮未定位 AppearanceManager、Hair/Face 的实际脚本类，未将 BattleCharacter 类名和资源实例关联。Animator 等已枚举并记录结构引用，但未证明和目标外观对象的关联。输出 fields.json 仅保留候选或每种结构类型的首例字段摘要，避免重复保存完整机器结构。

### 对 Hypotheses / Unknowns 的更新建议

- “分部件外观”增加了 Hair/Head 层级及肤色/肖像命名 Sprite 的资源证据，但仍是假说，尚未证明运行时组合、染色或骨骼机制。
- “静态立绘与战斗共享参数”保持未验证；本轮没有发现可证明共享参数流的完整链。
- 将“UnityPy 是否可用于本游戏”缩小为：此资源文件的枚举、内建结构与基础引用解析已验证；其他容器及自定义字段仍未知。
- 将“脚本关联在哪里”推进为：resources.assets 中全部 MonoBehaviour 的脚本指针落在 globalgamemanagers.assets；具体类名需要下一份输入。

### 下一步最有价值的对象及新增授权

建议仅新增授权读取 `DATA\globalgamemanagers.assets`（此前元数据大小 926,144 字节），并允许与本轮 resources.assets 在同一受控环境内关联。优先检查其 PathID 2862 的类型与类名，再按 resources.assets 已记录的 m_Script 指针查找 AppearanceManager、Hair、Face、BattleCharacter 等类名及对应实例。理由是现有 4,247 条脚本指针明确指向它，而不是依据文件名猜测。

该新增输入仍只涉及 Unity 序列化文件，不需要先反编译 DLL。即使成功恢复类名，缺失自定义结构仍可能阻止字段分析；到那一步再决定是否申请程序集元数据/type tree 方案，不自动安装生成器或读取程序集。当前调查到此结束，未扩大输入范围。

## Harness Maintenance 001：Review 修订与回归（2026-12-02）

原始故障：Task 005 期间默认 Sandbox 曾返回 `helper_unknown_error: setup refresh had errors`；第一次 Smoke Test 为 2 PASS / 3 FAIL，Git 报 `.git` 属于 CodexSandboxOffline、当前用户为 LOCAL_USER，Store Python 虚拟环境报 `Unable to create process using ...WindowsApps...python.exe`。人工已修复 Sandbox/Git ownership 并将基础解释器迁至 `__TOOLS_VOLUME__\Python\Python312`、重建/迁移 `.venv`。用户报告已有 Windows MXC 运行日志证据；本轮工具不返回后端名称，未独立复核该日志。迁移后的 Smoke Test 5 PASS / 0 FAIL，默认权限下 Git 不再报 ownership 错误，Python 3.12.10 和 UnityPy 1.25.4 均可运行；没有使用 safe.directory 或提权。

最小修订：监控分别记录 Worker/Launcher 退出码，Worker 非零退出标记 `worker_failed`；检查终止 API 返回值及有界等待，清理失败显式标记 `cleanup_failed`。每次运行使用 UUID 独立目录、原子 JSON 握手和 token 校验，不再使用固定 PID 文件或覆盖 `reports/task005`。`monitor.json` 初始为 running，只有双进程成功退出且必需报告齐全才设置 `reports_complete=true` 并记录报告哈希；失败运行的部分输出不作为成功结果。握手尚未取得 Worker 身份时，无法核实其后代清理会明确报告，而非宣称清理成功。

无游戏资源的标准库测试：正常退出、退出码 17、0.8 秒超时、将测试内存阈值降到 1 字节触发保护、两组无害 Worker 并发隔离，共 **5 PASS / 0 FAIL**。保护路径检查了 Worker/Launcher 已退出且 cleanup_errors 为空；不是通过大量分配内存制造压力。首次并发测试曾在读取新 `ready.json` 时遇到 PermissionError，保留于 [该运行 stderr](../reports/harness-maintenance001/d30df591c3964ac699a725f9bbb55092/stderr.log)。增加同路径、同权限的限时重试后通过，原因未证实，不解释为已确认的 Sandbox 缺陷。正式测试记录：[tests-a363162a56dd44e9ac22097a8e59bb3b.json](../reports/harness-maintenance001/tests-a363162a56dd44e9ac22097a8e59bb3b.json)。复测命令：`.\.venv\Scripts\python.exe -I -B scripts/test_harness.py`。

资源回归：[regression-33fbe7c798f74adbb69745df6f443ebb.json](../reports/harness-maintenance001/regression-33fbe7c798f74adbb69745df6f443ebb.json) 中全部检查通过，原 Task 005 目录的逐文件 SHA-256 在运行前后完全一致。唯一输入仍为 resources.assets，输入 SHA-256 与基线相同（`8da30d4d44fb862b659125a345e8b74e6bfb8ade138c71d50d9adc32a3961cd1`），UnityPy 1.25.4、22,828 对象、37,053 引用、Hair→Head、Beard00→外部脚本 2862、两个自定义结构解析失败均一致。objects/references/fields/errors/externals/appearance-evidence 的 JSON 内容全部与基线一致，未调整结果迁就计数。复测命令：`.\.venv\Scripts\python.exe -I -B scripts/test_harness.py --regression`；该选项会读取已授权游戏输入，普通测试不会。

本次 [monitor.json](../reports/harness-maintenance001/33fbe7c798f74adbb69745df6f443ebb/monitor.json)：1.75 秒，工作集峰值 250,593,280 字节（约 239 MiB），采样私有内存峰值 222,248,960 字节，Worker/Launcher 退出码均 0，reason=completed，无清理错误。相对旧基线约 1.84 秒/248 MiB 的性能变化属于本次测量波动，不作速度提升结论。保护仍为采样阈值而非内核硬配额；强制终止失败、握手前无法识别后代等异常分支未全部注入测试。资源共享机制与自定义 Type Tree 缺失仍未解决。`运行结果.txt` 为人工诊断记录，未读取、删除或纳入版本基线。本轮未改 AGENTS.md、未安装依赖、未更改系统配置或游戏文件、未创建 Commit。

## Task 006：跨文件脚本类型映射（2026-12-02）

### 范围、方法及证据

基于 checkpoint `4772fbb`，仅实际读取 `DATA\globalgamemanagers.assets`，复用 Task 005 的 objects/references/externals/summary。没有重读 resources.assets，也没有读取 DLL；报告中的 Assembly-CSharp.dll 等仅为 MonoScript 序列化名称字符串。新增文件为 926,144 字节，SHA-256 `7ce3827ddf309e87af8a806249b3fd60feaca9310216d268628155f76cd5dd0e`，Unity 2021.3.16f1；嵌入 Type Tree 关闭，但内建 MonoScript 结构可以解析。

正式证据与命令见 [Task 006 索引](../reports/task006/README.md)，正式 run 为 `d8db201baf524edc8fec83ed2f5c16cd`。解析 3,962 个 MonoScript，字段包含文件身份、PathID、ClassName、Namespace、AssemblyName，解析错误为 0。4,247 条 resources.assets MonoBehaviour 脚本引用 **全部匹配，覆盖率 100%，未匹配 0**。覆盖率仅指 Task 005 已记录的这批实例，不代表全游戏。FileID 按来源文件 externals 解释；所有引用的 FileID 1 在 resources.assets 中映射到 globalgamemanagers.assets，而目标文件自己的 FileID 1 是另一条声明，不能混用。

### 已确认的类型与实例

下表脚本 PathID 属于 globalgamemanagers.assets；实例数量仅统计 resources.assets。除 SpriteSkin 外命名空间均为空、程序集名均为 Assembly-CSharp.dll。

| 实际脚本类型 | 脚本 PathID | 已知实例数 |
| --- | --- | --- |
| AppearanceManager | 1139 | 8 |
| BattleCharacter | 468 | 8 |
| SpriteScriptableObject | 1764 | 88 |
| Beard | 2862 | 1（Beard00，resources.assets:18776） |
| FaceExtra | 2957 | 5 |
| Hair / Face | 224 / 4018 | 各 0 |
| HairMonoB / FaceMonoB / BeardMonoB | 2779 / 230 / 2487 | 各 0 |
| HairDatabase / FaceDatabase | 2056 / 2458 | 各 0 |
| PortraitUI / CustomPortraitUI | 3062 / 1449 | 各 0 |
| RandomAdventurerBattleCharacter | 4000 | 0 |
| UnityEngine.U2D.Animation.SpriteSkin | 1440 | 248；程序集名 Unity.2D.Animation.Runtime.dll |

其他 Portrait UI 脚本也有定义但本批无实例。筛选时排除了 Febucci.UI.Core 的 Appearance 动画类及名称含 Interface 的误匹配。SpriteScriptableObject 的 88 个实例中可见技能/效果名称，如 EyeOfRevelationSprite、DamageShield；不能仅凭脚本名将其全部归类为角色立绘。0 实例表示本批未发现，不能推论类型未使用或游戏不存在相应资源。

### 新确认的引用与结构

Beard00 的跨文件链确认为 `resources.assets:18776 → m_Script(FileID=1, PathID=2862) → globalgamemanagers.assets:2862 MonoScript Beard`，解决了 Task 005 中该脚本类型未知的问题。

8 组 GameObject 均实际挂载 AppearanceManager、BattleCharacter 和 Animator：BardClass_Female（7527）、ClaymoreClassMale（6861）、MonkClassFemale（8461）、ArcaneKnight_Female（5609）、ClaymoreClassFemale（5273）、ArcaneKnight_Male（5893）、BardClassMale（8662）、MonkClass_Male（8948）。这些 PathID 全部属于 resources.assets。以 BardClass_Female 为例，组件指针分别指向 22136（AppearanceManager）、22703（BattleCharacter）、13197（Animator）；Animator 的 m_Controller 指向 1453（AnimatorController，名称 BardClass_Female）。同一 GameObject 的组件共存不等于方法调用或字段共享。

从这些根节点的已有 Transform 子引用可以到达 52–80 个 SpriteRenderer/组，包含特效、阴影、底座，不能当作人体部件数量。其中每组有 19–33 个 SpriteRenderer 所在 GameObject 同时有 SpriteSkin 实例。例如 Ebene 23（6108）挂 SpriteRenderer 16974（m_Sprite→1998），同时挂 MonoBehaviour 21868（m_Script→globalgamemanagers.assets:1440 SpriteSkin）。所有引用边来自 Task 005 结构数据，无新增猜测边。局部图仍有边界节点和未解析外部引用，不能用缺边证明不存在关系。

### 假说更新与剩余阻碍

- **增强支持：** 分部件、骨骼驱动的角色资源表现。证据从程序集存在推进到已知实例、同物体 SpriteSkin/SpriteRenderer 绑定、Animator 与控制器引用；仍未运行游戏验证实际激活情况。
- **未进一步证实：** 静态立绘分层合成。本轮没有匹配 Portrait UI 实例，8 组层级的已记录 Sprite 引用也没有 Portrait 命名命中；不将后者当作反证。
- **仍未知：** 静态/动态共享外观参数的字段、索引、颜色处理与调用流程。AppearanceManager 与 BattleCharacter 共存为相关性线索，自定义 Type Tree 缺失仍阻止字段解读。Beard00 原有 108/40 字节失败没有因脚本类名解析而消失。
- **快照限制：** 本次关联是旧 resources.assets 快照与本轮 globalgamemanagers.assets 快照；本轮未重新验证磁盘 resources.assets 哈希。报告保留两者输入哈希与基线文件哈希，不声称覆盖未来更新版本。

### 实现与验证

新增 [inspect_crossfile.py](../scripts/inspect_crossfile.py)、[test_crossfile.py](../scripts/test_crossfile.py)；现有 Watchdog 仅增加 task006 输出组、明确的必需报告列表及 `--task006` 入口。原 Task 005 输出未覆盖。20 项校验通过，包括跨文件同 PathID 冲突、来源 FileID 重映射、空指针、缺失目标、错误对象类型、解析失败保留，以及实际覆盖率/图边来源/报告哈希验证。原 Watchdog 的无游戏测试仍为 5 PASS / 0 FAIL，记录为 [tests-e0ca22efe8324e65b052fea41490338d.json](../reports/harness-maintenance001/tests-e0ca22efe8324e65b052fea41490338d.json)。

默认 Sandbox 下正式运行约 1.484 秒，监测工作集峰值 165,699,584 字节（约 158 MiB），Worker/Launcher 均退出 0，无清理错误，未触发保护。仅访问白名单新增资源；没有安装依赖、读取 DLL、生成自定义 Type Tree、导出资产或创建 Commit。AGENTS.md 未修改。

### 下一步建议

优先选择 BardClass_Female 的 AppearanceManager（22136）及其 BattleCharacter（22703）作为小范围研究样本。现有授权内可继续整理 Animator/显示层级，但不能凭此解决自定义字段。最有价值的下一项证据是这些类的可信序列化结构：先寻找作者公开的字段说明；若必须读取程序集元数据或使用 type tree 生成器，另行申请具体权限，不以现有资源解析授权代替。若转而寻找 Portrait UI/Hair/Face 实例，需要新增场景/资源文件输入授权；当前不能从“0 实例”断言它们位于某个特定未读文件，sharedassets0.assets 的外部声明也不足以证明其中含有目标。
