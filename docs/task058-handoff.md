# Task058 验收后交接｜供 Task059 新会话读取

2026-12-25 · 先读根目录 AGENTS.md 和新任务授权，再读本文。Task059 尚未启动，未指定下一批。按需查[验收记录](../reports/task058/acceptance.json)、[工程细节](task058.md)和[正式恢复说明](checkpoint-016.md)。

## 两套身份

- 正式基线 CP016 · M3-3 · Git `fddfb318183a0ac4dcbad9d7975c30fa378f8c66` · `artifacts/task052/r2/package/` · 54/98。
- 人工通过的离线父包 Task058 r3 · `artifacts/task058/r3/package/` · 65/98。保留全部既有验收结果。未部署、未经实机验证。首包、r2 与 055 均不可替代 r3。

本次逐文件复算 SHA-256，各 5/5，分别核对[冻结证据](../reports/checkpoint016/evidence.json)和[构建摘要](../reports/task058/summary.json)。

|文件|CP016|r3|
|---|---|---|
|sharedassets1.assets.resS|1eac68cf2eeff3acc0ce480d20619b2780b9ffef9209fc3de19da023303db300|a4c259059687e22ac4d0ad176fc87c0fde135856c45f95e2c337d20e6f4d4d9f|
|sharedassets2.assets.resS|d645bc9048efc3619a97ce922fee8525fcd8724281ccc2f9250e136f9e76ada7|a48df34ea243af7f057f605e1f8cbaf97bc067d57c0772543ab284fa5b1d6ac8|
|sharedassets2.assets|1a0165be59b0fa509d78297613ac38db0342fca24602b45c3735fdcedae7d744|ff3db4904d5beb906c64366b4fb3b7cd89a6f3bf02f3281bec4f2b46b60abdf9|
|sharedassets1.assets|5dbbf62079d11eb05c612aca4fd76e555ba41e4c76905be6acfef9ff2497e85d|aa78f9d33d43cfb82cb8b2cd336f9833cde9dee536863ffa54f2eebc5657bc0c|
|resources.assets.resS|18d2077d2f4ca0d4efebf45825e93e8af41b7b190397b9f0e6f5a9683f9858a3|18d2077d2f4ca0d4efebf45825e93e8af41b7b190397b9f0e6f5a9683f9858a3|

## 剩余 26 款

- MH（14） MH10、MH14、MH18、MH19、MH20、MH28、MH31、MH33、MH37、MH38、MH39、MH45、MH46、MH47
- FH（12） FH11、FH13、FH16、FH17、FH22、FH25、FH27、FH30、FH36、FH41、FH42、FH43

按 [055 全槽映射](../reports/task055/map.json) 56 槽扣除 CP016 的 19 款及首批 11 款，与 [058 覆盖](../reports/task058/coverage.json)逐项一致。已做 MH 13/27、FH 17/29。另有胡须 7 款，单独统计。

## 生产参考

- 人工接受校准冷白。[056 C](task056.md) 为默认材质。以干净底稿和完整笔触稿混合一次，新增 RGB 权重 40%，保留发流和 alpha。按款调整，避免再次处理已完成层。
- [057](task057.md) 与 [058](task058.md) 用于局部结构修正。保留 MH03 C 宽后披与前层上移 8 px 的补缝，MH04 E 露耳、细束外挑。保持各款辨识度和多样性，不统一削薄。
- 旧映射中余项静态 97、战斗 86 个唯一引用，各自与已做发型同类引用无交集。仍须从 r3 反查实际消费者、染色层和图集占用。男女立绘独立，战斗按唯一 Sprite 调色一次。保护 H01/02/03/04/05/06/08/09/29 共享关系，尤其 H08 两款立绘共用战斗造型。详见 [055](task055.md)。

## 脚本与验收

在 scripts/ 下按需读源码。旧入口写固定路径，勿重跑。获新授权后须另设输出并绑定 r3 输入。

1. task055_probe.py、task055_plan.py 的 entries()、task055_classify.py 查槽和引用，task055_art.py 的 paint() 与 task056_study.py 的 draw() 查画法。task057_verify.py 查可见遮罩。
2. task058_base.py、task058_plan.py 的 scan()、task058_build.py、task058_color.py 查白名单、几何与 BC3。task058_audit.py 的 compare()、recovery() 及 task058_mips.py、task058_plates.py、task055_battle.py 查回读和混搭。
3. 对 r3 独立回读 2612 指纹，含 340 战斗控制，仅允许事前列明的变化。保护五官、共享鼻、胡须、身体、装备、旧发型及战斗姿态。检查多色、头皮、虹膜、反光、细梢、UV、alpha、邻项和 mip。回归用 `.\.venv\Scripts\python.exe -B -m unittest discover -s scripts -p "test_task04*.py" -v`（历史 18 项）。
4. **实机待查**　MH04 在 S2:7042 移动投影、前发、反光。mip 0–4 已查 16 个邻项及一像素边缘。mip 5 起仍为旧布局，另获实机授权后缩远并跨级观察淡出、旧图误采和跳变。菜单可选性与动画也未验证。

## 保护与恢复

生产前后复核两包、安装原版 A、独立备份 artifacts/task029/installation/original/ 各五文件和安装伴随 resources.assets。A 与伴随摘要见冻结证据，CP016 只读入口为 `.\.venv\Scripts\python.exe -B scripts/checkpoint016_verify.py`。异常停写。保留 build 清单与 .undo，隔离内存逐级逆差分新包 → r3 → 055 → CP016，每级须 5/5。

安装恢复只用 A。不得重放旧部署或调用读档 status。未来部署须另获授权、关闭游戏、新建批次、核对安装与备份、候选及授权范围内的存档摘要，先演练部分替换。中断按逐文件哈希辨态，未知停写，恢复后独立进程回读。
