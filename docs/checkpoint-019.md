# CP019 ｜ M3 角色美术本地冻结

2026-12-28 · 父提交 [CP018](checkpoint-018.md) `3b1787b7365a70cb5a320069c6beac8d20441baa`。Human 确认离线验收和代表性实机验收通过，并确认 Mira 已独立复核 Stage B。M3 美术生产收束。私人安装与卸载仍待单独规划，整个项目尚未交付。本次只在本地提交。

## 生产包与现场

**唯一后续生产父包**为本机 `artifacts/task082/package/`，整体 SHA-256 为 `2f10ec67103266f8c3bd6ac2093641a951f3d9834fdf629a3f7458d603854d0e`。每件先取小写 SHA-256，再将按文件名排序的摘要映射编码为紧凑 JSON 并取 SHA-256。三个序列化文件分别配合同一包内的资源流。

| 文件 | SHA-256 |
|---|---|
| resources.assets | `0389c581ea0844785100144f35f739b33b30166555737b8e8bd2eecc23f4fe25` |
| resources.assets.resS | `3d6539f79501d40850c929e864cce01b640e8c0c3ad0f9fdef6da50b9fa72ea2` |
| sharedassets1.assets | `485e376332984e0970f10589120ed54e1f48470292b69d4a0796ff5fd6e6bd1e` |
| sharedassets1.assets.resS | `7baa8193745fba4de4c792ee1ed80d92edb50ad2208be13f3e97a81e098daf82` |
| sharedassets2.assets | `432e09052ad706412ec3dffc9bfd6c5b2fe8b31f10f50b295d472b496b73fd2d` |
| sharedassets2.assets.resS | `61659825b78c45cc3940a963aaf3d7021aa269a0b727a8b76c12342f1dbc5518` |

**实装为原版 A**，安装与独立恢复源各 6/6，整体 `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c`。核对了 Task083 的部署、正常恢复、逐件归属和两个独立回读。两批各 27 项日志匹配，无未完成操作或残留暂存。存档保护只引用已留存的当次操作前后一致结论，保留游玩进度。冻结时没有读取实时存档。

## 冻结范围与验收边界

- **P0**　继承 CP017、CP018 的静态 98/98，男脸 14、女脸 14、男发 27、女发 29、男须 14。男性备用光头单列。
- **P1**　沿用 27 职，男女静态与战斗各 54/54、四组职业附件。保留独立武器及历次选稿，尤其是 Task064 女法师 B 的 `R:3001` 八处网格修正。实读 178 顶点、198 三角形。历史范围与决定见 [CP018 证据](../reports/checkpoint018/evidence.json)。
- **P2**　[盘点与显示边界](task078.md)中只纳入下表六张日常静态专像。[Task079](task079.md) 的 A 稿是工艺首件，未进入正式生产链。[Task080](task080.md) 对照三稿，Human 选 B。[Task081](task081.md) 从 CP018 写入 B。[Task082](task082.md) 再统一完成五张，艾莉莎的完整压缩数据逐字节保留。无印记版保留原事件逻辑。未扩包，未新增剧情表情、事件图、战斗小人或转职专像。

| 编号 | 角色与状态 | S2 入口 → 包装 → Sprite → 纹理 |
|---|---|---|
| 01 | 达瑞尔 | 10937 → 10725 → 1631 → 435 |
| 02 | 弥砂莎 · 有印记 | 9089 → 10728 → 1598 → 418 |
| 03 | 弥砂莎 · 无印记，事件入口 | 10282 → 10727 → 1776 → 518 |
| 04 | 塞琳 | 9131 → 9134 → 2291 → 802 |
| 05 | 艾兰 | 10944 → 10726 → 2313 → 816 |
| 06 | 艾莉莎 · B | 9040 → 10724 → 1562 → 400 |

[离线总览](../artifacts/task082/review/overview.png)与[三列对照](../artifacts/task082/review/index.html)仅留本机。Human 已接受五人六图。Stage A 的 `RUNTIME_NOT_TESTED` 是部署完成时的状态。[后续 Human 反馈](../reports/task083/runtime-acceptance.json)确认代表性实机效果优于原版，立绘偏糊，接受现状，暂不返工。清晰度根因未证实。没有逐人、逐界面、逐职业和状态的实机清单。达瑞尔与弥砂莎另有 AA 对应资源，运行时优先级未知。历史职业预览观察不能证明专像切换或全部战斗路径。

