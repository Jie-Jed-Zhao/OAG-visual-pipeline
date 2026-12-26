# Task070 · 男性光头专项修正

2026-12-27。[Task069 Stage B](../reports/task069/stageB.json) 已先行完成，主机新进程确认原版 A 六文件，恢复前新采的 5 个存档与恢复后摘要一致。人工实机有条件接受 068，多数满意，攻击受击正常，光头异常。070 仅离线，待人工审图。正式基线 CP016 未变。

## 审图顺序

[01 盾卫同脸对照](../artifacts/task070/review/01.png) → [02 鼻口与耳](../artifacts/task070/review/02.png) → [03 十四脸 MB00](../artifacts/task070/review/03.png) → [04 六款胡须](../artifacts/task070/review/04.png) → [05 盾卫与弓手](../artifacts/task070/review/05.png) → [06 普通发回归](../artifacts/task070/review/06.png)。01 左至右为 068 MH05、068 光头、070 光头。02 同用当前表情，旧光头三层与原版一致。04 每款左浅右深，MF07。05 两种肤色。06 左 068 右 070。

## 原因与处理

[原版与 068 的头部对照](../artifacts/task070/heads.png)和[指纹、几何与引用](../reports/task070/probe.json)表明，普通男头 S1:2423、1796、1862 已换画，光头 S1:1556 OutlineBald、1751 BaseColorBald、2171 ShadeColorBald 仍为原画。五个 PortraitUI 同时引用这两组。S2:8022 的 BaldHair 指向 S2:7526 Hair40_Bald，男女静态发图为空，唯一启用 UseAlternateHead。保持五官层及坐标不变，切换头图即可复现长鼻近嘴、耳廓与下巴变化。离线证据支持备用头图不一致，未跟踪运行时代码。

[选择关系](../artifacts/task070/allow.json)按数据库顺序筛选性别 0、2 后有 25 项。若光头追加为第 26 项，则第 22 项为 MH05 S2:7491。S2:8021 去除自定义脸后前两项为 MF01、02 即 S2:7468、7469。胡须首项 R:18776 Beard00。实际 UI 顺序未直接确认，肤色、发色与画幅为离线对照条件。

用普通男头的鼻、颌、耳及肤色层适配 1024 原生槽，耳外缘局部收约 3 个立绘像素，重建圆顶与远侧窄阴影。保留原光头顶高。正常尺寸鼻口关系恢复，耳与眉眼位置协调，未见发际残影。深肤远侧阴影较明显，放大耳上转折和压缩边缘仍可见。MB13、14 浓须遮部分嘴角。头部单独封闭透底为零，组装框内两个低 alpha 像素位于原盾卫图。空选项可能激活常规绘制清单外的专用资源，光头单列，[覆盖](../reports/task070/coverage.json)仍为 98/98。

## 工程证据

[六文件候选](../artifacts/task070/package/)身份 1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11。直接父包 068 身份 c3d5d529d1b3b187322080f82cda4abf96ef3ab9ccb47465269ccf4f0b7d9eb6。[完整 SHA-256 清单](../reports/task070/summary.json)。仅 sharedassets1.assets 与其 resS 改变，保留 Mage B 配对。S1:59 为 2048 × 1024 BC3，图集 43872 共九槽。三层原紧网格外分别 7、12、42 个非零像素，三张网格各调整至原槽矩形，轴点与 UV 未移。17469 块变化。[构建](../artifacts/task070/build.json)和[独立审计](../artifacts/task070/audit.json)确认原 2693 项已含光头，增加专项引用与三层检查，仅许可三项变化，340 战斗对照不变。四组普通发组装逐像素一致。[mip](../reports/task070/mips.json) 0–4 邻项保护区不变，4 级局部平均 alpha 偏差 2.49/255，5 起沿用原始字节。实机缩小采样、肤色与动态装备遮挡待验证。

[回归](../reports/task070/regression.txt) 18/18。[逆恢复](../artifacts/task070/recovery.json) 070 → 068 → 067 r3 → 065 → 064 各 6/6，064 至 063 单独还原原始配套，五文件链经 063、062、059、058 r3、055 至 CP016 均通过。执行前后原版 A 与独立备份通过。未再次部署。

[进度](../reports/task070/resume.jsonl)。现有产物仅用 .venv/Scripts/python.exe -B scripts/task070_base.py 核验。原画在 artifacts/task070/native。独立空输出目录重建顺序为 task070_ 前缀的 base start、probe、art save、plan、build、audit、recovery、mips、review、test、finish。
