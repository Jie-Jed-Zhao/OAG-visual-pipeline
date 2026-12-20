# CP010 男性静态首件

验收版本为本地 `artifacts/task029/final/`，以 package 五文件及 portrait.png 对照 [指纹](../reports/checkpoint010/evidence.json)。同级目录外的试装包保留供审计。提交只冻结代码、说明与脱敏证据。历史许可均不延续。

## 现场与边界

Human 在布拉诺克上确认新素体、五官、短须、Hair23、比例、颈部、发色和切换，在乌尔里克上确认跨职业复用。未适配部件仍有位置差异。关游戏后五文件已还原，备份与原版 SHA-256 相同。详细记录在本地 acceptance.json 和 installation/。本次不放行动态升级、全组合或批量生产。

## 恢复入口

- 沿用 [CP009](checkpoint-009.md) 的项目虚拟环境、原版资源和本机调查输入。保留 reports/task020、task022、task023、artifacts/task022、task024 外观快照、task026 候选及校验数据。不要用变化后的实时存档替换快照。
- Task027 保留 A2、候选与用量记录。参考能传递画法，布局会漂移，过重骨骼阴影影响风格。task027.py 同时提供后续加载入口。生成脚本为单独的付费步骤，离线重建无须调用。
- Task028 保留 bright、calm 及回执，task028_design.py 生成 clean 分层，task028.py 与 task028_review.py 验证图集放置、矩形网格与独立换件。保留 verification.json、缺陷图和本地美术文件。鼻线放在共享轮廓，避免切换五官丢失。
- Task029 从项目根目录用 .venv 的 python.exe -B 依次执行 scripts 下的 task029_cache.py、task029_fit.py、task029.py、task029_review.py。保留 crown-first.png 及原始分层。复现会写同名输出，使用独立工作区副本，核对现有基线后再比较。脚本间有按源码片段复用的依赖，需配套保留。
- task029_install.py prepare 对应原版备份、第三文件中断、联合部署与恢复演练。task029_audit.py 对比原版备份及指定变化区域。实际安装需独立授权。两个 sharedassets 序列化文件、两个配套流和 resources.assets.resS 必须配套。后者只继承 CP009 的静态甲纹理。共享图集极小 mip 仍有限制。后续联合验证须合并静态及战斗流并重新演练。

工作区中的原图、生成稿、图集、安装包、差分、备份、游戏文件、存档相关信息和本机日志均不随 Git 分发。
