# Task065 · 通用胡须生产与覆盖收口

2026-12-26。基于 Task064 完整六文件的[独立候选](../artifacts/task065/package/)，内部离线通过，等待人工审图。男脸、女脸各 14/14，男发 27/27、女发 29/29、男须 14/14，按有静态图的性别槽共 98/98。MB00 无须未计，跨性别共享层按逻辑槽统计。[覆盖清单](../reports/task065/coverage.json)。正式 CP016 仍为 54/98，HEAD fddfb318183a0ac4dcbad9d7975c30fa378f8c66。未部署、运行游戏、访问存档、提交或创建检查点。

## 人工审图

[01 七款](../artifacts/task065/review/01.png) → [02 同脸前后](../artifacts/task065/review/02.png) → [04 高对比](../artifacts/task065/review/04.png) → [05 表情](../artifacts/task065/review/05.png) → [06 发色](../artifacts/task065/review/06.png) → [07 战斗](../artifacts/task065/review/07.png) → [08 装配](../artifacts/task065/review/08.png) → [03 全表](../artifacts/task065/review/03.png)。均由独立回读生成，02 左列为 064。仅 review 目录供验收，外层 first、rest、source、index-preview 为内部试装或缩略图，不作最终判断。

## 资源与修正

[实际引用](../reports/task065/map.json) · [网格与引导线](../reports/task065/fit.json) · [原生画稿与脚本](../scripts/task065_art.py) · [白名单](../artifacts/task065/allow.json)。画稿位于 artifacts/task065/S2_编号.png。表中编号均属 S2，行号按资源记录，MB5、MB6 只规范显示名称。

|逻辑槽|行|立绘|战斗|处理与复审重点|远颊扫描行数 064→065|
|---|---:|---:|---:|---|---|
|MB05|7450|2065|2497|环形短须，内收远翼并保留下巴折角和髭间留白|50→0|
|MB06|7451|1719|2476|窄髭与颌线短须，保留不齐的近侧鬓根，关注压唇|39→0|
|MB10|7455|2008|1036|分叉浓髭与锯齿状短全须，抬起髭心，留出齿列|50→0|
|MB11|7456|1770|2463|独立横髭与短山羊须，颏束向右校正|2→2|
|MB12|7457|2216|1002|双垂髭和长尖颏须，保留三束与胸甲之间的负形|54→5|
|MB13|7458|1448|2385|紧密全须，按生长方向重绘局部唇隙，仍遮部分嘴角|22→0|
|MB14|7459|2236|2499|长重全须，收回远翼，保留髭梢下的小开口、长尖与偏侧重量|63→0|

沿用 048、050 的接合检查。1300 画布 y540–661，头部与须层 alpha ≥128，远侧搜索 x647–745。计数包含离脸的末端。04 中 MB11 髭尖越过脸缘，MB12 长须根部接触后自然下垂，保留这些开口。MF07 重点看齿列，MF13、14 看唇角与眼神。深色下 MB13 唇隙较窄，冷白下 MB06 上唇压线和 MB14 的亮面较明显，请人工判断。

首件 MB05、12、13 先用原生坐标重定向，发现露颏、垂束折弯及齿列被挡，逐次调整。其余四款也经过局部返工。沿用 035/047 的明暗映射与逐束曲线，窄束和长束分别混入 64% 与 78% 引导结果。首轮草稿原样保留 0/7，首个整包保留 7/7，未延期胡须。每项一个随发色的静态层，无独立阴影或高光层。战斗保留原小图和原 alpha，用 030 的 RGB 明暗映射。七款各有独立渲染器与染色引用。

**CAVEAT** [消费者核查](../reports/task065/controls.json)。直接指针与树中未发现跨款复用。七行均由 HairsDB 引用。另查到 S2:7836 在偏移 760 引用 MB10 行，原始字段含 TestShield、TEST04、Bernard。父包与候选该对象哈希一致，若启用将继承 MB10，未知是否实际使用。未更改角色定义。扫描覆盖加载的资源文件及可识别的序列化直接引用，不能排除运行时按编号选择。

## 工程证据

[六文件身份与 59 项绑定](../reports/task065/summary.json) · [构建](../artifacts/task065/build.json) · [审计](../artifacts/task065/audit.json) · [采样](../reports/task065/mips.json) · [装配](../reports/task065/review.json) · [回归](../reports/task065/regression.txt)。

六文件名到 SHA-256 的映射按键排序、紧凑 JSON、UTF-8 取 SHA-256，得到 `93b58d3c95cd5f34687f70aa2f564dabe829504761be392974249df972146651`。仅 sharedassets2.assets 与对应 resS 有变化。必须携带包内 resources.assets 及 resources.assets.resS，Mage B 已获人工离线接受，网格和画面均保留。

S2:7012 图集，S2:101 纹理 512×1024 BC3。MB05、06、11、12 原网格外非零像素依次 521、409、1204、1459。按原槽调整局部原点与 UV，并改用槽内矩形网格，保留 pivot、PPU、尺寸及占用。其他 24 项图集记录一致。17959 个压缩块写入，独立回读 2693 项恰好 14 项变化，其中战斗 340 项内变化 7 项。7 个旧胡须、头发、脸、装备及其余对照均保持。56 个行、根、组件、渲染器对象哈希一致。画稿无网格越界，立绘 alpha MAE 最大 0.557/255，差值达到 128 的像素为零。盾卫待机、攻击共 16 对顺序与透明度一致，MB09 两姿势像素一致。回归 18/18。

**WARNING** mip 0–4 邻项保护区解码差为零。受保护块保留旧采样，mip 2 局部 alpha 最大偏差 255，mip 4 区域平均偏差 10.58/255，mip 5 起未改。远距可能露旧边缘。既有 MH04 远距问题仍待复核。未验证实机缩放、动画和动态遮挡。

[逆恢复](../artifacts/task065/recovery.json)以候选字节逐文件逆推。065 → 064 为 6/6，064 → 063 独立撤回配套网格 8 处并匹配原始 resources.assets，历史 064 → 063 → 062 → 059 → 058 r3 → 055 → CP016 各 5/5。保留各包 undo。安装恢复只用原版 A。核验[前](../reports/task065/before.json)和[后](../reports/task065/after.json)的 CP016、064、安装 A、独立备份、原配套文件一致。

## HINT · FH36 FINAL REFINEMENT

人工决定延期。继续使用 Task063 经 064 继承的版本，未集成实验稿。未来优先参考 064 B 的内移方向。人工认为 D 的进一步减薄可能让上部显轻、下辫显重。全通用组件生产和人工整体审图结束后、最终纠正打包前再评估。保留已接受的近侧、下颌负形与辫根连续性，联看上下粗细和轻微前倾感。FH32 继续保留 061 B。

## 续接

本地 NZDT 14:50:54 至 15:02:35 约 12 分钟至证据汇总。人工执行干预 0，外部服务 0 次、0 美元。未测配额。[增量记录](../reports/task065/resume.jsonl)。根目录运行 `.venv\Scripts\python.exe -B scripts/task065_base.py` 只读验证上游与增量哈希，再核 summary 的 SHA256 与 fullPackage。回读使用 task065_base.load6。已有成品无需重建。空输出目录的脚本次序为 base.py start inspect、map、art firstFinal save、art restFinal save、plan、build、audit、recovery、mips、review、test、controls、finish，均使用 scripts/task065_ 前缀和 .py 后缀。接下来仅人工离线审图。
