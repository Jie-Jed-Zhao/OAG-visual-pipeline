# Task071 · 男性光头定点实机验证

2026-12-27。人工已接受 Task070 离线修正，认为光头与有发造型能认出是同一角色。沿用 Task069 对未变部分的有条件实机反馈。正式基线仍为 CP016。

## Task071 · 2026-12-27 Stage B 已完成，原版 A 已恢复

男性光头人工实机验收 PASS。新进程确认安装 A 与原版恢复源均 6/6，本次恢复前后 5 个存档摘要相同。Task070 候选已保留并重新核验。正式基线仍为 CP016，CP017 待单独授权。[恢复记录](../reports/task071/stageB.json)。

[预检](../artifacts/task071/restore-e7240533ab7e4d57911524a8483c355b/preflight.json) · [独立回读](../artifacts/task071/restore-e7240533ab7e4d57911524a8483c355b/readback.json) · [结果](../artifacts/task071/restore-e7240533ab7e4d57911524a8483c355b/result.json)。原版身份 829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c。无待执行的安装操作。

### CP017 冻结交接

[冻结输入清单](../reports/task071/handoff.json)指定 artifacts/task070/package 六文件，身份 1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11。保留 Mage B 配套文件，通用覆盖 98/98，男性光头单列。沿用 Task069 对未变资源的实机观察，Task071 补齐男性光头定点验收，未穷举全部组合。正式基线 CP016 fddfb318183a0ac4dcbad9d7975c30fa378f8c66。获授权后复核 [070 清单](../reports/task070/summary.json)、[人工反馈](../reports/task071/runtime-acceptance.json)与恢复证据。保留本地原版备份、候选及逆差分，游戏资产不入 Git。

## Task071 · 2026-12-27 Stage A 历史记录

[部署交接](../reports/task071/stageA.json)。原版 A 直接切换到 Task070，六文件身份 1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11。新进程回读 6/6，光头三层、普通男头、备用头引用和 Mage B 等 32 项资源指纹通过。原版恢复源 6/6，部署前后 5 个存档摘要一致。阶段 B 未执行，需退出游戏后另行授权。CP016 保持不变。

[演练](../reports/task071/rehearsal.json)覆盖 64 种组合、12 项拒绝、配套文件中断及完整往返。[真实预检](../artifacts/task071/deploy-176382a96ec041fc99a4dcfe53b297e4/preflight.json) · [独立回读](../artifacts/task071/deploy-176382a96ec041fc99a4dcfe53b297e4/readback.json) · [批次记录](../reports/task071/stageA-handoff.json)。S2:8022 指向 S2:7526，五个 PortraitUI 的双套引用符合 070 许可表。S1:1556、1751、2171 的网格与图像及普通头 S1:2423、1796、1862 指纹通过。

## 操作与恢复

[独立恢复清单](../artifacts/task071/recovery.json)记录原版 A、Task070、路径及六文件哈希。恢复只用 Task029 原版五件及 Task069 独立原版 resources.assets。保留全部备份与日志。工作目录为 __WORK_VOLUME__\OAG-Workspace，使用主机 PowerShell。

1. 任何中断先用 `.venv\Scripts\python.exe -B scripts/task071_install.py status` 读取实际哈希，核对 artifacts/task071 的 deploy-* 目录内 operation、intent、done、complete 与 readback。A 为原版，T 为完整 070。缺失、未知、外部变化或归属未明时停止写入，保留证据。不得盲重跑 deploy。未验证完整状态前不要启动。
2. 仅部署失败且混合内容确认属于该批次时，核验文件标识与逐项记录后，用同脚本 safety 加实际 deploy-批次名单独安全恢复。完整 T 缺回读时先检查六项完成记录，只补 readback 加实际批次名。每次替换对单文件原子生效。
3. 正常阶段 B 需人工测试结束、游戏完全退出并另行明确授权。先执行上述 status。若为 T 且部署记录一致，执行 `.venv\Scripts\python.exe -B scripts/task071_install.py restore`。脚本重新核验进程、Steam 与恢复源，采集当时存档摘要并逐项恢复，另起进程回读。确认 restore-*/readback.json 与 result.json 的 A 6/6 及当次存档前后一致，再记录最终状态。若已是 A，只复核。绝不回写存档。

## 人工抽查

- P0 正常启动并打开外观编辑，确认男光头可显示，往返切换有发与光头能认出同一个人。
- P1 保持无须 1/15，脸 1、2/14 分别切换发型 22 与 26/26。对照[同脸参考](../artifacts/task070/review/01.png)与[耳鼻细节](../artifacts/task070/review/02.png)，看鼻梁、鼻口距离、耳廓、颅顶。换深浅肤色，任选 [MB09、11、12、13 或 14](../artifacts/task070/review/04.png) 看接合。22 对应 MH05 是数据库推断，菜单以实机为准。
- P2 顺看普通发型、小头像和一次战斗即可，不必重测全表。
