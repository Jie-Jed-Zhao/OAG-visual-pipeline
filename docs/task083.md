# REPORT ← Codex @Task083 Stage A

**可以启动游戏。** `STAGE_A_VERIFIED`　批次 `deploy-83b952095480430890e72497fbd7f4c2`。已保留完整 Task082，等待 Human 实机抽查。当前实机状态为 `RUNTIME_NOT_TESTED`。

| 核验对象 | 结果 | SHA-256 |
|---|---|---|
| 实际安装与 Task082 源 T | 6/6 逐字节一致 | `2f10ec67103266f8c3bd6ac2093641a951f3d9834fdf629a3f7458d603854d0e` |
| 部署前安装与独立恢复源 A | 6/6，部署后恢复源复核一致 | `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c` |
| 游戏专用目录的 *.save 摘要 | 5 件，部署前、替换后、独立回读一致 | `7d5134e5d23d4a68c6bebb90c525696188d39506f4cfd01752d45b4fb30b6a67` |
| 本批恢复清单 | 已绑定工具、路径和逐件摘要 | `7c9d5fe3ec3b71a983d57088c4eedb49941758a2e90ea9fe2031876981782e98` |

未发现安装异常、未归属暂存或待处理操作。仅用文件名、长度、修改时间及内容 SHA-256 比较存档，未解析、复制或写入。Human 已确认 Task082 五人六张全数通过离线美术验收，保留历史报告的当时状态。

## Human 最短实机路线

1. 用现有存档查看角色详情和编队小头像。优先看达瑞尔的蓝色发束、围巾与亮金胸甲，艾莉莎的眼睑、双辫、胸扣与蓝披肩。
2. 若可见，再看弥砂莎当前颊纹、塞琳的眼神与雀斑、艾兰的短发和肩带。可对照[包内回读总览](../artifacts/task082/review/overview.png)。
3. 顺手看一名普通队员和目标职业战斗预览即可。无需转职、推进剧情、切换印记或收集存档。

达瑞尔和弥砂莎在 AA 有对应资源，优先级仍未知。若某界面仍显示原图，记录角色、界面与差异，保留截图线索。不可达记 `RUNTIME_UNAVAILABLE`，未测记 `RUNTIME_NOT_TESTED`。Human 实机结论待反馈。

**测试结束或中止后，请完全退出游戏，再另行授权正常 Stage B。** 本轮未启动游戏、未执行正常恢复，未改 AA、DLC、catalog、共享状态、检查点或 Git。

## 工程交接

- 工单 SHA-256 为 `9e7a5b4fc6e62a50dff9580d5bcde23e564ea37a45be87303452d149fc91dfa8`。CP018 HEAD 为 `3b1787b7365a70cb5a320069c6beac8d20441baa`。Steam 2026000 构建 22403730，核实时游戏关闭，无更新及占用。沙箱严格解析返回 WinError 5，使用主机项目 .venv 保留全部检查。
- 源为 `artifacts/task082/package/`。目标为 `__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data`。恢复仅取 `artifacts/task069/original/resources.assets` 与 `artifacts/task029/installation/original/` 中其余五件。三组 18 个普通文件相互独立。六件摘要按文件名排序，将小写 SHA-256 映射编码为紧凑 JSON 后取 SHA-256。
- [初检](../reports/task083/initial.json)与 [Task082 白名单、工程恢复证据](../reports/task083/evidence.json)已核对。082 → 081 → CP018 的逆差分只在内存中验证。隔离演练（仅本地）核对 64 种组合，拒绝 62 种混合状态。模拟部分替换中断、缺末件完成日志引发新进程拒绝、核对归属后补记并复读，以及恢复中断后续接。隔离副本最终为 A，真实安装在演练期间未变。
- 正式预检（仅本地） · 操作顺序（仅本地） · 替换后检查（仅本地） · 独立回读（仅本地） · 批次结果（仅本地）。执行进程 21360，新进程 28824。同卷暂存，六次替换均有意图、完成与标识记录，六件整体不具原子性。27 项操作日志摘要一致。
- 新进程只用安装目录三对文件，与[源包抽查](../reports/task083/source.json)逐项比对。六条专像对象链与网格 RGBA、131 项保护和 5 项变更指纹、84 项历史抽查及 12 个渲染器引用均相符。抽查集合有重叠。女性 Mage B 的 `R:3001` 保留 178 顶点。回读记录 SHA-256 为 `808d28df9de7887e74904a851bcb2030702a4dd20a75d130f7b2b438d46f64e2`。
- [Stage A 结果](../reports/task083/stageA.json) · [后续交接](../reports/task083/handoff.json) · 本批恢复清单（仅本地） · 部署标识（仅本地）。现场先只读核查，禁止重放部署。正常 Stage B 未获本轮授权，未来恢复须核对批次归属并以届时重新采集的存档摘要为准，保留游玩进度。已验证的 T 禁用失败回退。

