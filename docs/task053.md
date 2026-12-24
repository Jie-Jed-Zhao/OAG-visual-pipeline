# Task053 · 综合候选实机验证

M3-3，阶段 A。只从安装原版 A 直接切换到 [Task052 r2 T53](../artifacts/task052/r2/package/)，不经过 CP015、Task050 或 Task052 首包。安装现场以 [本批次进度](../artifacts/task053/resume.md) 和 [独立回读汇总](../reports/task053/summary.json) 为准。只有部署及独立回读均成功才可启动。阶段 B 另需人工明确授权。

## 人工抽查顺序

1. **先看女鼻。** 正常界面先看列表小头像，再看同一人的大立绘。方便时固定头发，对照 [FF01、10、14 深浅肤色](../artifacts/task052/r2/review/C.png)，留意鼻尖白点、黑斑、缩小时跳位或变形。再看 [FF07 齿笑、FF08 闭眼笑](../artifacts/task052/r2/review/B.png)，确认左上移后与眼口协调。第 5 级及更小 mip 沿用历史数据，实际采样未知。
2. **再看男性长须 MB09。** [纠正后参考](../artifacts/task052/r2/review/E.png)。选须色与背景反差大的组合，在普通尺寸看画面右侧脸颊是否透底、须尖漂浮或压脸遮嘴，原有双尖和下巴轮廓是否保留。
3. **正常游玩顺手看。** [新脸参考](../artifacts/task050/review/A.png)含男 08、10–14 和女 03、05、11–14。优先看两性共用的 13 眼下痣、14 竖瞳，以及 11 窄眼与 12 忧眉。任选新旧发须、肤色、职业装备和战斗小人，遇到剧情角色时留意异常。编号为资源标识，未必对应 UI 顺序。无需穷举、改档或使用运行时工具。

可按“组合与显示尺寸／通过、有条件通过、拒绝、延期或未观察／现象”反馈。反馈与授权恢复分开。退出游戏后如要恢复，请明确指示执行 Task053 阶段 B。

## 恢复与意外中断

游戏退出后在 Windows 主机 PowerShell 先查实际状态。不要在游戏运行时替换文件。

~~~powershell
Set-Location -LiteralPath '__WORK_VOLUME__\OAG-Workspace'
.\.venv\Scripts\python.exe -B scripts/task053_install.py status
~~~

A 已是原版，无需重复恢复。T 是候选，正常验收期间保留。mixed 表示五项都属于已知 A/T 但未完成切换，此时勿启动。仅在需要紧急恢复或明确授权阶段 B 时，对已知 T 或 mixed 执行以下命令。

~~~powershell
.\.venv\Scripts\python.exe -B scripts/task053_install.py restore
~~~

从 Task029 原版备份逐项恢复，使用恢复当时新取的存档快照并另起进程核验。检查 restore-*/readback.json 后才能认定恢复成功。状态未知、游戏仍在运行、备份或伴随文件不符时停止写入。中断先核对现场与最近操作目录的 operation、intent、done 和 readback，勿盲目重跑 deploy 或使用旧任务命令。

[本批恢复清单](../artifacts/task053/recovery.json) · [批次脚本](../scripts/task053_install.py)

## 验收边界

人工已通过 Task052 离线美术，尤其检查 B、C，认可修正 C1 的位置、形状、精细度及肤色适配。MB09 离线通过，六款男脸整体满意。女性无可选胡须的观察仅留作回顾。MF 14/14、FF 14/14、MH 8/27、FH 11/29、MB 7/14，离线累计 54/98，正式 CP015 仍为 42/98。实机结论待人工反馈。
