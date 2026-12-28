# Task086 ｜ CP019 私人交付候选 r01

**PACKAGE_READY · Live acceptance NOT_RUN**　目录 `__WORK_VOLUME__\OAG-Private\` 已完成唯一一次无覆盖交付。等待 Human 和 Mira 审阅。本次未执行任何正式入口，包括只读子模式。未访问真实 Steam 库、游戏、存档或恢复目录，未执行 Git 写入。原有 AGENTS.md 修改保留。

## 审阅顺序

1. [交付清单](../reports/task086/r01-publish.jsonl) 的 `reviewed` 提供源码、输入文件标识、报告摘要和预期九件摘要。`created → staged → renamed → PACKAGE_READY` 记录了从 `__WORK_VOLUME__\OAG-Private.task086-r01\` 到最终目录的交付。核对目录 ID、逐件 ID 与 SHA-256、`reopened=9`、`independent=true`。最终目录只有 Install.exe、Uninstall.exe、README-ZH.txt 和 T 子目录的六件。说明文件使用带 BOM 的 UTF-8 与 CRLF。
2. [正式版静态验证](../reports/task086/r01-release.jsonl) 可逐条检查命令、构建输入、二进制哈希、PE 导入和内嵌资源。[全尺寸验收](../reports/task086/r01-full.jsonl)、[故障验收](../reports/task086/r01-small.jsonl) 和 [控制台验收](../reports/task086/r01-ui02.jsonl) 只运行隔离版。
3. [用户说明源](../scripts/task086/README-ZH.txt) 对应交付根目录的 README-ZH.txt。审阅通过后由 Human 另行实装验收。未取得成功提示时不要启动游戏，保留现场及日志。未创建 CP020。

| 项目 | SHA-256 |
|---|---|
| Install.exe | `879d69ad7ff623dc74a313f5c973365d4e7186d35f5a785eb5eb9f0294b5f317` |
| Uninstall.exe | `b7e49754e53e8fa3c3d1d414c164fe2d3675ea0d081aa306d06f97f6737a4403` |
| T | `2f10ec67103266f8c3bd6ac2093641a951f3d9834fdf629a3f7458d603854d0e` |
| A | `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c` |
| r01-publish.jsonl | `d1ab3bad4493981c7757cab2254dc31a073e0490f4647d4cdec26c1dde0143ac` |

## 范围与来源

HEAD `6e4481f0d74635638265f34dcdb8cf472c88c1f9`。按 [CP019](checkpoint-019.md) 与 [冻结证据](../reports/checkpoint019/evidence.json) 逐件核验两套各 2,125,724,436 字节的文件，并复算按文件名排序的小写摘要映射的紧凑 JSON SHA-256。T 仅来自 `artifacts/task082/package/`，完整保留女法师 B 的 R:3001 网格，无美术重建。A 取 `artifacts/task069/original/resources.assets` 及 `artifacts/task029/installation/original/` 其余五件，仅作构建校验与隔离测试，未随包交付。交付后再次核对 12 件及 HEAD。

[Task085](task085.md) 的 r04-full 与 r04-small 两份记录均以 PASS 结束，报告摘要及九个源码摘要均匹配。沿用其 `io.hpp`、`journal.hpp`、`steam.hpp` 和替换顺序。未改动旧任务，未访问其测试树。旧记录覆盖真实锁、硬链接、目录联接、末件记录缺失及破损日志拒绝。本票重点复测启动、首用、界面与恢复分支。

## 配置和运行约束

[main.cpp](../scripts/task086/main.cpp) 对安装与卸载使用同一核心，交换方向由编译常量选择。[profile.hpp](../scripts/task086/profile.hpp) 强制互斥选择配置。正式配置为 2026000 / 22403730，清单 `__GAME_VOLUME__\Steam\steamapps\appmanifest_2026000.acf`，目标 `__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data`，进程 `Our Adventuring Guild.exe`。这里的实际路径仅作为配置字符串。T 相对于程序定位，禁止外部目标参数。两入口共享版本、A/T 摘要与目标文件身份绑定，不绑定开发工作区或某一个入口的文件名。

- 父进程先取目标互斥锁，再逐级检查或建立日志目录。日志固定在 `__WORK_VOLUME__\OAG-Recovery\logs\2026000\22403730\`。首次卸载无安装记录时，单独回读六件原版，版本目录不产生备份。首次安装从实装原版新建并验回六件后才允许替换。版本目录 `__WORK_VOLUME__\OAG-Recovery\2026000\22403730\` 仅容纳 `A\` 与 `journal.bin`。保留整个恢复目录。
- 工作盘的首次备份、游戏盘的暂存各需一套并预留 64 MiB，建议包已就位后两盘各留 2.5 GiB。实际恢复只依赖卸载入口、可验证的记录和原版备份。每次替换前检查 Steam、进程、占用、空间和身份。两卷分别判断，同卷夹具另加合计判断。仅在目标卷内最终替换。整套非原子。
- 逐件刷盘保存 READY、INTENT、DONE，用新进程回读后才写 END。只认日志、哈希与文件 ID 相符的连续前缀。明确归属的中断安装可通过卸载恢复，未确认的混合状态保持不变。日志链不提供抵抗恶意本地伪造的认证。
- [feedback.hpp](../scripts/task086/feedback.hpp) 显示中文进度、结果、安全提示、日志位置及关闭提示。并发拒绝、无效参数或日志创建失败时提示保留窗口截图。`--readback` 和首次原版特用的 `--readback-original` 均只读，成功与失败都不输出、不写日志、不等待输入。
- 退出码 0 表示已独立验回，10 并发，11 游戏或版本状态，12 路径，13 权限或占用，14 摘要异常，15 记录或归属，16 空间，17 回读失败，19 其他错误。90 仅用于隔离小样主动退出。

## 构建复核

本次沙箱严格解析返回 WinError 5。实际构建与验收在普通用户主机进程执行，拒绝管理员令牌，未放松严格路径、链接或卷与文件标识检查。使用已安装的 `__TOOLS_VOLUME__\Program Files\Microsoft Visual Studio\2022\Community\SDK\ScopeCppSDK\vc15`，无需安装依赖。构建器只修改子进程环境。工程 Python 3.12 仅用于构建和验收。

以下为以后另行授权的重建示例。使用新编号，先检查现有证据与空间，已有 r01 不得重跑。脚本先核 CP019 与 Task085，再生成配置和文件映射。命令在工程根目录执行。

```powershell
git --no-optional-locks rev-parse HEAD
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task086\build.py small r02
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task086\consolecase.py r02
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task086\build.py release r02
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task086\build.py full r02
```

[构建器](../scripts/task086/build.py) 使用 `/utf-8 /EHsc /W4 /O2 /MT`、`/MACHINE:X64 /SUBSYSTEM:CONSOLE /MANIFEST:EMBED`，显式 `asInvoker`、`uiAccess=false`。每个模式位于独立的 `build-small`、`build-full`、`build-release`，均在 `artifacts/task086/r01/` 内。正式产物留在 `native/`。不要运行。重建时编译时间和绑定值可能改变二进制摘要。

- `OAG_ISOLATED` 只接受全新测试树、实际目录 ID、编译期路径与随机标记。使用模拟清单和模拟进程名。只有 `TEST_SMALL=1` 编入故障注入和小文件映射，全量配置使用冻结 A/T。
- `OAG_PRIVATE` 不包含测试头和故障分支。[PE 检查器](../scripts/task086/pe.py) 直接解析字节，确认两入口均为 AMD64 PE32+ 控制台，直接导入 KERNEL32、ADVAPI32、bcrypt、USER32，无 CLR 和延迟导入。普通用户清单、目标字符串、应用和版本、六件文件名、12 个逐件摘要与两套总摘要均通过。所列测试与开发标记均未命中。无须调用 Git、Python、联网或代理。

## 本轮隔离结果

全尺寸测试从无日志、无恢复目录开始，所有调用的工作目录都在测试程序所在目录以外。共 166.703 秒。两轮重复点击分别只读核验目标。成功窗口均保持到回车，入口与回读进程 PID 不同。

| 顺序 | 入口耗时 | 独立核验 |
|---|---:|---|
| 首次卸载 | 4.235 秒 | 原版 A，未写目标，创建日志，无版本备份目录 |
| 首次安装 | 47.297 秒 | T 6/6，备份 A 6/6 |
| 再次安装 | 8.031 秒 | T 6/6，目标哈希及标识不变 |
| 隐藏测试 T 后卸载 | 27.828 秒 | A 6/6，之后恢复测试 T 的目录名 |
| 再次卸载 | 8.078 秒 | A 6/6，目标哈希及标识不变 |

[用例](../scripts/task086/cases.py) 对每个端点独立计算 SHA-256 和总摘要，备份与首份标识一致，哨兵不变，无遗留暂存，日志结清。全量首次反馈用时 0.047–0.125 秒。小样实测并发、外来混合、缺失与损坏备份、第 3 件交换后进程退出及归属恢复。模拟游戏运行、游戏盘与备份盘分别不足、子进程失败。读回失败时父进程返回 17，不提前写 END。重试不重换文件。直接子模式成功和失败均零输出、无日志变化、无等待。

常规测试用管道保留输出并在提示后才送入回车。额外的 [ConPTY 检查](../scripts/task086/consolecase.py) 在首次尝试中继承了驱动的重定向句柄，捕获超时，见 [最初记录](../reports/task086/r01-ui.jsonl)。仅修正驱动，创建伪控制台子进程时临时清空驱动自身的标准句柄槽并立即恢复。复测看到中文拒绝、日志说明与关闭提示，保持等待后回车退出 12，整棵小样树不变。未在真实资源管理器中双击，未测真实 Steam 状态、路径权限、跨卷写入或物理断电。

## 交接与中断处置

本轮已结清，无需补拷或改名。交付使用 [deliver.py](../scripts/task086/deliver.py) 的 `publish r01`，只允许新建、验证后同卷无覆盖改名。重复发布会被现有记录或目录阻止。无须将工程移走。

若仅复核交付，先读 `reports/task086/r01-publish.jsonl`，确认最后事件、目录标识和九件摘要。以后另获授权时，可从工程根执行只读检查 `.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task086\deliver.py verify r01`。它不调用正式入口。若以前的运行在改名前中断，按 created 的目录 ID 检查暂存树和 staged 清单，未经证实不得移动。若已改名，只复核最终目录，绝不重复改名。出现冲突、任一身份变化或归属不明时停止并保留证据。
