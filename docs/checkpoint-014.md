# CP014 ｜ 职业装备首件联合验收

2026-12-22 · M3 进行中。父提交 [CP013](checkpoint-013.md) `3abb11fbd7913928a02784b51f4572899997648e`。Human 与 Mira 完成 Task043–046 审阅并批准本地冻结。[冻结证据](../reports/checkpoint014/evidence.json)按五文件列出完整 SHA-256、历史报告摘要、联合逆差分和恢复记录。

## 工程身份与生产经验

| 对象 | 本地位置 | 范围 |
|---|---|---|
| A 原版 | artifacts/task029/installation/original | 实际安装已恢复到 A |
| B 正式父包 | artifacts/task040/package | CP013 既有组件及职业成果 |
| [Archer v2](task043.md) | artifacts/task043/r1/v2/package | 男性 R:3120 与 40 个战斗件 |
| [Mage v1](task044.md) | artifacts/task044/v1/package | 女性 R:3001 与 39 个战斗件 |
| [C 联合候选](task045.md) | artifacts/task045/package | B 加两套已验收装备，作为本次冻结的美术包 |

两轮均采用本地程序化绘制，Gemini 各 0 次、0 USD。Archer 的金属分片、皮具与箭羽设计可用几何路径控制，Mage 在复用遮罩、透明通道和压缩块工具的同时，单独处理布料受力、宽袖与饰品层次。静态主图和战斗分件需要按姿态调整细节密度。两例支持继续小批量验证，尚未冻结全职业工艺。

[职业覆盖调查](../reports/task043/coverage.json) · [弓手](../reports/task043/summary.json) · [法师](../reports/task044/summary.json) · [联合包](../reports/task045/summary.json)。两份差分共享 5 张纹理，58,899 加 52,120 个 BC3 颜色块无地址重叠。相对 B 仅 resources.assets.resS 改变。沿用 Task045 的 2,052 项解码检查、81 项目标、120 项保护指纹及装配对照。C 逆差分回 B，实际原版恢复使用 A。不能以单职业包覆盖 C。

## Human 实机范围与保留项

[验收来源与整改](task046.md) · [实机复验卡](task045-card.md)。Human 确认弓手立绘、木弓及战斗形象正常，已测角色攻击、受击正常，盾卫、盗贼、弓手和法师的战场风格协调。Mage 头颈实机正常。离线敌对施法、受击的衔接疑点在原版和 B 中也可见，离线装配没有采样运行时动画。保留原始人体比例、弓手肢体姿势和动作设计问题。

Mage 当前默认木杖已确认。静态晶球属于主图，五个战斗姿态共享 StandardStaff。装备替换、晶球与法术特效之间的关系仍待同角色换杖及施法对照。验收限已测范围。

## 原版恢复与复核

游戏关闭时，复跑 Task046 快照，与[历史核验](../reports/task046/verification.json)除时间外一致。核对 CP013 父包、六份绑定 QA、五张审阅图、Task028 保护集合、两份单职业包、联合包、原版备份及 27 项部署证据。Task045 restore 按 C → A 执行，五项替换成功。2026-12-22 02:35:16 UTC 独立进程复读安装和备份，五项均匹配 A，伴随文件匹配。恢复前后存档集合摘要一致。

Task046 R01 已移除探针生产副作用，R02 校验实际证据字节，R03 使用[固定批次](../reports/task046/batch.json)。本次重跑 12 + 6 项测试全部通过，新增恢复事件未污染首次部署汇总。根目录复核命令如下。

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s scripts -p 'test_task04[26].py' -v
.\.venv\Scripts\python.exe -B scripts/task045_summary.py
```

第二条复现首次部署时的历史状态。Task046 snapshot 与 Task045 check 都要求 C 已安装，不适用于当前 A。保留 .venv、原目录及 CP013 依赖，包括 Task028 诊断输入、Task029 原版备份、Task042 绑定证据和 Task043–045 完整本地目录（含演练副本、清单、逆差分、图像与日志）。Git 仅保存工具、文档与轻量证据，无法单独重建候选。

## 后续部署和恢复入口

仅在另获授权且游戏关闭时使用 [Task045 安装工具](../scripts/task045_install.py)。部署入口为 `deploy`，目标 A → C。**当前存档集合与构建时不同，原入口会拒绝直接部署。** 后续先用独立批次核对当时的存档状态、A、备份、C 和原证据，完成适配与隔离演练后再部署。保留旧清单与固定摘要，不改存档来满足历史检查，不在旧目录重跑 prepare。部署成功后使用 check 独立复核。

从已确认的 C 恢复至 A 使用 `.\.venv\Scripts\python.exe -B scripts/task045_install.py restore`。入口也支持已知 A/C 文件混合中断状态。遇未知安装或备份异常先停写。恢复后另起进程对照冻结证据的 originalSHA256 逐项复读。当前已恢复，无需重复执行。

## 延期技术债与下一步

- **D01**　scripts/task017_backup.py 硬编码 Steam 账户路径，未纳入 CP014。多账户、云存档工作或重新启用该工具前处理。
- **D02**　scripts/task045_summary.py 校验历史演练目标时依赖当前工作区绝对路径。工程迁移、跨工作区复验或证据可移植性建设前处理。

两项均按 Human 与 Mira 决定延期。下一阶段计划职业装备小批量试生产，具体策略待 Human 与 Mira 决策。
