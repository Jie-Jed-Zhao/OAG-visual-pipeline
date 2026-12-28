# Task085 ｜ x64 双入口隔离验收

**ISOLATED_PASS · r04**　小样与全尺寸配置使用相同的九份源码。两轮全量 A → T → A 结束，最终为模拟原版 A，已结清。当前不需要运行任何入口。

本票只做隔离构建与测试。所有路径均相对 `__WORK_VOLUME__\OAG-Workspace`。**不要移动、分发或用于实装。** 两个测试配置都只识别各自编译时绑定的夹具。没有真实安装配置，没有可传入的目标参数。

## 复核入口

- [源码与构建器](../scripts/task085/run.py) · [全尺寸记录](../reports/task085/r04-full.jsonl) · [故障记录](../reports/task085/r04-small.jsonl)。JSONL 依事件顺序落盘。`start` 记源码摘要，`command` 记完整命令行、退出码及输出尾部，`binary` 记相对路径、SHA-256、架构与直接导入。
- 工作双入口位于 `artifacts/task085/r04/全量 测试/工具 包/{Install.exe,Uninstall.exe}`。同级 `T/` 是唯一全量测试载荷。测试根还包含 `steamapps/`、`recovery/{A/,journal.bin}`、`logs/`、`binding.txt` 与无关工作目录。生成的头文件和中间产物在 `artifacts/task085/r04/build-full/`。
- `artifacts/task085/r04/小样 测试/` 是专门制造故障的证据树。最后人为截去日志的最后一个字节，保留 3T+3A、未消耗暂存和拒绝现场。此树禁止续跑。r03 小样也以同类故障结束。
- 原有 `AGENTS.md` 修改及其他工单的未跟踪内容均保留。项目查询只用 `git --no-optional-locks`。本票未提交。私有构建目录有自己的忽略文件。

## 输入和工具链

HEAD 为 CP019 `6e4481f0d74635638265f34dcdb8cf472c88c1f9`。依据 [冻结说明](checkpoint-019.md) 和 [evidence.json](../reports/checkpoint019/evidence.json) 的 `verified.packages`。复用已完成的美术核验，完整 T 保留 Task064 女法师 B `R:3001` 网格。无美术重建、历史安装工具调用或存档访问。

| 集合 | 唯一输入 | 整套 SHA-256 |
|---|---|---|
| A | `artifacts/task069/original/resources.assets` 与 `artifacts/task029/installation/original/` 其余五件 | `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c` |
| T | `artifacts/task082/package/` | `2f10ec67103266f8c3bd6ac2093641a951f3d9834fdf629a3f7458d603854d0e` |

每套 2,125,724,436 字节。六个文件名排序后，取小写 SHA-256 映射的紧凑 JSON，再取 SHA-256。两套逐件均异。构建前检查 12 个文件 ID 互异、无重解析点和硬链接、路径严格解析、读前读后标识稳定。绑定清单由实读并验证过的映射生成。更换立绘时重审新生产包和输入常量，重新生成清单和入口。算法无需了解 Unity 资源结构。跨版本迁移未实现。

本机默认 MSVC 14.40 目录缺少完整桌面头文件和配套库。使用 Visual Studio 已安装的 `__TOOLS_VOLUME__\Program Files\Microsoft Visual Studio\2022\Community\SDK\ScopeCppSDK\vc15`，其中 cl 19.12.25835、link 14.12.25835。验证了 VC 标准库头、SDK 的 Windows.h、bcrypt.h、UCRT 头、x64 CRT 和 Win32 库。[探针](../scripts/task085/probe.cpp) 实际编译、链接、运行、打开并关闭 SHA-256 服务。r01 人工探针通过。r02 构建器在读取大写环境键前失败，详见 [失败记录](../reports/task085/r02-probe.jsonl)。修正为进程局部 `SYSTEMROOT` 后 [r03 探针](../reports/task085/r03-probe.jsonl) 通过。r04 两种配置均重新跑探针。

## 隔离构建方法

在本机普通用户 PowerShell、原项目根目录执行。需要已有工具链和项目 Python 3.12，仅构建和测试使用。本次沙箱对 `Path.resolve(strict=True)` 和 `GetFinalPathNameByHandleW` 均返回 WinError 5。实际测试在非管理员主机进程通过，脚本拒绝管理员令牌，保留严格检查。若无法严格解析，停止，勿改用宽松解析。

以下是另行授权重建时的命令示例。r05 必须是未使用的新编号，运行全量前先核对空间与上一轮现场。本票已经保留一棵全尺寸树，勿直接重复生成。

```powershell
git --no-optional-locks rev-parse HEAD
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task085\run.py small r05
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task085\run.py full r05
```

