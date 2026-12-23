# Task049 · 综合部署与人工实机复验

M3-3。正式基线 CP014，HEAD d4f1e1cb1da41654f8229f5dd9f4bde62f3751f4。阶段 A 仅把原版 A 换成 [Task048 r2 完整包 T](../artifacts/task048/r2/package/)。实际状态以 [批次记录](../artifacts/task049/resume.md) 和独立回读为准。阶段 B 尚未执行，需要人工另行明确指示。

## 人工复验卡

建议用现有角色的「改换形象」预览，先看平常使用的 UI 大小。可取消试换，不必为复验保存。编号为资源编号，界面顺序请以图认形。可用角色、发型或战斗姿态没遇到就记“未观察”。

1. **先找尖齿笑。** 对照 [五官图右栏](../artifacts/task048/r2/review/A.png)，男女分别试 F07，看挑衅感、牙齿与小人表情。男 F04 冷淡、F09 斜眉撇嘴，女 F04 克制，和已通过的女 F09 比较。看眼神是否仍有区分，缩小后牙线是否糊成一条。
2. **固定露额男发和同一张脸试须。** [B07 尖下巴、B08 蓬松短须](../artifacts/task048/r2/review/C.png)换深浅色看画面右侧脸颊、鬓角和下颌。再试 [最右列的旧 B09 长须](../artifacts/task048/r2/contact.png)。请先判断正常比例能否看到透底、是否影响观感，再决定保留或修正。F07 顺带试 [B03 下垂须和 B04 上卷须](../artifacts/task048/r2/review/D.png)，仅观察上唇。历史现场 B03 曾对应 4/15，B04 的 5/15 为推断。
3. **穿插混搭。** [总览](../artifacts/task047/v2/review/01.png)用来认发型。看男 H05 上扬短发、女 H21 有意遮一眼、H35 翘发和 H44 红结。白发应保留冷紫高光。能见到女性 H05 再比共享战斗发色，未适配女性静态图不计新作品。
4. **正常游玩抽查。** 任选盾卫、盗贼、弓手、法师，看男女头颈与衣领、武器、列表头像和小人是否协调。遇到攻击、受击或施法时留意闪烁、错层、丢件。[混搭示例](../artifacts/task048/r2/review/E.png)与[战斗表情](../artifacts/task048/r2/review/B.png)均为离线参考。

反馈可写成“角色或组合／通过、拒绝、有条件通过、延期、未观察／现象”。优先说明 B09 是否值得修。异常时可附带选择序号的截图。反馈和恢复是两个独立决定。

## 恢复与中断

先退出游戏。在 Windows 主机 PowerShell 进入工作区，先只读核对。沙箱可能不能完整枚举进程，不要跳过进程检查。

```powershell
Set-Location -LiteralPath '__WORK_VOLUME__\OAG-Workspace'
.\.venv\Scripts\python.exe -B scripts/task049_install.py status
```

确认要紧急恢复或明确授权阶段 B 后才运行以下命令。当前正常验收期间请勿执行。

```powershell
.\.venv\Scripts\python.exe -B scripts/task049_install.py restore
```

仅接受每项均属于 A/T 的已知状态，包括部分替换。用 Task029 原版备份恢复 A，另起进程回读。恢复前重新取当时存档快照，保留游玩产生的变化。出现未知哈希、进程活动或缺少备份时停写，勿盲目重跑 deploy。中断先检查实际状态和最近操作目录的 intent、done、readback。不要使用旧部署命令或离线逆差分恢复安装。

[恢复清单](../artifacts/task049/recovery.json) · [操作脚本](../scripts/task049_install.py) · [阶段 A 汇总](../reports/task049/summary.json)

## 人工决策

本轮工单确认 Task048 的 MF04、MF07、MF09、FF04、FF07、MB07、MB08 全部通过离线审阅。原有 FF09 和九款发型继续通过。Task047 首包内部保留 14/17，人工首过 10/17，返工通过 7/7，最终离线 17/17。98 个静态性别槽中 CP014 包含 25，累计生产 42，剩余 56。MB03、MB04 保留，MB09 决策延期。本次无美术改动、无付费调用、无新检查点。
