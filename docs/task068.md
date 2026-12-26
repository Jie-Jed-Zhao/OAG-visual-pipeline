# Task068 · 四款发型最终离线修正

2026-12-26。离线工程验证通过，待人工美术验收。覆盖保持男脸 14、女脸 14、男发 27、女发 29、胡须 14，共 98/98。正式基线 CP016 54/98，HEAD fddfb318183a0ac4dcbad9d7975c30fa378f8c66。

## 审图

每对左 067 r3、右 068，同脸同装备，从各自六文件回读。[01 正常尺寸](../artifacts/task068/review/01.png) → [02 耳顶留空](../artifacts/task068/review/02.png) → [03 透底封口](../artifacts/task068/review/03.png) → [04 深发浅肤](../artifacts/task068/review/04.png) → [05 全像](../artifacts/task068/review/05.png)。01–03 冷白深肤脸 07，04 脸 01，05 栗发脸 03 弓手与法师。

|发型|S2 前发 / 纹理 / 消费者|局部处理和观察|
|---|---|---|
|MH18|2055 / 111 / 7504|下延短刺根部，保留长鬓尖，浅弧顺耳顶。开口框 238 → 16。|
|MH24|1655 / 120 / 7510|收浅高凹口，顺卷发走向接入短鬓角。开口框 273 → 19。|
|FH01|1488 / 126 / 7487|沿耳上缘补三角缺口，保留前垂束。封闭透底 213 → 0。|
|MH07|2117 / 91 / 7493|沿耳后弧延续暗部至鬓根，保留耳轮和侧发朝向。封闭透底 354 → 0。|

[回读数据](../reports/task068/review.json)按 1300 画布、alpha < 128。前两款在 [449,473,463,498) 统计开口，保留自然间距。后两款在 [425,450,510,625) 统计封闭区域。正常尺寸未见新增遮脸或外轮廓偏移。放大可见短折线、局部三角明暗和抗锯齿边缘。

FH36 人工最终接受现状，沿用 Task063。关闭此前延后提示，无待办，无新增生产授权。Task064 B、D 仅留历史。MH02 正常，FH32 保持 061 B。Mage 保持 064 B 画面与网格。[覆盖记录](../reports/task068/coverage.json)

## 六文件交接

唯一[候选包](../artifacts/task068/package/)来自 task067/r3/package，父身份 be7e4f3ef4bac67b8a2b0b6a7384e9bae32273db4843eac39750a7cb76b6cdf9。仅 sharedassets2.assets.resS 改变。后续须整体核验，配套 resources.assets 与 resources.assets.resS 同包使用。

[完整清单](../reports/task068/summary.json)中 fullPackage 按键排序紧凑 JSON 的 SHA-256 为 `c3d5d529d1b3b187322080f82cda4abf96ef3ab9ccb47465269ccf4f0b7d9eb6`。

|文件|SHA-256|
|---|---|
| resources.assets | 0389c581ea0844785100144f35f739b33b30166555737b8e8bd2eecc23f4fe25 |
| resources.assets.resS | bb97f41106d2800587f7bea8b4cb22de8d29542516e6472d0d207529513f9670 |
| sharedassets1.assets | aa78f9d33d43cfb82cb8b2cd336f9833cde9dee536863ffa54f2eebc5657bc0c |
| sharedassets1.assets.resS | a4c259059687e22ac4d0ad176fc87c0fde135856c45f95e2c337d20e6f4d4d9f |
| sharedassets2.assets | 432e09052ad706412ec3dffc9bfd6c5b2fe8b31f10f50b295d472b496b73fd2d |
| sharedassets2.assets.resS | 8109302e8c0ca7f4b4169125c2543a9745973a9b192b0e4cf487efb05b7a9ff4 |

[构建前许可](../artifacts/task068/allow.json) → [构建](../artifacts/task068/build.json) → [独立审计](../artifacts/task068/audit.json)。四张纹理 557 个 BC3 块。原生尺寸、网格、槽位、UV、轴点均保留。2693 项中仅表中四项颜色与 alpha 指纹改变，340 项战斗零变化，其余发型、脸、耳、身体、胡须及装备保持。[回归](../reports/task068/regression.txt) 18/18。[mip](../reports/task068/mips.json) 0–4 邻项保护区无变化，局部 mip 4 相对基级缩图的 alpha 平均偏差最高 7.14/255，5 起字节不变，远距可能显示旧边。

[隔离逆恢复](../artifacts/task068/recovery.json) 068 → 067 r3 → 065 → 064 每级 6/6。064 → 063 独立撤回 resources.assets 八处修改并匹配原版，五文件链经 063、062、059、058 r3、055 到 CP016 每级 5/5。[执行前](../reports/task068/before.json)与[执行后](../reports/task068/after.json)安装 A、独立备份、原始配套、CP016 与父包一致。安装回退目标为 A。独立原版备份仅五文件，未来写入前须另行保全并核验原始 resources.assets（8da30d4d44fb862b659125a345e8b74e6bfb8ade138c71d50d9adc32a3961cd1）。

尚待人工验收及另行部署授权。未部署、未启动游戏、未访问存档、未创建检查点或提交。实机仍需核查 MH04 远距 mip、中间发层次序、胡须保护块采样、实际 UI 缩放、动态装备遮挡、特殊角色（含 Bernard 间接 MB10）、法师历史孤立图形及肩部与网格表现。

[续作记录](../reports/task068/resume.json) · [分步哈希](../reports/task068/resume.jsonl)。现有产物仅运行 `.venv/Scripts/python.exe -B scripts/task068_base.py` 核验。最终原画在 artifacts/task068/native，外层 PNG 为草稿。独立空目录重建时 task068_ 脚本顺序为 base start、probe、art save、plan、build、audit、recovery、mips、review、test、finish。保留历级 undo。