每次先检查编译组件、运行探针，再创建新夹具。`/MT /O2 /EHsc /utf-8` 静态链接 CRT，`/MACHINE:X64 /MANIFEST:EMBED`。同一 [main.cpp](../scripts/task085/main.cpp) 以 `OAG_INSTALL=1/0` 分别构建。完整参数见对应报告的 `command`。测试树 ID、随机标记和构建时间会影响二进制摘要。

## 运行与恢复约束

- [fixture.hpp](../scripts/task085/fixture.hpp) 只允许固定绝对路径、目录 ID、入口路径和标记同时一致。应用数据、清单和模拟主程序全部位于该树。T 相对入口解析。全尺寸构建在预处理阶段剔除小样故障标记逻辑。以后若获准实装，须独立提供目标配置及交互方式，不能把测试配置带入。
- [steam.hpp](../scripts/task085/steam.hpp) 校验 AppState 顶层应用、安装名、构建、更新和暂存，进程枚举只匹配测试名。`io.hpp` 按句柄核对路径、卷、ID、链接数、大小、写入时间和 SHA-256。父目录持有禁止删除共享的句柄。按目标互斥，预检独占访问，逐卷计算需求，预留 64 MiB。权限错误和陌生暂存均停。
- 首次只接受全 A，先核 T，独立新建 A 备份，复制、刷盘、回读全套后才写 BASE。已有备份绝不覆盖。备份缺件、ID 或摘要不符、没有配套日志均拒绝。卸载仅依赖卸载入口及其测试绑定、当前目标、记录和 A 备份。无需载荷、Git、工程源文件、Python 或历史 undo。
- [journal.hpp](../scripts/task085/journal.hpp) 用顺序记录和 SHA-256 链检测损坏，绑定版本、位置、目录身份、完整两套摘要、初始与备份逐件标识。日志用于检测意外破坏，不提供对本机恶意伪造的认证。每条写完均 `FlushFileBuffers`。先同卷独立暂存全部待换件并回读，逐件 INTENT → 替换 → 校验 → DONE。整套有中间状态。正常完成必须由新进程复核六件、备份、标识、清单、暂存，再记 END。
- 重启先重放只读证据，核实连续前缀、逐件摘要和原始或暂存 ID。仅有最后意图而目标已承接对应暂存时可补 DONE。部分安装禁止重装，显式卸载可恢复受证明的已换件。部分卸载可继续。取消只释放本轮已验明的暂存。如果中断发生在暂存文件写完前、完成 READY 记录前、初次备份未结清或日志残损，可能需要停机人工核查。未知状态不猜测归属。人工 Steam 验证或重装仅作为将来真实场景的最后手段。
- 退出码 0 表示成功或核实端点，10 并发，11 游戏或 Steam 条件，12 路径与绑定，13 访问或锁，14 摘要，15 归属，16 空间，17 独立回读，19 未预期异常。仅小样用 90 表示主动进程退出。常规结果写入测试树 `logs/`。绑定失效时不向不可信目录写日志。故障退出保留此前已刷盘的日志。

## 小样验收

[故障驱动](../scripts/task085/faults.py) 以独立小文件运行，每件约 16 KiB。r04 共 35 次入口调用，含 6 次 `ExitProcess(90)`，无跳过。测试进程从无关工作目录启动。模拟运行中游戏和空间不足，修改模拟清单代表更新与版本变化。所有文件操作、锁、目录联接、硬链接、并发进程及意外退出均在隔离树实际执行。

| 情形 | 已观察结果 |
|---|---|
| 错误或缺少绑定、越界参数、挪动入口、硬链接、目录联接 | 12，目标未写 |
| 不完整备份、外来混装、未知或缺件、坏 T、坏备份 | 12、14 或 15，拒绝且目标哈希和标识不变 |
| 游戏运行、更新、构建不匹配、低空间、独占锁 | 分别为 11、11、11、16、13，目标未写 |
| 重叠启动、重复安装与卸载 | 第二进程 10，首进程完成。重复操作仅核实，备份标识和哈希稳定 |
| 第 2 件暂存就绪后退出 | A 未换，重启核实已有暂存后成功到 T |
| 双向第 3 件替换后退出 | 保留 3T+3A。拒绝重放安装，显式卸载或继续卸载均到 A |
| 双向末件替换后、DONE 前退出 | 重新启动同方向入口补证，目标 ID 未变 |
| 中途退出再截短日志 | 卸载拒绝，目标、备份和破损日志均保持，未做自动修复 |

## 全量验收

