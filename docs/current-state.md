# 当前工程状态与 CP016 交接

状态更新于 2026-12-24。本文是当前工程状态入口。[Discovery](discovery.md) 保留历史叙述，[AGENTS.md](../AGENTS.md) 规定长期边界。下方旧检查点按当时状态保留。本文不授予执行权限。

## CP016 · 通用五官完成

M3-3 正式基线 CP016。唯一选定父包为本地 `artifacts/task052/r2/package/`，安装为原版 A。先读 [CP016 交接](checkpoint-016.md)和[冻结证据](../reports/checkpoint016/evidence.json)。只读复核用 `.\.venv\Scripts\python.exe -B scripts/checkpoint016_verify.py`。

通用五官 28/28，总计 54/98。MB09 和女性鼻部实机通过。F13、F14 均选实验条件 A，保留共享，男性眼鼻局部交叠按人工偏好接受，五官整改关闭。后续建议先发型 37，再胡须 7。历史任务待审、待修和部署状态均以本次决定为准。后续工作另需授权。

## CP015 · 通用外观第二批（历史）

M3-3 进行中。正式工程基线 CP015，后续生产父包为本地 `artifacts/task048/r2/package/`。安装保持原版 A。先读 [CP015 交接](checkpoint-015.md)、[冻结证据](../reports/checkpoint015/evidence.json)和[实机及恢复结论](task049-stage-b.md)。Task047–049 各阶段的待审和部署状态仅代表当时。

第二批离线 17/17，累计 42/98 个静态槽，实机有条件通过。人工接受带 MB09 远颊缝隙冻结，后续必须修正。建议下一批完成剩余男女各六款五官并修 MB09，须另获任务授权。

## CP014 · 职业装备首件联合验收（历史）

**M3 进行中。当前安装为原版 A，独立回读 5/5 匹配。** CP014 冻结 CP013 基础上的男性 Archer v2 和女性 Mage v1，联合候选 C 保留在本地 Task045/package。Human 已在测试范围内通过，Human 与 Mira 已审阅 Task043–046。见 [CP014 交接、部署限制与延期事项](checkpoint-014.md)和[冻结证据](../reports/checkpoint014/evidence.json)。

下一阶段计划职业装备小批量试生产，策略待 Human 与 Mira 决定。当前存档集合与 Task045 首次构建时不同，旧部署入口的校验会拒绝直接重放。以下及 Task043–046 记录中的安装状态、待验说明与操作授权均限于当时时点。

## CP013 · 首批通用外观组件及工程质量加固（历史）

**M3 IN PROGRESS。当前安装已恢复原版，五项 SHA-256 独立复核一致。** Human 与 Mira 有条件通过 17 件及后续兼容性修正。最终候选在本地 Task040/package，Task041 是该包的部署记录。全局画风和工艺仍待定。见 [CP013 验收、依赖及重新部署](checkpoint-013.md) 和[核验记录](../reports/checkpoint013/evidence.json)。

## Task041 部署保留 · Task042 可靠性整改（以下均为历史）

Task042 期间曾保留 Task041 部署，CP013 已使用其[独立清单](../artifacts/task041/installation/recovery.json)完成原版恢复。见[整改与补充验证](task042.md)和[现场复验卡](task041.md)。旧报告中的安装状态仅代表当时环境。

## Task039 — 面部与胡须校正，仅离线（历史）

Human 已反馈 Task037 攻击及受击正常，并发现静态面部、附着问题。当时安装保留 Task037，CP012 仍冻结。Task039 当时未部署。[工程报告](task039.md) · [绿色现场组合对照](../artifacts/task039/field.png) · [五官对照](../artifacts/task039/final.png)。当时仍待 Human 与 Mira 审阅。

## Task037 — 部署时记录

当时安装为 CP012 加 Task036 最终批次，五项落盘哈希已核对。见[历史现场清单](task037.md)。该清单已不适用于 Task041。

