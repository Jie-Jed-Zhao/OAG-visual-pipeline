# Task040 · 男性鼻梁与卷须的独立离线候选

待 Human 与 Mira 审阅。未部署，未动存档，Task037 留在安装目录。仅使用本地绘制，USD 0。CP012 和 Task039 均保留。

## 看图

- [先看完整头部](../artifacts/task040/decision.png) · [游戏尺度近似](../artifacts/task040/scale.png) · [分离两项改动](../artifacts/task040/split.png)。分离图中排取 040 鼻梁和 039 卷须重载层混合，其余前后对照上排 039、下排 040。没有运行 Unity。
- 真实包重载 [无须](../artifacts/task040/b0.png) · [B03](../artifacts/task040/b3.png) · [B04](../artifacts/task040/b4.png) · [B01/02/09](../artifacts/task040/cp.png) · [未适配抽样](../artifacts/task040/legacy.png) · [女性](../artifacts/task040/women.png) · [战斗待机](../artifacts/task040/combat.png)。
- 内存实验 [F01](../artifacts/task040/matrix1.png) · [F03](../artifacts/task040/matrix3.png)。列为无须、B03、B04，行为原样、整鼻左移 7、截短并内收鼻梁。C 用逐行偏移，阶梯边属于草案。另见 [男性](../artifacts/task040/noseM.png) 和 [女性](../artifacts/task040/noseF.png)（左移 5），[B03 平移](../artifacts/task040/fit3.png)、[B04 平移](../artifacts/task040/fit4.png)、[B03 翼形](../artifacts/task040/shape3.png)、[B04 翼形](../artifacts/task040/shape4.png)。翼形图 D 为较弯的试线，最终版降低曲率。百分比仅为嘴线像素被覆盖比例。

## 选择与证据

男性共享 S1:2423 的上段线条与部分远眼开口重合。按 1300 画布、远眼区 (630,485)–(685,550)、alpha≥128，两层相交像素 F01/02/03/05/06 从 0/0/22/19/28 变为全零。review.json 的 eyeContact 依次为原口径、眼区外扩 3、6 像素的结果。F06 外扩 3 仍有 15，缩图需关注。此检测不等同最终可见遮挡。整鼻偏右未获普遍证实。保留鼻底、鼻尖、眼口和下颌，鼻梁起笔约 (652,513)，向 (674,546) 收束。女性短鼻独立评估未见稳定收益，五组头部像素相同。

B04 下移 3 并左移 3 个原生像素会让 F01/F06 嘴线重叠 8.6%/7.7%。最终仅对 S2:1952 近翼向上渐变最多 3.5 个原生像素，保留中心和远翼。F01/F06 笑嘴留白增加，F05 收益较小。B03 保留。B01/02/03/04/09 × 五脸共 25 组前后均无上述阈值嘴线重叠，不能证明所有须型自然。未适配 F04/07/09/12 原有嘴位偏低等差异仍在。

建议后续以完整头、正常显示尺寸和浅深染色为主。先拆分鼻梁与鼻底，检查远眼接近程度，再用微笑、平口和蹙眉分别检查须根位置与两翼下缘。允许保留透视和个性，不把此次坐标当统一模板。CP012 男性建议随下一次联合候选评审共享线条，女性保持。暂无全局冻结。

## 复现与回退

仓库根目录依次运行 `.venv\Scripts\python.exe -B scripts/task040_名称.py`，名称为 study、shape、build、review、combat、isolate。依赖本地历史脚本、Task029 原版备份和 fit-S1_2423、036 绘制及战斗基准、037 清单、039 包与审计、原版 resources.assets 元数据。build 复用 026 的邻接保护和 029 的差分记录。只更新 BC3 纹理块，前五级按保护区选择性写入，更小 mip 沿用 039。未改 Sprite 元数据、挂点和动画。

[五文件包](../artifacts/task040/package/) · [SHA-256 与分级块数](../artifacts/task040/build.json) · [重载和保护指纹](../artifacts/task040/review.json) · [姿态对照](../artifacts/task040/combat.json) · [逆差分](../artifacts/task040/undo-check.json)。S1/S2 的 resS 分别改动 198/194 块。120 个保护 Sprite 解码一致，B03/B04 配 F05 的发色、肤色基色和瞳色分别切换再恢复，26 个离线姿态与 036 基准相同，另有 H31 B03 三个待机与 039 相同。未验证真实过滤、动作过渡或 UI。回退直接选 039 包，或按 isolate 的校验方式在内存还原各流。可单独退回 039 同名 S2 流保留鼻梁，其他三文件哈希相同。逆差分仅回到 039，不能用于恢复原版安装。