[独立验证代码](../scripts/task085/full.py) 从测试树内的 `无关 目录` 启动入口，每次退出后独立重读目标和备份，核六件 SHA-256、整套摘要、文件身份、暂存和两处哨兵。四次退出码均为 0，四次备份六件、ID 和时间戳相同，无残留暂存。第二次卸载前只将测试载荷目录从 `T` 改名为 `隐藏`，验毕核对目录和文件身份后复原。原始工程 A、T 在结束时再次通过 12 件核验。

| 动作 | 入口 PID → 回读 PID | 目标 | 入口耗时 | 工作盘可用空间最大采样降幅 |
|---|---|---|---:|---:|
| 首次安装 | 30076 → 13448 | T 6/6 | 37.219 秒 | 3.960 GiB |
| 首次卸载 | 23904 → 5664 | A 6/6 | 20.890 秒 | 2.011 GiB |
| 再次安装 | 14604 → 11224 | T 6/6 | 25.703 秒 | 1.980 GiB |
| 无载荷卸载 | 21152 → 29868 | A 6/6 | 22.109 秒 | 1.980 GiB |

全量流程 157.078 秒，小样 14.719 秒。耗时包含各自的构建、准备与检查。上表按每个入口启动时的可用空间计算，间隔约 0.3 秒，受同盘其他活动和采样影响。全量树含模拟游戏、T 和备份三套，结束时文件正文合计约 5.94 GiB，另有程序及日志。交换期最多再加一套 1.98 GiB。未来若已有游戏文件，规划新增常驻为 T 与备份两套，共 3.96 GiB，另留程序、日志及空间余量。

全量 `journal.bin` 独立复算 81 条链式摘要通过，含一条 BASE、四次 BEGIN/END，以及各 24 条 READY、INTENT、DONE。末行 END A。复核两份报告中源码摘要与当前源码一致，两套双入口和两个探针均与记录一致。全量双入口均为 x64，仅直接导入 KERNEL32.dll 和 bcrypt.dll。

| 证据 | SHA-256 |
|---|---|
| 全量 Install.exe | `fff680b90dab5daf45cbb20de5e4ef190b2bbfb42a7859e27b859b7f1081a149` |
| 全量 Uninstall.exe | `5086f85abb3cabd4fdeb6394dd3fb91c831623049c99703b0139c0b19041597d` |
| 全量 journal.bin | `24d2ccbe10049bf424ebfd875284c031438a4b3e562fb397f37d2a5506ad6e82` |
| r04-full.jsonl | `2374e3b9b2f5520acce64bf978a4fdde672f840eab6e7b67605440ec7da0d53d` |
| r04-small.jsonl | `1be7cfd657066cf750caf01b3ccb832c0557d4e2d2be73e889101b0f2a0dcc8a` |

## 接续与未测边界

若工作中断，先按下列顺序查看报告、运行标识、日志末尾和暂存。只对已核实属于本轮的全量树使用以下命令。读取报告时如有 STOP、缺行或未见 PASS，不能宣称验收通过。

```powershell
$tree = 'artifacts\task085\r04\全量 测试'
Get-Content -LiteralPath 'reports\task085\r04-full.jsonl' -Encoding UTF8 -Tail 6
Get-Content -LiteralPath 'artifacts\task085\r04\owner.json' -Encoding UTF8
Get-Content -LiteralPath "$tree\recovery\journal.bin" -Encoding ASCII -Tail 22
Get-ChildItem -LiteralPath "$tree\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data" -Force -Filter '*.tmp'
Get-FileHash -LiteralPath "$tree\工具 包\Install.exe","$tree\工具 包\Uninstall.exe","$tree\recovery\journal.bin"
```

1. 先比对构建物和记录。对已结清的全量端点，另行获准时可用 `& "$tree\工具 包\Uninstall.exe" --readback` 只读复核，随后查看 `$LASTEXITCODE`。此模式无替换、无日志补写。0 只说明完整端点与记录相符，具体方向仍读 END。
2. 若中断在末件之后，先查意图、暂存及实际身份。证据齐全后才可由对应入口重新核验并补记。中间状态不得直接重放安装。仅在证明确属该次操作并获准后，使用同树卸载入口返回 A。程序会再次检查归属，未知文件、残缺记录、不可确认的暂存或备份冲突须保留现场。不得手改日志、丢弃未知文件或重置测试树。
3. 本轮没有待继续的全量操作。小样残缺日志属于预期终态，禁止在其上恢复。尚未验证真实 Steam、游戏目录读写权限、跨卷实际占用、游戏运行、双击窗口体验或物理断电。没有访问真实安装、存档、交付或恢复目录。仅由 Human 决定下一票私人打包，之后才是人工实装验收与 CP020。