## Task036 — 小批量二次审阅

Task035 外部首检通过 9/17（52.9%）。本次保留九件，另八件返工，等待 Human 与 Mira 二审。[对照](../artifacts/task036/delta.png) · [诊断及复现](task036.md) · [重载核验](../artifacts/task036/audit.json)。CP012 仍为冻结基线，未部署。

## Task035 — 男女通用外观组件小批量试生产

17 件进入离线审阅。见[总览](../artifacts/task035/roster.png)、[批次记录](checkpoint-013.md)及[逆差分与覆盖验证](../artifacts/task035/audit.json)。当时 CP012 仍为冻结基线，安装保持原版。Task035 的逆差分回到 CP012 联合候选，后续实装需独立清单。

## CP012 — 男女动静态联合首件冻结

**M3 IN PROGRESS。Task034 CLOSED / PASS。** Human 认可女性 Rogue 肩部修正、两套五官及战斗预览联动、攻击受击和男女 UI 协调性。五项安装资源已恢复原版，Task034 联合包保留在本地。全量组件尚未适配，全局风格及工艺待小批量试生产后冻结。

从 [CP012 验收范围、复现和重新部署](checkpoint-012.md) 与 [五文件哈希及证据](../reports/checkpoint012/evidence.json) 继续。以下为历史状态。

## CP011 — 男性动静态联合首件冻结

**M3 IN PROGRESS。Task030 离线审阅通过，Task031 CLOSED / PASS。** Human 已放行目前完成的男性动静态联合首件，范围限已适配组件和实际验证场景。安装五文件已恢复原版，联合包保留在本地。女性首件尚未开始，未放行全组合或批量生产。全局美术风格和生产工艺待小批量试生产后冻结。

从 [CP011 验收、复现与重新部署](checkpoint-011.md) 和 [脱敏证据](../reports/checkpoint011/evidence.json) 继续。旧检查点的待验状态保留为历史记录。

## CP010 — 男性静态首件冻结

**M3 IN PROGRESS。Task029 CLOSED / PASS。Human 放行男性静态首件。** 动态首件升级、全量组件兼容性尚未完成，批量生产未放行。全局美术风格计划在 Batch Test 后冻结。

Task027 的参考传递与分层实验有效，美术候选未采用。Task028 完成男性静态素体、五官和局部网格重设计。Task029 修正比例、颈部、发型与共用头顶，完成原生部署及恢复。见 [CP010 交接](checkpoint-010.md) 和 [脱敏核验结果](../reports/checkpoint010/evidence.json)。

## CP009 — M3 男性盾卫首件工程管线

**M3 IN PROGRESS。首件工程管线在实际验证范围内通过。美术质量仍未达到 Human 的最终审美预期，批量生产尚未放行。** 布拉诺克的具体设计和工艺只用于本次试验。后续重点是提升美术质量，并保留当前版本作为可比较的工程基线。

| 任务 | 状态与交付 |
|---|---|
| Task023 | CLOSED / PASS。完成原生组件清点、共享关系与首件依赖分析。 |
| Task024 | 已建立存档只读选型、原生立绘和战斗待机离线装配及 A/B 检查能力。 |
| Task025 | 首件试生产完成，首次构建双流候选。返工由 Task026 承接。 |
| Task026 | CLOSED / PASS（实际工程验证范围内）。完成短须返工、独立动作身体层、安装级部署与恢复、Human 现场观察。 |

游戏两条安装资源流已恢复原版，配套文件哈希一致。111 和共享自动存档发生变化，另外三个具名槽不变。111 当前外观已变，复现首件应使用保留的原配置。受击仅有人工观察，未逐帧核验，也未穷尽其他动作和共享组合。历史付费、外发、提取及安装授权均不延续。

从 [CP009 复现与验收说明](checkpoint-009.md) 和 [脱敏证据](../reports/checkpoint009/evidence.json) 恢复上下文。本地原稿、资源流、存档相关记录和现场截图均未纳入 Git。

