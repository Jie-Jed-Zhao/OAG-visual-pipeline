# Task087 · Windows x64 私人便携包

**PORTABLE_READY** · r01 · `__WORK_VOLUME__\OAG-Portable\` · 5 件 · 4,251,988,529 字节（3.96 GiB）。真实安装 **NOT_RUN**。只做了隔离验收，待 Human 与 Mira 审阅。Task086 实机往返通过来自 Human 陈述。保留原交付作为后备，禁止在同一安装上交替使用两版。

## 交付与复核

[交付清单](../reports/task087/delivery.json) 记录五件大小、SHA-256、文件和目录 ID、两套聚合身份、脚本摘要及测试报告摘要。其 SHA-256 为 `b21398dcc583db608db7aff5ba79ae5db085b07cfe8f51e6cd9dc3ead612f68c`。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| Install.exe | 267776 | `dab07f71c5990da6862ff713953026376504af71feb18d46f4e69551e9cb08fb` |
| Uninstall.exe | 267776 | `76542f39c01485893d012613a77766e65c3ff1028ab34f9fb2953aeaa4029849` |
| A.pack | 2125725460 | `b2ea3dd3c6b5b7b1fc7fd702d1b8fcbe9b7b584e26bd65c37dadc12d233a99d1` |
| T.pack | 2125725460 | `6eaa17fd7a8cdc3edc30a8a28d32fe723781218f39e91d7b4bb8fdd140ec3dc9` |
| README-ZH.txt | 2057 | `6412e213d33ee362275ebc78ce2d129763147fd9207aef12acbcf4e523aa57e5` |

在项目根用普通用户运行下列只读命令。本次两项均通过。仅适用于交付原位、尚未运行的五件目录。`verify.py` 使用标准库，不执行 EXE，不读 Git HEAD。后续提交后仍可比对清单与 CP019，检查目录无多余项、五件整文件及包内十二件内容。移动或生成 State 后不要为复核而删除证据。

```powershell
Get-FileHash -LiteralPath .\reports\task087\delivery.json -Algorithm SHA256
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task087\verify.py
```

## 来源与数据格式

构建时 HEAD 为 `6e4481f0d74635638265f34dcdb8cf472c88c1f9`。[CP019 证据](../reports/checkpoint019/evidence.json) SHA-256 为 `acf6d19e46bcf5e843850d64bfea888854a0e52946c6352f06f86d2eda57ed52`。构建、暂存及发布均重新核对输入。每套 2,125,724,436 字节，按文件名排序的紧凑 JSON 映射 `{文件名:小写 SHA-256}` 编码为 ASCII 后再算 SHA-256。

- A 取 `artifacts/task069/original/resources.assets` 和 `artifacts/task029/installation/original/` 中其余五件，聚合为 `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c`。
- T 仅取 `artifacts/task082/package/` 完整六件，聚合为 `2f10ec67103266f8c3bd6ac2093641a951f3d9834fdf629a3f7458d603854d0e`。逐字节保留含女法师 B 网格的 T。未重做 M3 美术审计。
- [全尺寸记录](../reports/task087/r01-full.jsonl) 的 `start`、`inputs`、`compiled-map` 含新旧源码摘要、十二件输入哈希、尺寸和编译清单摘要。交付说明由 [README-ZH.txt](../scripts/task087/README-ZH.txt) 转为 UTF-8 BOM 和 CRLF。
- 选择不压缩的 `OAGPACK1`，便于流式复查。前 1024 字节是 ASCII，首行为 `OAGPACK1 A <聚合摘要>` 或 `OAGPACK1 T <聚合摘要>`。其后每行以单个空格分隔文件名、十进制长度、SHA-256，七行均以 LF 结束，余下头部补零。正文依次为 `resources.assets`、`sharedassets1.assets`、`sharedassets2.assets`，每件后紧跟同名 `.resS`，无尾部。入口以编译进程序的清单限定名称、偏移、长度和哈希。

## 隔离验收

已先检查 [定位逻辑](../scripts/task087/layout.hpp)，仅从自身完整路径向上确定库根。`OAG-Portable` 与 `steamapps` 必须并列。没有路径参数、库扫描或旧路径回退。执行前核对新建的 `artifacts/task087/r01/{small,full}` 下两个库的父链、真实路径、链接、文件与目录 ID 以及程序哈希。模拟游戏主程序是不可执行的占位文件。实测入口均从各库的 `无关 目录` 启动。

| 全尺寸场景 | 结果 | 主进程 / 独立回读 PID |
| --- | --- | --- |
| Library1，A → T | 六件匹配 T | 30348 / 27496 |
| Library1，重复安装 | T，哈希、文件 ID 和时间戳不变 | 29816 / 25520 |
| 第二 库，独立 T 副本，全新包无 State，仅隐藏 T.pack | 六件恢复 A，无需原安装记录或备份 | 27112 / 9648 |
| 第二 库，放回 T.pack，A → T | 六件匹配 T | 30508 / 21780 |
| 第二 库，T → A | 六件匹配 A | 27084 / 7332 |

五次均退出 0，确认中文结果等待回车、静默独立回读及外部 Python 重新计算六件 SHA-256。每次检查另一库目录树、文件 ID、尺寸、时间戳、小文件内容和两库哨兵，另行核对两库大文件端点和五件包哈希。未见跨库变化。全尺寸测试结束时两个库均无活动日志或暂存文件。

[小样记录](../reports/task087/r01-small.jsonl) 还覆盖了放错位置（12）、错误构建（11）、装卸缺 A（12）、安装前损坏 A 或 T（14）、无主混装（15）和未知内容（14）。拒绝时六件哈希及身份不变。已完成历史复制后仍可安装且旧记录保留，移走历史后可卸载。第三次替换后、写 DONE 前强制退出（90）。把活动记录、同样的混合内容和三件暂存复制到另一库后，卸载拒绝（15）且证据未改。原库按本地记录恢复到 A。小样 Library1 故意保留该外来中断现场，不得继续运行。

两入口为 AMD64 PE32+ 原生控制台程序，`asInvoker`、无 CLR，只导入 kernel32、bcrypt、user32 和 advapi32。已比对 dumpbin 与 PE 读取结果，核查内嵌路径片段、版本、14 个摘要及 ASCII/UTF-16 盘符和开发路径，未发现固定主机路径或小样故障开关。共用定位器对 `X:\` 和带中文空格的 `M:\Games\本地 库\`、`R:\Games\本地 库\` 做纯字符串测试，另拒绝四个异常输入。两个真实测试目录均在 工作盘。未在其他物理盘或电脑运行。

## 运行边界和恢复

- 仅支持 Windows x64 普通用户、本地规范盘符路径、Steam 2026000、build 22403730 和 `Our Adventurer Guild`。保留传统 MAX_PATH 限制，拒绝链接、身份异常和超长路径。复用 Task085 的 `io.hpp`、`steam.hpp` 和 Task086 的 `feedback.hpp`。校验清单内安装名、当前及目标版本、更新状态、下载和暂存、游戏进程、主程序存在及身份、六件内容和独占访问。目标路径互斥锁在创建日志前获取。
- 按六件哈希判断 A 或 T。已达目标时独立回读，无需替换。安装检查完整 A 和 T，卸载只需完整 A。每次完整切换须有额外 2,192,833,300 字节可用（六件加 64 MiB），建议放好后再留 2.5 GiB。替换前复查余量。新建同卷 `.oag.tmp`，全部核验后才按序替换。仅允许替换已核实的六个目标，遇到未知内容、缺件、无法解释的临时文件或身份变化即停。
- `State\Logs` 以独占新建方式留存进度。`State\Active.bin` 按行串联摘要，绑定版本、两套摘要、数据目录、工具目录、State 目录和日志自身的卷与文件 ID。由 BASE、BEGIN、READY、INTENT、DONE 等记录限定次序，逐件检查文件 ID、大小、时间和内容。路径从当前程序计算。独立回读成功后 END，按不覆盖方式归档到 `Done-<摘要>.bin`。完成历史不提供修复权限。
- 意外关闭时先停用游戏，不移动包。检查原库日志、Active、六件和暂存状态。若确认属于原库的中断替换，保留 A.pack 并在原位置用 Uninstall 恢复 A。若归属、日志完整性或文件不明，保存窗口和现场，停止并反馈。禁止删暂存、手补日志、强制重放或借其他库的记录恢复。

## 构建与发布记录

使用项目现有 Python 和 `__TOOLS_VOLUME__\Program Files\Microsoft Visual Studio\2022\Community\SDK\ScopeCppSDK\vc15`。在项目根按以下顺序构建，示例使用全新编号，**本轮 r01 已完成，不重跑**。构建脚本固定 CP019、原有 085/086 证据和输入，只适合该基线。后续复核直接用上面的只读命令。沙箱内严格解析路径曾返回 WinError 5，本轮使用非管理员主机进程，未提升系统权限。

```powershell
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task087\build.py small r02
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task087\build.py full r02
```

先核对小样 PASS 再运行 full。两入口共用 `main.cpp`，`OAG_INSTALL=1/0` 选择动作，`/utf-8 /EHsc /W4 /O2 /MT`、`/MACHINE:X64 /SUBSYSTEM:CONSOLE`，仅 small 定义 `OAG_SMALL`。完整编译参数见各报告的 command。隔离运行与独立检查由 [cases.py](../scripts/task087/cases.py) 完成。

r01 的 `deliver.py stage r01` 核对两份 PASS、源码、输入、PE、库归属和无活动事务后，把第一库实测五件同卷移到 `artifacts\task087\r01\ready\OAG-Portable`，未带入 State。[暂存记录](../reports/task087/r01-stage.jsonl) 末项 STAGED_ONLY 是中间状态。`deliver.py publish r01` 先检查目标不存在，再按 [发布记录](../reports/task087/r01-publish.jsonl) 同卷改名到 `__WORK_VOLUME__\OAG-Portable.task087-r01`，复核后无覆盖改名到 `__WORK_VOLUME__\OAG-Portable`。两次均重新打开五件并验证。最终重验 CP019 输入，未从交付位置执行任何程序。

发布及独立复核后，[清理记录](../reports/task087/r01-retire.jsonl) 逐项记录已验身份和 SHA-256 的 14 个临时副本，仅移除了全尺寸两库的十二件目标和第二库的两件 pack，共 8,502,899,792 字节。保留测试日志、完成事务、编译结果、小样与输入。全尺寸现场已结束，不可作为可运行库。

## 断点复核与人工交接

1. 在项目根执行 `Get-ChildItem -LiteralPath .\reports\task087 -Filter 'r01-*.jsonl' | ForEach-Object { $_.Name; Get-Content -LiteralPath $_.FullName -Encoding UTF8 -Tail 1 }`。对照 `artifacts\task087\r01\owner.json`、报告的 contained、State 日志和 Active。先辨别正在运行、已完成、未知或小样保留的故障，禁止直接重跑 r01。
2. 若构建受阻，先检查对应阶段的 STOP、同卷空间和活动事务。只在上阶段 PASS 且下一阶段目录和报告均未创建时启动下一阶段。部分写入时逐项核对已写文件和事务归属，保留现场，禁止重做整套副本。
3. 若发布中断，检查 `r01-stage.json` 的目录 ID、五件 ID 与哈希，对照 `r01-publish.jsonl` 的 renamed、reopened，定位项目暂存、外部临时或最终目录。已完成的移动不得重放。仅当完整暂存已验证、发布从未开始且两个外部名称均空闲，才能执行原 publish 步骤。中途改名后先复核唯一属主和五件，只能从缺失的核验或下一次无覆盖改名继续。遇到冲突或不明状态即停。已交付则仅只读复核。本轮只需第 1 节的复核命令。
4. **待 Human 与 Mira 审阅**。批准后由 Human 在另一台 Windows x64 电脑或不同实际盘符的同构建原版库，将整个目录放到 `steamapps` 旁，按说明双击安装并等待独立核验成功，再卸载并核对恢复。未测试真实 Steam 环境、跨机与实际换盘、资源管理器双击、真实断电或磁盘耗尽。未启动 Steam 或游戏，未改动真实库、存档、旧交付或 Git 历史。含原版游戏内容，仅限私人本地使用。
