# CP018 ｜ 通用外观与职业美术联合生产冻结

2026-12-27 · M3-4 · 人工离线美术接受，Task077 代表性实机 PASS，安装已恢复原版 A。父检查点 [CP017](checkpoint-017.md) 提交 `4b5db0ad1220ae4af887658cdf03bdf9f61d731d`。本次仅在本地提交，未向 GitHub 或其他远端推送。

## 后续生产父包

唯一生产父包为本地 **artifacts/task076/package/**。六件身份为 `1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444`。先取每件 SHA-256，再按文件名排序，将文件名到小写哈希的映射以紧凑 JSON 编码并取 SHA-256。

| 文件 | SHA-256 |
|---|---|
| resources.assets | `0389c581ea0844785100144f35f739b33b30166555737b8e8bd2eecc23f4fe25` |
| resources.assets.resS | `3d6539f79501d40850c929e864cce01b640e8c0c3ad0f9fdef6da50b9fa72ea2` |
| sharedassets1.assets | `485e376332984e0970f10589120ed54e1f48470292b69d4a0796ff5fd6e6bd1e` |
| sharedassets1.assets.resS | `7baa8193745fba4de4c792ee1ed80d92edb50ad2208be13f3e97a81e098daf82` |
| sharedassets2.assets | `432e09052ad706412ec3dffc9bfd6c5b2fe8b31f10f50b295d472b496b73fd2d` |
| sharedassets2.assets.resS | `8109302e8c0ca7f4b4169125c2543a9745973a9b192b0e4cf487efb05b7a9ff4` |

三个序列化文件及对应资源流必须从同一个包加载。保留 Task064 女法师 B 的 8 处网格修正，勿替入安装目录的原版配套文件。审图合成、试稿和首轮包均不可作生产父包。

## 冻结范围与美术判断

- **P0 通用外观**　继承 CP017 全部已接受决定。男脸 14、女脸 14、男发 27、女发 29、男须 14，静态槽 98/98。男性备用光头独立计，MB00 无须不占槽。
- **P1 职业外观**　[盘点](task072.md)覆盖 27 个职业记录。男女静态与战斗各 54 套，四组附件为忍者面罩、龙骑头盔、银辉头盔和魔巫女帽。保留已接受的首件，包括男盾卫、女盗贼、男弓手和女法师。073 保留女牧师和女主教，074 联动校正女圣者手部、衣袖和两层肤色，074-R1 采用大礼披肩 C。075 交付其余 47 套静态、50 套战斗及附件。076 对 12 职 24 套立绘定点修正，其中 20 套同步战斗，共涉及 24 主图、2 前景与 178 战斗件。详见[逐职业取舍](task076.md)、[台账](../reports/task076/ledger.json)和[本地对照](../artifacts/task076/review/index.html)。
- **统一方向**　轻盈、精致、协调的幻想 RPG 插画。保持角色、画风和情绪辨识度，检查三分之四透视、颅形、发流与重力、组件接合和负空间，明确衣甲承接、材质与职业特征。静态和战斗相互呼应，战斗保留原 Q 版。
- **位阶可读性与轮廓层级**　按制作分类，T1、T2、T3 分别为 7、12、8 职。以[制作指南](class-art-production-guide.md)的同尺度对照检查 Class Tier Readability 与 Visual Mass and Silhouette Hierarchy。缩小后仍应看得出位阶。女主教是 T2 重点参照，圣者 C 是宗教 T3 参照。拳士和剑术高手以克制的轮廓、剪裁和工艺表达精熟。职业各有侧重，位阶不推定游戏解锁路线。

## 实机边界与武器决定

[人工记录](../reports/task077/runtime-acceptance.json)与[部署及恢复](task077.md)分开核验。人工观察到游戏运行、角色立绘和编队界面正常，衣装与通用外观融合满意。选择目标职业即可预览战斗外观。代表性攻击、受击与弓手反应射击特写中的面部显示正常。实战武器、盾牌有区别于木质感默认件的外形，未见阻塞性视觉或功能缺陷。

[武器调查](../reports/task076/weapons.json)区分 13 个序列化默认部件与 89 件 BaseWeapon 对应的 75 套组合、162 个独立装备 Sprite、74 个共件联检组。默认件不能确定实际装备外形。离线按挂点替入仅供诊断，实机观察支持样本中的外形差异。**独立装备已调查并决定保留**，不计作本轮新绘产量，不启动全量武器生产。具体可见缺陷另凭证据决定。

**CAVEAT**　人工存档无法覆盖所有职业、进度、装备与动画。预览不覆盖所有实际转职状态。远距 mip、不同 UI 缩放、头饰与发须显隐、特殊挂点、09 AttackAlt、龙怒及个别零权重顶点的离线投影仍有观察边界。保留[075 例外](../reports/task075/exceptions.json)和[076 例外](../reports/task076/exceptions.json)，不据离线强制叠加或静态姿态推断实机故障。

## 生产链与本地恢复

| 阶段 | 六件身份 SHA-256 | 从本级回退 |
|---|---|---|
| [CP017 / 070](task070.md) | `1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11` | 沿用 CP017 十级清单 |
| [073](task073.md) | `47e48c73eecf617fd81bfa4b737ed9ef07c99476a71e5d8fa7b5b3af2cd22556` | colors.undo.zlib → 070 |
| [074](task074.md) | `0233c48e07509868ba56f613e55847e122de87d06e19b1f96710e4cbb9bc5d50` | undo.zlib → 073 |
| [074-R1](task074-r1.md) | `995bb2ab86fd9281c6b42cb57d47fad3fb8a2bd31f542289fbd6a6985275e9b8` | undo.zlib → 074 |
| [075](task075.md) | `66349412f7cffe03e53d13ebbabd6f6121ee0d1256f8e97d112f41897a134c1c` | patch 和 patch2 → 074-R1 |
| [076 / CP018](task076.md) | `1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444` | patch → 075 终版 |

- 保留各级 `artifacts/task<编号>/package/`、原稿、审图、逆差分和对应报告。073 逆记录为偏移加 8 字节，074 和 074-R1 为偏移加 16 字节。075、076 为偏移加旧、新各 8 字节。保留差分旁同名 JSON。[冻结证据](../reports/checkpoint018/evidence.json)的 `verified.recovery.patchSHA256` 列明 65 份差分，`localReportsSHA256` 标出只存本地的必要报告。更早的十级构建与 21 份逆文件见 [CP017 证据](../reports/checkpoint017/evidence.json)。
- **075 选版**　[首轮](../reports/task075/iteration1/build.json)和[终版](../reports/task075/build.json)都直接从 074-R1 回放。首轮用 patch，终版按[修订表](../reports/task075/revision.json)为指定的 11 张纹理选 patch2，其余选 patch。最终 resume.patches 漏列 `S1:85`，应按构建表计 26 张，保留 `artifacts/task075/patch/S1_85`。076 只接 075 终版。074 的 resume 记录的是当时的指南，现行 075 版已纳入 074-R1 的轮廓标准，旧哈希保留。
- **安装恢复**　原版 A 与独立备份均为 6/6，身份 `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c`。原版 `resources.assets` 取自 `artifacts/task069/original/`，另五件在 `artifacts/task029/installation/original/`。保留 [077 清单](../artifacts/task077/recovery.json)、deploy 与 restore 批次日志、本地 [Stage A](../reports/task077/stageA.json)、[Stage B](../reports/task077/stageB.json) 和 [077 历史证据索引](../reports/task077/stageA-preservation.json)。两个批次分别验证写入归属与新进程回读，均无遗留安装操作。存档完整性只比各批次操作前后，恢复时五件一致，保留期间的游玩进度。未读取实时存档。
- Git 保留源码、工程报告、验收与证据摘要。生产资产、备份、差分、私有日志及大型诊断索引仅在本机。单独克隆 Git 无法还原生产包或安装。旧脚本中的 HEAD、阶段和权限均有历史语境，勿重放生产或部署。

## 只读复核与下一阶段

在原工作区根目录用主机 PowerShell 执行。核验入口检查实际文件与历史摘要，在内存中重放差分，不再生产、部署、恢复或读取实时存档。提交号由本地历史查询。

```powershell
git log -1 --format=%H -- reports/checkpoint018/evidence.json
.\.venv\Scripts\python.exe -B -X utf8 scripts\checkpoint018_verify.py
```

下一优先级为 P2 叙事与特殊角色。Alissa、Daryl、Misasa、Selene、Elan 和其他已证实角色可作为后续线索。人工接受角色转职后专属叙事立绘保留原有身份和默认外形。逐人确认是否有专像及其显示路径，不预设具名角色均有专像。本次未启动 P2。