## CP008 — Hair_01 × Face01 联合装配

**Task022 CLOSED / PASS。M2 核心工程目标已完成，Retrospective Pending。** Task023 与 M3 均未启动。

在同一原版资源流上合并两项已验收组件，完成冲突检查、独立重载、逆补丁恢复及一次受控部署。用户确认游戏内联合验收通过，接受攻击、发色切换、肤色切换及保存重载未逐项确认，不追加测试。安装资源已恢复原版，配套文件一致。四个具名存档含测试槽均未变化，共享自动存档有变化。见 [Task022](../reports/task022/README.md)、[现场记录](../reports/task022/stage2.md)和[结项证据](../reports/task022/closure-evidence.json)。

CP008 收录三份 Task022 脚本及轻量证据。复跑依赖原工作区的 Task013、Task018、Task020、Task021 数据及本地 Task017 安装辅助脚本。图片、游戏资源、逆补丁、存档快照和原始现场日志留在本机。本次部署与恢复授权已用完。

## CP007 — Face01 男性五官集成

Task021 已结项。v1 验证虹膜处理，v2 在原网格内调整线稿透明度和眼白 RGB。用户确认五官 1 的立绘、颜色兼容、动态实战和保存重载通过。安装资源已恢复原始哈希，A′ 通过定性核验。见 [结项记录](../reports/task021/README.md)、[资源映射](../reports/task021/mapping.json)及 [v2 验证](../reports/task021/validation-v2.json)。

本地复跑需要 Task013 调查数据、Task017 安装辅助脚本、Task018 图层、Task020 部署提案与原始备份，以及 Task021 本地美术输入。图片、资源副本、逆补丁、存档和现场日志仅留本机。

## CP006 — Hair_01 Vertical Slice

2026-12-12，Task018–020 完成。用户确认男性原生立绘、模型预览、白色与红色、重载、实战及 A′ 通过。安装文件恢复原始 SHA-256，三个既有具名槽未变，共享自动存档有变化。详见 [Task020](../reports/task020/README.md) 和 [离线验证](../reports/task020/runs/candidate-v2/validation.json)。女性立绘仅有离线证据。

CP006 收录生产脚本与轻量证据。原始及派生图像、资源包、存档、账户绑定的 Task017 依赖和现场日志留在本机。报告中的本地引用需原工作区。部署和恢复脚本依赖本地 Task017 实现。历史付费和安装授权仅适用于对应任务。

## CP005 — Native Component Replacement PoC

2026-12-08 更新。用户确认 M1 已全部验收，CP004 为正式基线。Task013–016 已通过阶段验收，Task017 **CLOSED — PASS**：原生立绘及编辑器动态预览的诊断变化被观察到；用户确认 A′ 双组件恢复，截图已归档。最终只读核验确认安装原始哈希及配套 assets 一致，全部 4 个存档字节未变。

用户授权以 CP004 `827aa64ec5669c222f9ba8be037a98033ec88cab` 为父提交建立 CP005，本地精确提交，不 push。见 [CP005 范围](checkpoint-005.md)、[技术摘要](m2-native-component-poc.md)及 [Task017 结项](../reports/task017/README.md)。实际提交 ID 以 Git 历史为准。尚未验证实战及跨分辨率行为；不启动新任务，不延续临时安装写入授权。

下文保留此前交接历史；其中“待关闭／待提交”等措辞描述当时状态，当前状态以文首 CP008 为准。

## 目标与里程碑

首要目标为 Agent Engineering 能力建设，次要目标为角色静态立绘、战斗动态形象及视觉一致性。限个人学习、私人非商业使用。

