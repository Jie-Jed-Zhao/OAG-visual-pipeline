# Task077 · M3-4 P1 联合部署与实机验收

## Stage B · 2026-12-27 原版 A 已恢复

**人工实机 PASS　·　ORIGINAL_A_VERIFIED**。当前安装为原版 A。Task076 候选与 Stage A 部署证据保留。无待处理的安装操作。正式基线仍为 CP017。

[人工验收](../reports/task077/runtime-acceptance.json) · [恢复预检](../artifacts/task077/restore-bc5350c05d2544a58cf6e3ba29d89f45/preflight.json) · [恢复日志](../artifacts/task077/restore-bc5350c05d2544a58cf6e3ba29d89f45/) · [新进程回读](../artifacts/task077/restore-bc5350c05d2544a58cf6e3ba29d89f45/readback.json) · [Stage B 结果](../reports/task077/stageB.json) · [历史证据哈希](../reports/task077/stageA-preservation.json)

### 人工实机观察

Human 反馈游戏运行正常，角色立绘和队伍编成界面正常，职业服装与通用外观融合令人满意。选择目标职业即可预览战斗外形，无需实际转职。抽查的攻击和受击正常，弓手反应射击特写中的面部组件显示正确。实战武器与盾牌能呈现有别于木质感默认件的外形。未观察到阻塞性视觉或功能缺陷。按人工决定保留现有独立武器资源，不追加制作。

### 恢复与存档

- 人工确认结束测试、退出游戏并授权本次恢复。主机复核游戏已关闭，Steam 2026000 构建 22403730 未见更新。恢复前 Task076 六件的哈希和文件标识与 Stage A 批次一致。
- 批次 `restore-bc5350c05d2544a58cf6e3ba29d89f45` 使用[独立恢复清单](../artifacts/task077/recovery.json)指定的 Task029 原版五件和 Task069 原版 `resources.assets`。恢复进程 13748，独立回读进程 22588。六组来源、暂存标识、替换意图和完成日志相符。安装与备份各 6/6，身份均为 `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c`。Task076 源包 6/6，未残留暂存文件。
- 游玩后摘要已变化。以本次恢复前重新采集的 5 件存档为准，替换后及独立回读时均与之相同，SHA-256 为 `7d5134e5d23d4a68c6bebb90c525696188d39506f4cfd01752d45b4fb30b6a67`。未写入存档。

如需复核当前状态，可在项目根目录用主机 PowerShell 只读执行以下命令。

```powershell
.\.venv\Scripts\python.exe -B -X utf8 scripts\task077_install.py status
.\.venv\Scripts\python.exe -B -X utf8 scripts\task077_install.py readback restore-bc5350c05d2544a58cf6e3ba29d89f45
```

### CP018 就绪评估

**可提交人工决策，尚未创建 CP018。** [评估与证据索引](../reports/task077/cp018-readiness.json)建议选用 `artifacts/task076/package/` 的完整六件包，身份 `1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444`。

- 离线通用静态 98/98，男性光头单列。职业男女静态和战斗各 54 套，四组附件。已核对 076 的 24 套静态修正、20 套战斗联动，以及 13 个默认武器部件和 162 个独立装备部件的保护记录。
- 在人工接受的代表性样本范围内未发现阻塞项。目标职业预览不能覆盖所有实际转职、特殊动作、装备组合或发盔遮挡状态。P2 特殊资产不在本次评估内。建立检查点仍需单独授权。

---

## Stage A 历史记录 · 已由上述 Stage B 结论更新

以下保留部署时的交接、测试指引和当时的授权状态。正常恢复已完成，请勿重放旧命令。

**2026-12-27　STAGE_A_VERIFIED　可以启动游戏。** 已保留 Task076，等待人工实机抽查。人工在本次任务中确认离线美术通过，更新了 [Task076](task076.md) 当时的待审结论。Codex 未启动游戏，未执行正常恢复，未建立 CP018。

## 人工抽查

使用现有存档和随手能遇到的角色即可。不必解锁职业、另建存档或穷举搭配。无可用角色或装备记 `RUNTIME_UNAVAILABLE`，没有测试记 `RUNTIME_NOT_TESTED`。

1. 正常启动并读旧档。打开公会和角色界面，看立绘、缩略图是否缺图、花屏。遇到崩溃、读档失败或大面积缺图，记录触发步骤后退出。
2. 抽看可用的男女、基础和进阶职业。留意衣甲、肩领、手和画在立绘里的武器。有大法师、盾卫士或骑士时可优先看。
3. 看发须和肤色、衣服前景遮挡、戴帽后头发显隐。方便时看男性光头。
4. 一场战斗中看小人与立绘是否一致，顺看待机、移动、攻击、受击和可用的施法动作。
5. 有条件就换一次剑、盾、枪、匕首、弓或杖，比较换前换后战斗中的外形，留意是否仍像默认件。不要求三阶角色。

反馈请写明角色或职业、装备、场景或动作、实际现象及能否复现。完成或终止测试后请彻底退出游戏，再单独明确授权 Stage B。

## Stage A 证据

