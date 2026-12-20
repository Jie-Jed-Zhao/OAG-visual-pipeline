# CP012 ｜ 男女动静态联合首件

父提交为 CP011 `82bdd03003d954cf93135ef5677dc989fccb364f`。Task034 CLOSED / PASS，M3 IN PROGRESS。全局风格及生产工艺留待小批量试生产后冻结。

## 验收与边界

Human 现场确认女性 Rogue 立绘和肩部修正、A1 / Face01 和 B2 / Face06、切换五官与战斗预览联动、实际攻击和受击，以及男女首件在原生 UI 中的协调性。男性历史验收见 [CP011](checkpoint-011.md)。保留原生自由组合与 Q 版战斗比例，两种气质可共存。

离线证据另覆盖三档肤色、换色样张、布拉诺克立绘与男女各五姿态回归。女性五姿态逐像素检查使用 Face01。没有逐套确认 Face06 战斗动作、深发眉色联动、远距 mip、施法过渡、技能遮挡和全部职业。原 Hair01 可能遮眼，其他未适配五官仍可能错位。共享女头、Rogue 皮肤和战斗挂件会影响其他使用者。后续优先交叉抽查不同职业的长短发、眉眼和深肤组合。

## 本地依赖和复现

保留 [CP011 依赖](checkpoint-011.md)、同版本原版安装、项目 .venv 及 artifacts 下 task032–034 的本地目录。美术、原始资源、存档、五文件包与备份均不纳入 Git。仅有仓库无法重建全部成果。[脱敏证据](../reports/checkpoint012/evidence.json)记录原版、候选及关键本地证据的完整摘要。

- Task032 从普通女性 Rogue 样本迁移装配和蒙皮。保留 probe.json、层图、silver.png、候选和回执。task032_base.py 重新探测依赖原槽位快照，有层图可跳过。按 design（调用 cloth）、build、check、review 顺序复现。art 是历史付费入口，复现无需调用。
- Task033 使用 task033_base.py 比较原生组件，随后运行 design、build、check、review。draft 仅供预检。女头与发缘共用，Face01 和 Face06 各占独立原生槽位。保留 task033/package 及两阶段 build.json。
- Task034 用 task034_build.py 将 R:3319 肩部色块局部恢复，保留独立明暗和透明度。task034_review.py 输出 shoulder.png、pair.png、color.png。复建仅在独立工作副本中按上述顺序进行，脚本会刷新同名产物。冻结包重新部署无需复建。

## 安装与恢复

安装已恢复原版。Task034 在副本通过三项中断和完整恢复演练，并在实装后完成五项原版恢复。保留 artifacts/task034/package、installation/recovery.json 和 artifacts/task029/installation/original。Task033 和 Task032 逆差分分别回到 Task032 和 CP011，安装恢复直接使用原版备份。

后续有部署授权、游戏完全关闭、安装仍匹配清单时，在项目根目录依次运行以下命令，检查结果应为 Joint candidate。

```powershell
.venv\Scripts\python.exe -B scripts/task034_install.py deploy
.venv\Scripts\python.exe -B scripts/task034_install.py check
```

关闭游戏后恢复，或对仅含已知哈希的中断状态执行下列操作，检查结果应为 Original。未知哈希停止写入。保留已验证的恢复清单，日常重部署无需 prepare。

```powershell
.venv\Scripts\python.exe -B scripts/task034_install.py restore
.venv\Scripts\python.exe -B scripts/task034_install.py check
```