| 阶段 | 当前状态与依据 |
| --- | --- |
| M2 / CP008 | 核心工程目标已完成，Retrospective Pending。Task022 **CLOSED / PASS** |
| Task 005 / Harness Maintenance 001 | 用户已验收；`4772fbb` 保存调查与 Harness 基线，现存报告完整性复核通过 |
| Task 006 | 用户已验收；4,247 条实例到脚本映射已完成，正式成果纳入 CP003 批准清单 |
| Task 007 | 原生自定义立绘已通过原定 M0 PoC 范围内的人工验收 |
| M0 Closure 001 | 初评为 PASS WITH MINOR REVISIONS；2026-12-07 用户转达 Supervisor 确认已通过 |
| M0 Closure 002 | 2026-12-07 用户转达 Supervisor 确认 Fresh Session Qualification 已通过 |
| M0 Closure 003 / CP003 | 用户确认 M0 于 2026-12-07 正式关闭；Task 009 只读核对 HEAD 为 `15b8b9e3a7fe364ebec51d771341a09cb82ae7f2`，未重跑历史验收 |
| Task 008 | 用户在 Task 009 指令中转达 Supervisor Review 通过，无需返工；关键结论见 [M1 共享规范](m1-production.md) |
| M1 / Task 009 | **CLOSED — PASS；0→1 Feasibility PoC 成功完成**。正式交付 C08 奥拉 v02；Human 明确确认保存、退出、重启、读档及立绘持久性全部 PASS，并转达 Supervisor 最终验收 PASS。已接受的轻微显示限制及历史证据保留。Task 009 于 2026-12-07 关闭，[验收及校准输入](../artifacts/task009/acceptance-and-calibration.md)已准备；首轮历史关闭状态保留，不做 v03。第二名现按 Task 010 明确授权启动。全局 [v0.2 Anime-style Fantasy](m1-production.md)有效；M1 未关闭、未创建新 Checkpoint |
| M1 / Task 010 | **CLOSED — PASS；1→2 Scaling PoC 完成**。固定 C02 内莉娜，正式交付 v02；Human 确认最终版本保存、重启、读档及持久性全部 PASS，Supervisor 最终 PASS，接受轻微显示适配残差，不再返工。实际复用 v0.2、文字交接、Pillow 处理、版本／证据及验收方法；一次本地定位返工。[结项与校准报告](../artifacts/task010/closure-report.md)。全部历史保留，M1 未关闭、未创建新 Checkpoint，等待 Supervisor 后续指令 |
| M1 / Task 011 | **Closure Preparation 完成 — Checkpoint 已获批准**。Human 转达 Supervisor 已确认 A01–A06、B01–B06 全部 PASS，A07 工程 Checkpoint 待完成；接受显示残差。内莉娜 v02 三张已审阅截图已逐字节归档，缺口补齐，未重新测试。CP004 精确清单为 60 文件（1 修改、59 新增）。[CP004 提案及精确清单](checkpoint-004.md)。未暂存或提交，M1 未正式关闭 |
| M1 / Task 012 | **CP004 创建已获授权；M1 等待 Supervisor 最终关闭**。最终 60 路径已获批准；执行前 CP003、空索引、冻结内容与 102 个历史未跟踪路径核对通过。A07 在本地提交及父提交／范围／工作区核验通过后具备完成证据，实际 ID 与结果见 Git 历史及执行报告，不预填。A01–A06、B01–B06 PASS 保持，轻微显示限制保留。[执行条件](checkpoint-004.md) |

### Task 007 人工验收（R7-F01）

Human 和 Supervisor 在本次评审中确认了先前的游戏内人工测试，并已在早前对话中审阅原始截图。截图在本地仓库中的可用性尚未确认。原始交付报告中的“待人工验证”保留为交付时的记录。

| 人工观察项 | 结果 |
| --- | --- |
| 原生自定义立绘导入、游戏内立绘显示 | 两项均 PASS |
| 公会总览肖像缩略图、角色详情立绘 | 两个界面均显示正常，PASS |
| Alpha 透明表现 | 定性 PASS |
| 裁切与定位 | 已观察，未精确量化 |
| 游戏重启后能否保留自定义立绘 | 未测试 |
| 自定义立绘与动态战斗形象的关系 | 未验证 |

