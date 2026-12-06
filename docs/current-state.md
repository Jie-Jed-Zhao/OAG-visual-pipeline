# 当前工程状态与 M1 交接

状态更新于 2026-12-07。本文是当前工程状态入口；[Discovery](discovery.md) 保留历史叙述，[AGENTS.md](../AGENTS.md) 规定长期边界。任务中的“本轮”“下一步”只在当时有效。本文不授予执行权限。

## 目标与里程碑

首要目标为 Agent Engineering 能力建设，次要目标为角色静态立绘、战斗动态形象及视觉一致性。限个人学习、私人非商业使用。

| 阶段 | 当前状态与依据 |
| --- | --- |
| Task 005 / Harness Maintenance 001 | 用户已验收；`4772fbb` 保存调查与 Harness 基线，现存报告完整性复核通过 |
| Task 006 | 用户已验收；4,247 条实例到脚本映射已完成，正式成果纳入 CP003 批准清单 |
| Task 007 | 原生自定义立绘已通过原定 M0 PoC 范围内的人工验收 |
| M0 Closure 001 | 初评为 PASS WITH MINOR REVISIONS；2026-12-07 用户转达 Supervisor 确认已通过 |
| M0 Closure 002 | 2026-12-07 用户转达 Supervisor 确认 Fresh Session Qualification 已通过 |
| M0 Closure 003 / CP003 | Supervisor 已批准 27 文件清单，用户已授权提交；CP003 成功创建并通过提交范围及状态核验时，M0 正式关闭生效；失败或不一致时不生效 |
| M1 | 尚未启动；先确定目标、验收条件及操作授权 |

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

1. **M0 正式关闭：** Closure 001、002 已获 Supervisor 确认通过；用户已授权按批准清单创建 CP003。成功提交并核验后关闭生效，实际 commit ID 与核验结果由执行汇报及 Git 历史确认，不在提交后另改文档。未授权推送。
2. **M1 目标选择：** 优先以原生自定义立绘流程为低侵入起点，定义交付与一致性评价标准；目前没有证据证明导入肖像改变战斗形象。不要自动续跑资源调查。
3. **若转向外观机制研究：** BardClass_Female 的 R:22136/R:22703 是有结构证据的最小样本；缺失可信自定义序列化结构是主要阻碍。读取 DLL、生成 Type Tree、安装工具或新增输入必须另行明确授权，不能猜测剩余字节含义。
4. **版本基线：** CP003 在 `4772fbb` 基础上补齐 Task 006/007 和工程状态整理；已批准路径、排除项及核验条件见 [CP003 清单](checkpoint-003.md)。本次授权仅覆盖该 27 文件清单，按精确路径暂存，不使用全目录 staging。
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