[现场初检](../reports/task077/initial.json) · [生产证据核对](../reports/task077/evidence.json) · [隔离演练](../reports/task077/rehearsal.json) · [部署预检](../artifacts/task077/deploy-4346543626a5483d9b83141ab75212c4/preflight.json) · [操作日志](../artifacts/task077/deploy-4346543626a5483d9b83141ab75212c4/) · [新进程回读](../artifacts/task077/deploy-4346543626a5483d9b83141ab75212c4/readback.json) · [阶段结果](../reports/task077/stageA.json)

| 对象 | SHA-256 |
|---|---|
| CP017 · Task070 | `1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11` |
| Task076 源包与实装 T | `1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444` |
| 部署前原版 A 与独立备份 | `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c` |
| 恢复清单 | `74b966a20c6c8182a8e06edc15500914c284d19db130917e240544c011e33247` |
| 本次存档集合，前后均 5 件 | `78d15c9b5d4c1edbb4c4a5f8dc9a9c3549f760c1f926b1d40b8193defd9af5f6` |

- 正式基线 [CP017](checkpoint-017.md) 保持 `4b5db0ad1220ae4af887658cdf03bdf9f61d731d`，通用静态槽 98/98，男性光头另计。Task075 为生产直接父包。核对了 Task076 的 28 项证据、18 项依赖、25 份补丁及历史正反重放记录。包身份按文件名排序，以六件 SHA-256 映射的紧凑 JSON 再取 SHA-256。
- 演练分类 A、T 各 1 种，混合 62 种。35 项拒绝检查通过。仅使用一套隔离副本，模拟第 1、2、6 件替换后缺完成记录、回读报错分支及恢复 3 件后中断。完整 T 经新进程回读，最后恢复副本为 A。实际安装前后哈希与文件标识未变。
- 批次 `deploy-4346543626a5483d9b83141ab75212c4`。Steam 2026000，构建 22403730，未见更新或运行中的游戏。原版 A 直接切换到 T，同卷暂存并逐件核验后替换。六件整体不具原子性。部署进程 4704，新进程 7280。六组 intent、done 与文件标识匹配，安装、候选源和备份各 6/6，无待处理安装操作。只读比较专用目录中 `*.save` 的文件名、字节数、修改时间与内容 SHA-256。
- 从实际安装核对 84 项 Sprite 指纹及 12 个渲染器引用。覆盖男女五官、发须、光头、女法师 B、女主教、女圣者 C、075 两职、076 三职及战斗件、女大法师前景与肤色掩膜、四组附件、叙事专像、默认和独立武器。另验 R:2900 对象及 R:545 流段。**CAVEAT**　抽查支持资源一致性，实际装备替换、动态遮挡和实机表现仍待观察。

## 换会话与恢复

从主机 PowerShell 进入 `__WORK_VOLUME__\OAG-Workspace`。先读[交接记录](../reports/task077/handoff.json)、[独立清单](../artifacts/task077/recovery.json)和最新批次日志，再核对现场。以下两条命令只读，分别报告现场状态和复核指定部署。第二条在安装仍为本批 T 时使用。游玩后的存档可自然变化。

```powershell
.\.venv\Scripts\python.exe -B -X utf8 scripts\task077_install.py status
.\.venv\Scripts\python.exe -B -X utf8 scripts\task077_install.py readback deploy-4346543626a5483d9b83141ab75212c4
```

正常 Stage B **尚未授权**。仅在人工完成或终止测试、完全退出游戏并另行明确授权后，先查状态，再使用以下入口。

```powershell
.\.venv\Scripts\python.exe -B -X utf8 scripts\task077_install.py restore deploy-4346543626a5483d9b83141ab75212c4 --human-authorized
```

- 恢复只取 Task029 的五件原版和 Task069 的原版 `resources.assets`。重新核对进程、更新、六件身份和 Stage A 归属。若已是 A，只核验。若为本批 T，逐件恢复。以恢复当次新采集的存档摘要作前后比较，保留正常游玩进度。人工实机评价另记，不影响授权恢复。
- 恢复中断先查 `status` 和最新 `restore-*` 的 preflight、operation、intent、done、complete 及 failure。仅在连续替换顺序、备份哈希、文件标识和存档均吻合时，沿用上述已授权入口续接。最后核对该批 readback 与 result 中原版 A、备份和候选各 6/6、当次存档一致、无待处理暂存。
- 只有失败或中断的部署可用安全恢复。完整 T 缺回读或回读报错，先用同一脚本的 `reconcile deploy-4346543626a5483d9b83141ab75212c4`，只对安装做读取，补工作区证据。核验通过就保留 T。仅在确认失败、能证明是本批写入且条件安全时，才可用 `safety deploy-4346543626a5483d9b83141ab75212c4` 从独立备份恢复。已成功的 Stage A 禁用此入口。
- **CRITICAL**　缺失、未知、外部变动、存档在操作中变化、临时文件没有 ready 记录或归属不明时，停止写入，保留现场，勿启动。逐件核对 SHA-256、卷号和文件 ID、大小、修改时间及暂存日志。勿盲重跑部署、删除临时文件或回写存档。