## 环境与可复用能力

Closure 001 于 2026-12-06 在默认 Sandbox 实际运行确认：Windows、64 位 CPython 3.12.10，基础解释器 `__TOOLS_VOLUME__\Python\Python312`，项目解释器 `.venv\Scripts\python.exe`。当时 14 项已安装包版本均与 [requirements-lock.txt](../reports/task005/requirements-lock.txt) 相符，包括 UnityPy 1.25.4、Pillow 13.0.0、pip 25.0.1。Closure 003 未重跑环境或功能验证。该文本有 UTF-8 BOM，自行读取时使用 `utf-8-sig`。

不使用旧 Store Python 路径；无需激活 venv、修改 Execution Policy 或全局依赖。历史安装来源与哈希见 [install-report.json](../reports/task005/install-report.json)。锁定的是运行依赖，不包含完整的 sdist 隔离构建环境，不能保证重建 wheel 字节一致。Sandbox 为 Windows MXC 是用户提供的日志结论，本次执行接口未直接暴露后端名称。Git 当前无需 ownership 绕过即可读取。

| 工具 | 能力及重用注意事项 |
| --- | --- |
| [inspect_assets.py](../scripts/inspect_assets.py) + [run_inspection.py](../scripts/run_inspection.py) | 固定单文件对象/选定结构引用调查；通过监控入口运行。默认资源调查会读取游戏文件，需新任务许可 |
| [inspect_crossfile.py](../scripts/inspect_crossfile.py) | `run_inspection.py --task006`：读取 globalgamemanagers 并关联 Task 005 报告，按文件身份解释 FileID/PathID |
| [test_harness.py](../scripts/test_harness.py) | 普通测试无游戏输入；`--regression` 会读 resources.assets。测试创建新报告，非纯只读检查 |
| [test_crossfile.py](../scripts/test_crossfile.py) | 合成解析器案例及已有报告校验；会重写传入目录的 validation.json，不对验收目录直接重跑 |
| [generate_test_portrait.py](../scripts/generate_test_portrait.py) | Pillow 原创测试图；固定输出会覆盖 Task 007 PNG/验证记录，保存验收证据前不要直接重跑 |

监控为 Windows 标准库实现：唯一运行目录与握手 token、Worker/Launcher 独立退出码、清理结果检查；120 秒、工作集/私有内存 2 GiB、可用内存下限 2 GiB，每约 50 ms 采样。它不是硬内存配额；未取得 Worker 身份时存在后代清理确认限制。Python audit hook 是防误用约束，不替代系统沙箱。当前不需 GPU、AssetRipper、ILSpy 或 TypeTreeGenerator。

## 已确认结果与边界

以下是已有资源快照和报告的事实，本次没有重新打开游戏输入。R 表示 resources.assets，G 表示 globalgamemanagers.assets；PathID 必须带所属文件。

| 事实 | 可复核证据 |
| --- | --- |
| Unity 2021.3.16f1；R 有 22,828 对象、37,053 条选定结构引用 | [Task 005 summary](../reports/task005/summary.json)、[references](../reports/task005/references.json) |
| G 的 3,962 个 MonoScript 均已解析；R 的 4,247 条脚本引用全部匹配，未匹配 0 | [Task 006 正式运行索引](../reports/task006/README.md)，含 summary/mapping/monoscripts |
| R:18776 Beard00 → m_Script(FileID 1) → G:2862 Beard | 同上；程序集名称字符串为 Assembly-CSharp.dll，不代表读取了 DLL |
| R:7527 BardClass_Female 同挂 AppearanceManager、BattleCharacter、Animator | R:22136 → G:1139；R:22703 → G:468；R:13197 → R:1453 AnimatorController，详见同上引用链 |
| 共 8 组同挂上述组件的显示层级，存在 SpriteRenderer 与 SpriteSkin 结构绑定 | Task 006 appearance/local-graph；统计包括特效、阴影和底座，不等同人体部件数 |
| R:5122 Hair → Transform10950 → 父 Transform9620 → R:5556 Head | [Task 005 appearance-evidence](../reports/task005/appearance-evidence.json) |
| R/G 未提供嵌入 Type Tree；两个自定义解析探针失败保留 | [errors.json](../reports/task005/errors.json)：Beard00 108/40 bytes、GlassesOfTrueSeeingFaceExtra 168/60 bytes |
| 原创 PNG 为 1024×1024 RGBA，存在 Alpha 0/128/255 | [Task 007 验证](../artifacts/task007/validation.json)、[人工测试说明](../artifacts/task007/README.md) |

