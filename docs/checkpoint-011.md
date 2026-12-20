# CP011 男性动静态联合首件

## 验收和设计

Human 与 Mira 通过 Task030 离线审阅。Human 在 Task031 现场确认布拉诺克与乌尔拉克在已美化的立绘及组件范围内工作正常，实际攻击、受击正常，已优化组件可以跨角色复用。联合首件在此范围内通过。来源为 CP011 工单中的 Human 现场反馈。

保留原生组件化装配、自由组合和染色。普通招募角色靠组件组合呈现不同外观与气质。立绘与战斗形象保持角色辨识一致，战斗继续采用适合原游戏环境的 Q 版造型。男性首件是后续参考。银发、金星盾、具体比例和局部处理只属于本次样本。全局美术风格和生产工艺将在小批量试生产后冻结。

## 工程边界

- Task030 在 CP010 基础上改动 14 张纹理中的 58 张战斗 Sprite，复用 35 张身体资源。静态立绘保持一致。五种离线姿态使用默认变换和装备挂点，未逐帧重放动画。施法过渡、极小 mip、特效遮挡和全部染色组合未获全面现场验证。
- 54 个含男女职业的装配根共用三张战斗头部资源，本次未改。Face01 与 Face02 共享十张眉眼层，嘴部分开。深发固定高光、未适配部件位置差异和原版已有的攻击腿间微亮点仍保留。其他角色及女性整角兼容性不能由本次验收推定。
- 女性首件建议先选一个会复用眉眼的样本，分别检查静态底图与战斗挂点，用当前男性首件做同场回归。先验证共享层能否保持各自气质，再决定是否隔离。

## 本地复现

保留 [CP010 本机依赖](checkpoint-010.md)、项目 .venv、原版资源、Task021 映射、Task023 清点、Task024 外观快照、Task026 和 Task029 候选及校验记录。本机 artifacts/task030/ 内含五文件 package、两条差分、verification.json、poses.json、audit.json 及图板。artifacts/task031/installation/ 内含 recovery.json、演练和实装日志。原版备份保持在 artifacts/task029/installation/original/。上述本机内容不随 Git 分发。

从项目根目录使用 .venv 的 python.exe -B。需要重建时，在保留本机输入的独立工作副本中依次运行 scripts/task030.py（调用 task030_paint.py）、task030_poses.py、task030_review.py、task030_verify.py。脚本复用历史源码片段，依赖原版安装，输出会覆盖同名文件。Task031 的 task031_preview.py 只用于当时槽位的只读对照，重新部署不需要读存档。

## 重新部署和原版恢复

依据[完整 SHA-256 和事件索引](../reports/checkpoint011/evidence.json)辨认本地包。获当次安装授权、游戏完全退出、原版和备份均匹配时，按需在 PowerShell 运行。先部署并检查，完成现场操作且退出游戏后再执行恢复。

```powershell
.venv\Scripts\python.exe -B scripts/task031_install.py deploy
.venv\Scripts\python.exe -B scripts/task031_install.py check
```

```powershell
.venv\Scripts\python.exe -B scripts/task031_install.py restore
.venv\Scripts\python.exe -B scripts/task031_install.py check
```

部署检查应显示 Joint candidate，恢复检查应显示 Original。保留已验证的 Task031 清单。prepare 用于从原版重新核验和演练，会重新写清单。检测到未知哈希时停止写入。两条 Task030 逆差分仅退到 CP010 静态候选。安装还原必须用 Task031 的五文件恢复入口。