游戏完全关闭后可在工程根目录用主机 PowerShell 只读复核。游玩后的存档摘要可能自然变化。

```powershell
.\.venv\Scripts\python.exe -B -X utf8 scripts\task083_install.py status
.\.venv\Scripts\python.exe -B -X utf8 scripts\task083_install.py readback deploy-83b952095480430890e72497fbd7f4c2
```

---

## REPORT ← Codex @Task083 Stage B · 2026-12-28

**原版 A 已恢复，可以正常启动游戏。** `ORIGINAL_A_VERIFIED`　恢复批次 `restore-5c2efe039efe4e5884f0c154de5441d7`。

上方 Stage A 为历史记录。其 `RUNTIME_NOT_TESTED` 保留当时事实，`readback deploy-…` 仅适用于本批 T 仍在安装目录的时期。当前以本节和 [Stage B 汇总](../reports/task083/stageB.json)为准。

### Human 验收

Human 已结束代表性实机验收并接受当前效果，原话为“虽然立绘糊糊的，总比以前强，先这样吧”。保留立绘偏糊的观察，本阶段不追加返工。五人六张专像均已通过离线审图。没有逐人、逐界面或逐形态实机清单。达瑞尔和弥砂莎的 AA 对应资源优先级、清晰度根因仍未知。[验收记录](../reports/task083/runtime-acceptance.json)

### 恢复与保护

| 核验组 | 结果 | 六件 SHA-256 |
|---|---|---|
| 当前安装 A | 6/6 | `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c` |
| 独立原版恢复源 A | 6/6 | `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c` |
| Task082 源包 T | 6/6 | `2f10ec67103266f8c3bd6ac2093641a951f3d9834fdf629a3f7458d603854d0e` |

- 恢复前完整 T 的六件文件标识与 `deploy-83b952095480430890e72497fbd7f4c2` 相符。游戏已退出，Steam 2026000 构建 22403730，无更新和占用。仅从清单指定的 Task069 原版 `resources.assets` 和 Task029 其余五件恢复。
- 恢复进程 19580，独立回读进程 30688。已核对六组暂存、意图、完成和文件标识，27 项操作日志摘要一致。恢复前、恢复后及独立回读的 5 个专用存档摘要一致，保留本次游玩进度。未复制、解析或改写存档。
- Stage A 的 38 份既有记录和 8 项工具摘要复核一致。恢复后再次只读检查现场，无遗留暂存或待处理操作。

恢复预检（仅本地） · 操作日志（仅本地） · 独立回读（仅本地） · 批次结果（仅本地） · 工具报告（仅本地） · 原版恢复清单（仅本地）

如需复核，游戏关闭后在工程根目录通过主机 PowerShell 只读执行以下命令。原版已恢复，无需重放任何替换操作。

```powershell
.\.venv\Scripts\python.exe -B -X utf8 scripts\task083_install.py status
.\.venv\Scripts\python.exe -B -X utf8 scripts\task083_install.py readback restore-5c2efe039efe4e5884f0c154de5441d7
```

### CP019 就绪评估

**可交 Mira 独立复核，由 Human 另行决定本地冻结。** 候选为 `artifacts/task082/package/` 六件。Task082 → Task081 → CP018 的工程逆差分和本次原版恢复分别留证。当前 HEAD 仍为 CP018 的 `3b1787b7365a70cb5a320069c6beac8d20441baa`。未建立 CP019，未重新部署或写入 Git。[就绪证据](../reports/task083/cp019-readiness.json)