## 恢复与复核

**工程差分**只在内存中逆向复算。两步仅改变 `sharedassets2.assets.resS` 中获准 BC3 块的后八个颜色字节。六张实读网格与遮罩、各自全部 11 级 Alpha、纯透明块、mip 7–10 和白名单外字节均保持。Task081 的 135 项中有 5 项预期像素变化，另 130 项与艾莉莎合计保护 131 项。两级均复算六件摘要，最后重读源包。

| 回退 | 差分及记录数 | 回退后六件身份 |
|---|---|---|
| 082 → 081 | `artifacts/task082/undo.zlib` · 140,700 | `dcdcd42fffc63b70f9d00eeca0c7704006949d67d94efa60065dce8d7af185ff` |
| 081 → 076 | `artifacts/task081/undo.zlib` · 24,057 | `1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444` |

**原版恢复**使用 `artifacts/task069/original/resources.assets` 及 `artifacts/task029/installation/original/` 中其余五件。仅在本机保留 [恢复清单](../artifacts/task083/recovery.json)、[Stage B 汇总](../reports/task083/stageB.json)、[批次交接](task083.md)及两批原始日志。`artifacts/task083/` 下的 `deploy-83b952095480430890e72497fbd7f4c2` 已由 `restore-5c2efe039efe4e5884f0c154de5441d7` 结清。旧 Task083 工具绑定 CP018、原工单及单次批次，禁止重放，不能直接当作一键安装器。

**本地依赖**　原工程根、项目 `.venv` 中已有的 Python 3.12、UnityPy、Pillow、texture2ddecoder，以及 Git。保留 076、081、082 的完整包，两级差分与白名单，选稿、包内回读 PNG、078 清单及 083 私有记录和历史脚本。详见[冻结证据](../reports/checkpoint019/evidence.json)中的 `localSHA256`、`verified.production` 和 `verified.task083`。带个人路径的入口、部署记录、大型索引和美术材料不入库。单独克隆 Git 无法重建生产包或原版备份。

在原工作区根目录用主机 PowerShell 只读复核。沙箱严格解析根路径曾返回 WinError 5，须保留路径与文件标识检查。核验器直接读取五组六件，不调用安装入口。自身提交号通过历史查询取得。

```powershell
git --no-optional-locks log -1 --diff-filter=A --format=%H -- reports/checkpoint019/evidence.json
.\.venv\Scripts\python.exe -B -X utf8 scripts\checkpoint019_verify.py
```

## Agent Engineering 经验索引

| 主题 | 复用要点与证据 |
|---|---|
| 受控选稿 | [080](task080.md) 固定画布、姿态和采样。[081](task081.md) 在 A/B 差异区对比回读，距 B 6.59、距 A 25.38，支持核对所选稿件。多处设计联动，不能归因到单笔。 |
| 角色差异 | [082](task082.md) 各自保留挑眉、遮眼、半睁眼与正视。弥砂莎共用设计，两版独立渲染，仍保留 6,836 处原有 Alpha 差异。 |
| 颅骨与发流 | Human 确认“颅骨结构与发流必须相互契合”。先看颅顶和太阳穴再排发根与重力，联查下颌和颈部。Task080 C 的头盔感及颈部硬阴影是[反例](task081.md)。 |
| 并行分工 | [四组绘制源与台账](task082.md)支持按角色并行准备，双状态由同一人维护，单一执行者统一合包。未测加速比或配额节省。 |
| 独立审图与误差相关性 | [压缩前后检查](../reports/task082/review.json)与新进程回读分开。共用模板、裁框或采样可能让多张图出现相似误差。建议交叉查看全幅、日常图、小像、深浅底与实机反馈。未测相关系数。 |

下一阶段建议先规划私人本地安装与卸载、原版保护、断点恢复、版本不匹配时的停止条件和最小保留清单。尚未启动。
