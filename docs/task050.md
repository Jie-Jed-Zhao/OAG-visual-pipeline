# Task050 · 剩余五官与 MB09 修正

2026-12-24 NZDT · M3-3 · **READY FOR HUMAN ART REVIEW**

选用 [r1 离线五文件包](../artifacts/task050/package/)。[证据索引及完整 SHA-256](../reports/task050/summary.json) · [覆盖](../reports/task050/coverage.json) · [续作记录](../artifacts/task050/resume.md)。未部署、未启动游戏、未提交、未冻结。人工尚未验收本轮 13 项。

## 审阅顺序

先看 [A 十二脸总览](../artifacts/task050/review/A.png) 和 [D 胡须近景与常规尺寸](../artifacts/task050/review/D.png)。再逐对看 [BM 男脸](../artifacts/task050/review/BM.png)、[BF 女脸](../artifacts/task050/review/BF.png)、[C 静态与战斗](../artifacts/task050/review/C.png)、[E 混搭与历史对照](../artifacts/task050/review/E.png)。均从磁盘读包渲染。B 左原版 A 右 r1，男 H23 女 H03，头部与发型底图也有历史差异。D 每对左 CP015 右 r1，F07、F01 只换须，F10、F12 同时换脸。E 上排四职业历史对照与 CP015 逐像素相同，含 FH21 遮眼。下排检查 MB03/04 与发型、服装，保留原有上唇覆盖。

## 接手与资源判断

HEAD 为 CP015 的 c72c136809cefcd3947ee0e6ba6d3e817eba803f。前后执行 scripts/checkpoint015_verify.py，安装 A、Task029 原版备份、父包 artifacts/task048/r2/package、047 v2、CP014、伴随文件和历史证据均通过。沿用原有工作区修改。父包 sharedassets2.assets.resS 为 6807f25c44f288d8ecca06a7cd2da0199d7cec4aa7d298d5a8a62081fd8af042。r1 的同名文件为 d645bc9048efc3619a97ce922fee8525fcd8724281ccc2f9250e136f9e76ada7，sharedassets2.assets 为 1a0165be59b0fa509d78297613ac38db0342fca24602b45c3735fdcedae7d744。其他三文件逐字节一致。

[映射](../reports/task050/mapping.json)与 [S2 对齐引用候选](../artifacts/task050/refs.json)相互核对。48 次引用去重为 41 个五官 Sprite 加 S2:1855。F13 男女共用 S2:1716、1948、1431，F14 共用 S2:2043、1589、2005。各画一次，两性均试装。静态 Sprite 直接命中对应图集和外观行。Face13/14 各有自己的战斗根 3266、3648。CharactersDB 8021 在连续的 14 条记录中引用两行，未见额外角色直指这两行。未发现需要另改专属资源的证据，保留独特身份特征后共用。

人工提出剧情角色假说。S2:7479（F12）在 Misasa_Character 9089 偏移 608 有匹配，F03 在 TestMage、RecruitMage、RecruitShieldbearer、Daryl 有匹配。若这些角色取用目标槽会继承变化。保留原表情，未动角色数据或 MF03。**CAVEAT** 调查是本地外观表、对象名与对齐指针模式核对，未解析角色完整字段。不能确定实际性别分支、剧情身份、UI 可选性、回退用途或排除运行时索引引用。

## 内部美术判断

|槽位|原版辨识点与取舍|
|---|---|
|MF08|闭眼弧线、挑眉与宽笑，保留无虹膜结构，远眼端点避开鼻线。|
|MF10|大圆眼、夸张反光与小幅微笑，保留远眼透视收窄。|
|MF11|横向窄眼、平长眉、薄直唇，保持冷淡。|
|FF11|半睁眼、较厚上睑、断续唇线与下压嘴角，保留不耐烦感。|
|MF12|眉心高挑、眼皮低垂、唇角绷紧，与战斗紧张感相照应。|
|FF12|眉尾下弯，较大虹膜受上睑压住，嘴角轻折，保留忧虑感。|
|FF03|细高眉、侧向视线和略翘唇角，静态比攻击柔和。|
|FF05|压低斜眉，保留无独立高光、冷眼和短斜唇。|
|MF13、FF13|保留近眼下痣、外挑睫线、锐眼和下撇嘴。远眼位置兼顾男鼻线与女发缘。|
|MF14、FF14|保留竖瞳、拱眉和双弯唇，故意保留异常眼形。|

