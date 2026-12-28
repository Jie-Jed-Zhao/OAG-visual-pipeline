# CP020 ｜ M4 私人便携交付与本地冻结

2026-12-28 · 父提交 [CP019](checkpoint-019.md) `6e4481f0d74635638265f34dcdb8cf472c88c1f9` · [冻结证据](../reports/checkpoint020/evidence.json)

选定 **Task087 r01**。原封的 `__WORK_VOLUME__\OAG-Portable` 共五件，4,251,988,529 字节（3.96 GiB）。同机 游戏盘的使用副本已完成实机装卸往返。冻结时实装六件均为原版 A，无活动事务和待替换文件。**A 是本次观察，日后正常安装会改变它。** 仅供私人本地使用，包内含原版内容，勿分享或上传。

## 使用和恢复

在装有本游戏的库根目录放置整个 `OAG-Portable`，与 `steamapps` 并列。两个入口均从自身路径确定唯一库，不依赖启动时的工作目录、开发工程或原机备份。仅支持普通用户、Windows x64、Steam 应用 2026000、构建 22403730、目录 `Our Adventurer Guild`。使用规范的本地短路径，放好后建议再留 2.5 GiB。退出游戏，等更新完成。

- 双击 `Install.exe` 从 A 切换到 T，双击 `Uninstall.exe` 从 T 恢复 A。等到独立回读完成，看到“操作已完成，可以启动游戏”再继续。精确命中所选端点时只核验目标。**同一安装禁止交替使用 Task086 与 Task087。**
- 三件 `.assets` 各配本套同名 `.resS`。安装先核验完整 A.pack 与 T.pack，卸载完整 T 可使用干净同版包和 A.pack。每套 2,125,724,436 字节。原版 A 来自 Task069 的 resources.assets 和 Task029 的其余五件。T 仅取 Task082，含 Task064 女法师 B 网格修正。本次按 CP019 字节身份确认，未重新审核美术。
- `State` 是运行时生成的本地操作历史。已结清的记录可随整包移动。活动记录只在可证明归属的原现场用于恢复。整套切换会逐件替换，过程中勿移动、关窗或启动游戏。遇到其他构建、未知字节、无主混装、缺件、路径或链接异常、占用、更新、空间不足时停止。保留日志与暂存，按原位置的明确提示处理，勿借用异库记录。

## 验收依据

| 阶段 | 证据与结论 |
| --- | --- |
| Task084 | 仅设计，未交付程序。 |
| [Task085 r04](task085.md) | 历史隔离验收通过。小样 35 次调用，全尺寸两轮 A → T → A，覆盖无载荷卸载。 |
| [Task086 r01](task086.md) | 固定路径版本交付完成，依赖本机恢复目录。Human 后续确认实机往返 PASS。两处历史目录保留待审。 |
| [Task087 r01](task087.md) | 发布记录与两份测试摘要一致。两模拟库验证异工作目录启动、中文与空格路径、重复安装、独立 T 无 State 且隐藏 T.pack 时恢复 A、再安装和卸载。另以字符串测试 X、M、R 盘符。小样验证异库中断拒绝和本库恢复。 |
| 后续人工验收 | 2026-12-28 Human 确认安装后美化可见，卸载后原版外观恢复。按 Human 提交的记录，Mira 已独立复核往返。086 和 087 原文中的 NOT_RUN 均指各自发布当时。 |

**本次只读复核**。依次比对历史源码映射（9 + 9 + 10）、单独核对 retire.py 的记录摘要、085 至 087 的依赖报告与发布结果。未导入或执行清理脚本。工作盘五件的名称、大小和 SHA-256 与交付清单一致。包内十二件与保留的 A、T 两套输入均逐件匹配 CP019，两套聚合一致。

游戏盘使用副本按五个同名文件单独核对，允许存在 State。实读清单确认应用、构建与安装名。两份日志均记录退出 0 和不同于入口的独立回读进程。两份完成记录各 21 条，复算摘要链、归档名和本地归属，通过两次各六件的准备、意图、完成顺序检查。安装终点六件 T 的文件身份与卸载起点连续，卸载终点身份与当前六件 A 一致。无 Active.bin 或 `.oag.tmp`。文件证据验证了操作记录和最终字节，画面判断来自 Human。

工作盘原封包与 游戏盘实机副本在**同一台电脑**。未验证第二台电脑、系统重装、其他游戏版本或断电恢复。本次未运行装卸程序、Steam 或游戏，未访问存档。

## HEAD 变化后的复核

在保留的原项目根，用普通用户对仍在原位置且只有五件的 `__WORK_VOLUME__\OAG-Portable` 执行下列命令。先把两份报告摘要与[证据中的 references](../reports/checkpoint020/evidence.json) 比对，相符后运行现有核验器。

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\reports\checkpoint019\evidence.json,.\reports\task087\delivery.json
.\.venv\Scripts\python.exe -B -I -X utf8 .\scripts\task087\verify.py
```

核验器读取 CP019 的文件映射和本地保留的 `reports/task087/delivery.json`。后者不入 Git。它不检查 HEAD，不需要运行 EXE。使用过的副本不得套用原封目录检查，也不要删除 State 来迁就检查。旧构建、测试和发布工具仍要求 CP019，保留原有保护，不重放旧流程。

**移位后的简易比对**。以后可在项目根对已移位的完整文件夹逐件比较。以下命令只读指定的五件，缺件或不符即停。它不检查额外项、链接或内部结构。

```powershell
$folder = Read-Host '输入保留的 OAG-Portable 文件夹路径'
$proof = Get-Content -LiteralPath .\reports\checkpoint020\evidence.json -Encoding UTF8 -Raw | ConvertFrom-Json
$files = @($proof.release.files.PSObject.Properties)
if ($files.Count -ne 5) { throw '清单不完整' }
foreach ($entry in $files) {
    $file = Get-Item -LiteralPath (Join-Path $folder $entry.Name) -ErrorAction Stop
    $hash = Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256 -ErrorAction Stop
    if ($file.Length -ne $entry.Value.bytes -or $hash.Hash -ne $entry.Value.sha256) {
        throw $entry.Name
    }
}
'五件大小和 SHA-256 匹配'
```

## 维护交接

1. 保留原封五件、使用副本及 State、Task087 全部本地证据、Task086 的 `__WORK_VOLUME__\OAG-Private` 和 `__WORK_VOLUME__\OAG-Recovery`。保留 085 至 087 原始报告。087 小样 Library1 的异库中断和 085 小样的残损日志是故意留下的测试现场，均与实机状态分开，勿续跑。
2. 用户恢复用 A.pack。生产回退依赖 [CP019](checkpoint-019.md) 所列 A 源、076/081/082 完整生产包、两级 undo、白名单、美术源稿、选稿决策、人工验收与历史恢复证据。保护这些材料及必要的构建输入。仅靠 Git 无法重建。
3. 保留项目 Python 3.12 环境与依赖记录、Visual Studio 2022 的 ScopeCppSDK vc15（cl 19.12.25835、link 14.12.25835）、x64 SDK/CRT 和历史编译命令。源码、三份原工单与摘要入库，载荷、二进制及运行记录留本地。资产分类、归档核验与清理交后续维护另行处理。

**一条复盘**。“双击”只规定了用户动作。用户后来明确未来电脑、盘符变化和旧工程缺席后，验收增加了从另一个库定位游戏、用无历史副本恢复完整 T 的要求。更大范围的复盘单独开展。
