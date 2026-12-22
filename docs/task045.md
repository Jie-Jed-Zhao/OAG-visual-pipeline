# Task045 · Archer v2 与 Mage v1 联合候选

[人工实机复验卡](task045-card.md) · [五文件身份和核验摘要](../reports/task045/summary.json) · [恢复清单](../artifacts/task045/installation/recovery.json)

任务依据为 M3 / CP013（3abb11f）。Human 与 Mira 对两份单独候选的离线认可来自本次工单。保留旧报告出具时的状态。联合候选仍需现场验收，未启动游戏。未生产新美术、未调用生成服务，费用 0 USD。

## 三种状态与恢复

**当前安装为 C，已保留，等待 Human 实机验收。** 2026-12-22 00:34:08 UTC 独立回读 __GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data，五项 SHA-256 均与 C 一致，伴随文件及原版备份通过复核，存档摘要未变。实际替换 5 次，无异常或现场回退。未创建 Checkpoint 或推送。

| 状态 | 来源 | resources.assets.resS 的 SHA-256 前缀 |
|---|---|---|
| A 原版 | artifacts/task029/installation/original | eff175045c53 |
| B CP013 | artifacts/task040/package | 485cb398708a |
| C Task045 | [独立五文件包](../artifacts/task045/package/) | 18d2077d2f4c |

以摘要中的完整五项 SHA-256 判断状态。B 和 C 其余四项相同。A 与 C 五项全部不同。实际部署从 A 到 C。C 的逆差分仅用于离线还原 B，现场恢复使用 A 的备份。

**需要撤回时**，退出游戏后从项目根目录的普通 Windows PowerShell 运行下列命令，等待 Verified A。恢复入口独立于候选、审阅图与构建记录。

```powershell
.\.venv\Scripts\python.exe -B scripts\task045_install.py restore
```

该命令仅接受 A、C 或逐文件属于 A/C 的中断状态。完整 B、未知版本、伴随文件异常、备份校验失败、游戏运行或进程枚举不完整都会阻止写入。遇异常先保持游戏关闭，保留报错与 installation 日志。不要用旧工单恢复命令或手动覆盖。已知状态可在排除占用后重跑恢复。断电、磁盘故障和游戏中途启动仍有风险。

## 构建和离线回归

- [构建记录](../artifacts/task045/build.json) 核验 CP013、两个源包、构建与审计身份、历史图和相关证据。按 8 字节比较完整资源流，并逐地址与各自逆差分核对，验证 BC3 颜色半块、纹理归属及 mip 0–4。Archer 12 张纹理 58,899 块，Mage 7 张 52,120 块，共用 R:246、248、249、252、253，地址交集为空。合计 111,019 块，联合流与 Task044 模拟值一致。
- [独立重载](../artifacts/task045/audit.json) 复算联合流地址并按包旁逆差分还原 B 五项哈希。检查 2,052 个 Sprite，81 项变化逐一匹配各自候选，含弓手 R:3120 与 40 个战斗件、法师 R:3001 与 39 个战斗件。其余 1,971 项不变，全部透明通道一致，120 项通用保护指纹匹配。相对 B 未改序列化文件、图集布局、引用、骨架或武器。覆盖共享纹理与历史检查集，未遍历全部游戏行为。
- [装配记录](../artifacts/task045/frames.json) 分别加载源包和 C，比对佩雷格林立绘及六姿态、两名 Mage 各自立绘及五姿态，像素摘要与战斗渲染顺序、染色角色一致。盾卫 H01/F03/B02、盗贼 H03/F06 为旧参考组合，各自静态与 B 一致。未重跑这两个职业的全部动画。现场按复验卡使用真实队员。
- 沿用 Task042 的身份绑定、独立目录、清单独占发布、日志故障隔离和 Windows ReplaceFileW。12 项合成测试通过。全尺寸新副本第三项替换后注入中断，回到 A，再完整 A → C → A。两轮共 16 次替换校验通过。部署复查证据摘要、安装、备份、进程与 resources.assets。沿用 Task029 的五文件交换函数，日志模式名保留 deploy29 / restore29，按目标路径区分演练和实际安装。替换异常触发原版回退，恢复异常保留 Python 异常链。

## 专项证据与待验判断

[存档与武器引用](../artifacts/task045/roster.json) · [法杖显隐对照](../artifacts/task044/v1/plates/08-staff.png) · [头颈对照](../artifacts/task044/v1/plates/10-neck.png)

1. 艾莉安娜与伊拉拉的 EquippedWeapon 均为空。女性 Mage S1:44428 静态晶球属于 R:3001。战斗根 S1:3799 下 Idle、Casting1、HostileCasting、Strike、Hit 各有 WeaponSlot/StandardStaff，五个渲染器共用 S1:1677 素木杆。挂点存在不能证明空栏时一定可见。
2. 奥拉的 Staff_01（S2:8960）指向 S2:1644 ApprenticeStaffPart1，内莉娜的 Staff_04（R:19847）指向 R:3158 Staff03Part1。两者均有指向 R:20989 MagicMissile 的引用。后者是 MonoBehaviour，不能凭名称认定为晶球贴图或具体特效。装备可能替换默认杖，技能可能另有瞬时表现，均须同角色实测。未改杖身、挂点或特效。
3. 敌对施法与受击的头颈疑点在原版和 B 的离线变换下同样存在。C 沿用已认可姿态，未采样运行时动画。弓手旧肢体和动作结构保留，AttackAlt 两段默认弓按同名槽推断，实机替换尚待确认。优先记录新出现的漂移、断层、穿插与远景闪烁，再判断是否需要独立修复。

## 本地入口

scripts/task045_build.py、task045_audit.py、task045_frames.py 和 task045_roster.py 分别负责一次性构建、独立审计、装配和只读采样。task045_install.py 固定本次已验证的三个证据摘要及目标身份。prepare、deploy 仅用于本次执行，后续不要重放。check 只读核对 C 和备份，并在工作区新增记录。task045_summary.py 汇总本次首份回读及事件。原始资源和本地证据留在忽略目录，Git 单独无法重建。