先做 F13/14 四槽，[试稿](../artifacts/task050/trial.png)后调整眼位和外睫，见[首件](../artifacts/task050/first.png)。余八款[初稿](../artifacts/task050/rest-trial.png)后调整 MF08/10 远眼。未新增露齿表情。首个完整包保留 13/13，含新脸 12/12、修须 1/1。MF、FF 各 14/14，MH 8/27、FH 11/29、MB 7/14，合计 54/98，余 44。CP015 正式纳入仍为 42。无延期。

## MB09 与回读

[原接缝与网格](../artifacts/task050/joint.png)显示远颊收窄处须翼内缘退得过远，网格尚有余量。以 1300 画布 y=555–651、alpha≥128 沿用历史采样，CP015 37 行透底，最宽 6 px。只在原 1024 贴图上翼局部按行渐变内收，最大采样位移 7 px，保留外尖、下颌、下巴和染色。回读 0 行，九组唇区重叠均为 0，详见[测量](../artifacts/task050/static.json)。D 亮绿、浅黄、深蓝及红底下未见原缝，鬓角双尖保留，放大仍有细小压缩阶梯。建议人工优先检查 F07 齿列和远侧上尖，实机同尺度待另行授权。

## 验证与局限

- [允许清单](../artifacts/task050/allow.json)先于[构建](../artifacts/task050/build.json)落盘。首次写包前旧 13 单位断言拦截 FF12。确认 FF12、F13/14 原为 1024，其余为 1300，均 100 PPU，保持原尺寸和中心点计算顶点。41 个脸层与 9 个图集对象重写，MB09 只改纹理。共享图集 7038/7039 分别保护 9、8 个战斗邻项，复查各级矩形、UV 和占用块无变化。共享图集与须只更新 mip 0–4 内安全块，远距仍可能显示旧细节。
- [独立审计与隔离恢复](../artifacts/task050/audit.json)比对 2611 个 Sprite，实际变化与预期 42 个完全相同。逐对象、纹理范围、块地址及逆差分核对，内存恢复 CP015 为 5/5。未对安装执行恢复。340 个清点战斗 Sprite 不变。FF03 与 MF03 共用 20 个战斗 Sprite，与男女 F02 各重叠 7 个。C 的待机、攻击共 24 对像素与装配日志一致。F08 用直接子对象名，F12–14 只识别待机、攻击、受击，无施法分支。C 为 CP015 保留的战斗表现，女盗贼围巾遮口。未测试动画、实际 UI、远距采样或实机染色。
- 眼色变化及复原通过，闭眼 MF08 按预期不变。MB09 随发色变化。Task042/046 隔离回归 18/18，14.187 秒。复核命令为 .venv\Scripts\python.exe -B -m unittest discover -s scripts -p "test_task04[26].py" -v。生产脚本按 base、probe、art first、art rest、beard、build、audit、review、battle、summary 分工，已完成目录禁止重复写包。
- 本地 NZDT 首次时标 03:36:55，03:38:53 映射完成，03:41:41 首稿落盘，03:44:39 成包，03:45:43 审计完成，03:47:06 图版完成，03:48:36 索引生成。时标包含等待和并行工作。全本地，Gemini 0 次，0 美元，未决 0。人工补充续作指令一次，执行阻塞干预 0 次。下一决策为 12 脸与 MB09 分项美术验收。