Task 006 只读取 G，R 来自 Task 005 快照；不是同时复核当前安装的两个文件。两份输入 SHA-256 分别保存在 summary；本次不重新哈希游戏文件。100% 匹配仅指上述 4,247 条引用，不代表全游戏或全部字段覆盖。图由选定内建结构生成，缺失边不能推定关系不存在。

**支持的推断：** 多部件显示/骨骼结构与 AppearanceManager、BattleCharacter 的共存，支持参数化角色显示系统的研究方向。**尚未验证：** 立绘是否分层合成、静态与战斗是否共享参数流、颜色/发型字段语义、组件实际运行调用。用户早期黑盒观察称发型、胡须、发色、肤色及五官同时影响两套原版形象；这是用户观察，不等同实现机制证明。

Hair/Face 脚本存在但在 R 没有匹配实例；Portrait UI 相关类的存在不能定位运行时实例，更不能据此指定某个未读容器。SpriteScriptableObject 的已知实例名称偏技能/效果，不能认定为肖像数据。

## 历史证据与已处理的时序冲突

- [reports/README.md](../reports/README.md) 是 Checkpoint 002 的选择说明，所述“唯一纳入版本管理”限该 checkpoint；Task 006 是后续未提交成果。
- [正式 Harness 测试](../reports/harness-maintenance001/tests-a363162a56dd44e9ac22097a8e59bb3b.json) 为 5 PASS；[Task 006 后复测](../reports/harness-maintenance001/tests-e0ca22efe8324e65b052fea41490338d.json) 亦为 5 PASS；[回归比较](../reports/harness-maintenance001/regression-33fbe7c798f74adbb69745df6f443ebb.json) 全部通过。此处引用历史执行结果，本次未重跑 Harness。
- Task 006 正式运行是 `d8db201baf524edc8fec83ed2f5c16cd`，20 项校验通过；`f27d222d624447f087a234a994e8a9b8` 是初步运行，不混用候选列表。
- Discovery 早期“尚未解析”“尚未定位类名”“建议新增 G 输入”已分别由 Task 005/006 推进；原文留作时序证据。Task 005 的旧“重复命令覆盖报告”描述不适用于现有 Watchdog：现在创建 UUID 目录，默认仍归入 harness-maintenance001。
- 原始 Task 005 validation 的脚本哈希属于修订前版本，不能用于要求现有脚本回退。初次 launcher 内存采样已标 invalid，不与正式性能数据比较。
- README 已移除初始化阶段的“尚未进行资源解析”“本轮不安装第三方包”。历史法律摘要仍属于人工提供、未独立复核信息；没有找到许可文件不等同不存在版权限制。

## 待决事项、技术债与 M1 起点

