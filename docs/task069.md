# Task069 · 六文件部署与人工实机验证

2026-12-27。人工已通过离线 98/98，FH32 061 B、FH36 063 现状、Mage 064 B、067 r3 和 068 均接受。FH36 提示关闭。正式 CP016 保持 fddfb318183a0ac4dcbad9d7975c30fa378f8c66。

## Stage B · 原版 A 已恢复，人工实机有条件接受

[独立回读](../artifacts/task069/restore-d9cce7846e8d44d1b85431df754ac06f/readback.json)与[恢复结果](../reports/task069/stageB.json)确认六文件和备份一致，本次恢复前后存档摘要一致。人工反馈大部分满意，战斗攻击与受击正常。胡须 1/15，脸 1、2/14，发型 22/26 正常，26/26 光头鼻耳异常。未穷举。以下为部署时历史记录。

## Task069 · 2026-12-27 Stage A 已独立验证，等待人工实机测试

**STAGE_A_VERIFIED — SAFE TO LAUNCH**。当前安装为 Task068 六文件，身份 c3d5d529d1b3b187322080f82cda4abf96ef3ab9ccb47465269ccf4f0b7d9eb6。人工离线 98/98 通过，CP016 仍为正式基线。部署前后 5 个存档摘要一致，原版恢复源 6/6 已复核。未启动游戏，未执行阶段 B。人工测试后须退出游戏并另行授权恢复。[验证与交接](../reports/task069/stageA.json)。

[原版现场](../reports/task069/initial.json) · [隔离演练](../reports/task069/rehearsal.json) · [预检](../artifacts/task069/deploy-0ecb0cbe1050450b962a417e1b2ad4c6/preflight.json) · [操作目录](../artifacts/task069/deploy-0ecb0cbe1050450b962a417e1b2ad4c6/) · [独立回读](../artifacts/task069/deploy-0ecb0cbe1050450b962a417e1b2ad4c6/readback.json) · [回读重试说明](../artifacts/task069/deploy-0ecb0cbe1050450b962a417e1b2ad4c6/reconciliation.json)。

Steam build 22403730，未检测到更新或游戏进程。演练含 64 种组合、12 项拒绝、仅网格替换后缺 done 的中断恢复及完整往返。真实安装 A 直接切换到 068，先暂存校验，逐文件原子替换，六文件整体不具原子性。首次回读时历史读取器要求原版元数据，已保留失败记录。现场完整匹配候选，核对六组 intent、done 和文件标识后，仅改用已核验的隔离原版初始化读取器。新进程从实际安装目录重载六文件，通过 26 项指纹及 Mage 178 顶点与 8 处网格修改核对。未再次替换或回滚。实机表现仍待人工观察。

## 恢复与中断

主机 PowerShell 在项目根目录运行 `.venv\Scripts\python.exe -B scripts/task069_install.py status`，读取真实六文件哈希，确认游戏退出、Steam 无更新迹象和六个恢复源。未有成功独立回读时勿启动。A 为原版，T 为完整 068，mixed 为混合。以现场哈希与 artifacts/task069 下对应批次的 operation、intent、done、readback 为准。不要重放 deploy。发现未知、缺失、外部变化或归属不明，停止写入，保留临时文件并报告哈希。

部署中断且确认仅本次授权混合时，核对 failure、源清单、暂存文件标识与 intent 后用同一脚本 safety 加实际 deploy-批次名。自动安全恢复会独立记账。若已完整 T 但缺回读，核对六项完成记录后仅补 readback 加对应批次名，核实前勿启动。隔离 trial 目录不作恢复源。

仅在人工另行授权阶段 B 且游戏完全退出后，先 status，完整 T 时执行 `.venv\Scripts\python.exe -B scripts/task069_install.py restore`。重新采集当时的存档摘要，按[六文件恢复清单](../artifacts/task069/recovery.json)从 Task029 原版五件与 Task069 原版 resources.assets 独立恢复。新进程确认 A 6/6，并核对当次存档摘要，保留游玩进度。查 restore-*/readback.json 和 result.json，更新现场状态。若已是 A 则只核验，勿重复写入。

## 人工实机抽查

- P0 先看启动、主菜单、角色与外观界面、正常读档。崩溃、无法加载或大面积缺图时停止测试，记录触发步骤并退出。
- P1 [四款对照](../artifacts/task068/review/01.png)看 MH18、MH24 耳顶，FH01、MH07 耳发连接。[067 耳鬓](../artifacts/task067/r3/review/02.png)抽一款。看 FH36 双辫与下颌留空、FH32 轮廓、MH04 远近切换及中间发层。
- P1 [胡须表](../artifacts/task065/review/03.png)看 MB11、MB12、MB09 双尖长须接合与一款浓须，MF07 齿笑，深肤女鼻高光，共用 13 眼下痣、14 竖瞳。
- P1 看法师肩部、网格裁切与金边，长短发遮挡，盾卫、弓手、盗贼和换装。战斗观察待机、移动、攻击、受击时发须与装备的遮挡、缺件、错位及颜色。
- P2 正常游玩顺看小头像、UI 缩放、招募、特殊角色、法师历史孤立图形及其他异常组合。[离线识别图册](../artifacts/task066/clean/index.html)早于最后两轮修正，仅辅助识别。编号未必对应菜单顺序，无需穷举或改档。