1. **M0 正式关闭：** CP003 为 `15b8b9e3a7fe364ebec51d771341a09cb82ae7f2`；关闭状态来自用户批准增量，历史清单及验收记录保留。
2. **M1 已批准路线：** 原生视觉参考为主、可见 UI 信息为辅，Agent 提炼角色说明，经原创立绘生产与轻量后处理走原生导入；共享目标、验收标准及暂定假设见 [M1 共享规范](m1-production.md)。目前没有证据证明导入肖像改变战斗形象，不续跑资源调查。
3. **若转向外观机制研究：** BardClass_Female 的 R:22136/R:22703 是有结构证据的最小样本；缺失可信自定义序列化结构是主要阻碍。读取 DLL、生成 Type Tree、安装工具或新增输入必须另行明确授权，不能猜测剩余字节含义。
4. **版本基线：** CP003 在 `4772fbb` 基础上补齐 Task 006/007 和工程状态整理；历史批准路径、排除项及核验条件见 [CP003 清单](checkpoint-003.md)。Task 009 不授权 staging、commit 或 push；工作区新增状态尚未形成新 Checkpoint。
5. **工具小债：** 固定输出覆盖风险、默认调查报告组历史命名、采样阈值非硬限制、构建依赖未完全锁定。当前仅记录，未改脚本；无需为此引入框架。
6. **Task 006 图处理（R7-F02）**。Supervisor 先前指出两项待核实的限制。生成的局部关系图与随后对选定层级的遍历可能覆盖不同的节点。简化的图处理逻辑也可能误分类空引用、无效引用和外部引用。两项均为非阻塞技术债，留待后续核实，本次评审修订未复现。

## 清理候选（本轮全部保留）

| 候选 | 建议处置 |
| --- | --- |
| 回归目录中的 objects/references/appearance-evidence/fields/externals/errors 六份 JSON | 与 Task 005 字节相同，共 12,133,165 字节；继续不重复纳入 Git，保留本地历史 |
| Task 006 初步运行 f27… | CP003 提案仅选正式 d8…；初步运行全部保留本地，不纳入拟提交清单 |
| 多次试跑的 worker/ready 握手、重复 stdout/stderr 和中间 monitor | 不一概删除或忽略整组；保留被正式测试摘要引用的运行证据及失败诊断，其他文件暂不提交 |
| 根目录人工诊断文件 | `任务运行结果.md` 不入正式基线；`运行结果.txt` 当前未发现，不作删除推断 |
| `.venv`、缓存 | 已忽略，保持本地；不纳入版本历史 |

## Closure 001 初次整理时的轻量验证

2026-12-06 默认 Sandbox，只读项目证据及现有环境；未执行功能脚本、未访问游戏输入、未重建历史输出。

- Task 005 全部 16 文件 SHA-256 与回归保存值一致；正式回归和 Task 006 monitor 中的报告哈希全部匹配。
- 当前 14 项依赖版本匹配锁定记录；6 个 Python 脚本 AST 语法检查通过。首次版本读取因 BOM 被误认包名失败，改用 utf-8-sig 后通过，未修改锁文件或环境。
- Task 007 PNG 格式/尺寸/模式、完整 Alpha 计数和 SHA-256 与原 validation 一致。
- 跨文件映射数量、唯一源身份、目标脚本一致性及结构边来源另行只读核对；不调用会覆写 validation 的测试入口。
- 50 个文档相对链接全部有效，`git diff --check` 通过；AGENTS、脚本、机器报告、PNG 及根目录人工记录等 154 个保护文件的前后汇总 SHA-256 相同（`c756baa48bff985c0e78218275bcc6fe1ae6342b9ae1d04f84b5a605e65a1506`，按相对路径排序的逐文件哈希 JSON 计算，排除 README 文档）。无 staging/Commit。Git 的 LF→CRLF 提示属于现有配置，未调整配置。
- 整理后 Git：3 个已跟踪文件修改（README、Discovery、本轮开始前已有的 run_inspection.py），125 个未跟踪文件，暂存区为空；HEAD 仍为 `4772fbb`。本轮仅修改 README/Discovery，并新增本文。

更新本文时仅替换当前状态，新增调查证据仍进入独立任务目录；原始报告不覆盖。不要为减少未跟踪文件而删除历史证据。
