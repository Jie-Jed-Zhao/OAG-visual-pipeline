# CP017 ｜ General Appearance Production Freeze

2026-12-27 · M3 通用外观生产阶段冻结。父检查点 [CP016](checkpoint-016.md) 提交 `fddfb318183a0ac4dcbad9d7975c30fa378f8c66`。用 `git log -1 --format=%H -- reports/checkpoint017/evidence.json` 获取本次提交号。[冻结证据](../reports/checkpoint017/evidence.json)记录逐槽清单、恢复依赖及验收绑定。

## 后续生产父包

唯一父包为本地 **artifacts/task070/package/**，由 [Task071 交接](../reports/task071/handoff.json)指定。[Task070 完整清单](../reports/task070/summary.json)的 fullPackage 按文件名排序、紧凑 JSON 编码后 SHA-256 为 `1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11`。必须同时加载包内 resources.assets 网格及 resources.assets.resS 美术，保留 Mage B。

| 文件 | SHA-256 |
|---|---|
| resources.assets | `0389c581ea0844785100144f35f739b33b30166555737b8e8bd2eecc23f4fe25` |
| resources.assets.resS | `bb97f41106d2800587f7bea8b4cb22de8d29542516e6472d0d207529513f9670` |
| sharedassets1.assets | `485e376332984e0970f10589120ed54e1f48470292b69d4a0796ff5fd6e6bd1e` |
| sharedassets1.assets.resS | `8b3c674298684428ed33a8b1c2d4a684e80219b517755e29f32951407f3ae911` |
| sharedassets2.assets | `432e09052ad706412ec3dffc9bfd6c5b2fe8b31f10f50b295d472b496b73fd2d` |
| sharedassets2.assets.resS | `8109302e8c0ca7f4b4169125c2543a9745973a9b192b0e4cf487efb05b7a9ff4` |

## 验收边界

人工最终决定 **PASS**。离线通用静态槽 98/98，男脸 14、女脸 14、男发 27、女发 29、男须 14。MB00 无须不占槽。男性光头作为空发型触发的独立状态另记。保留已验收的男女普通头、职业首件与兼容战斗表现。

- 五官保持角色辨识度和情绪表达，沿用女鼻校准与共享 13、14 决策。男性共享款远眼与鼻梁局部交叠已接受。
- 发型沿用 Task056 C 材质、选择性高光、颅形与重力调整。按组件接合完整性和负空间完整性修正耳鬓与发根。FH32 使用 061 B，FH36 保留 063 双辫现状，旧提示关闭。保留最终胡须贴合及浓须遮挡取舍。
- [Task069](../reports/task069/stageB.json) 有代表性的实机检查中攻击与受击正常。暴露的男性光头问题由 [070](task070.md) 修正，S2:7526 切换 S1:1556 轮廓、1751 底色、2171 阴影。[071 人工实机反馈](../reports/task071/runtime-acceptance.json)确认光头表现正常。冻结以本次最终验收为准，历史待审记录保留。
- 已有审计覆盖 2693 项指纹，070 相对 068 仅上述三项改变，340 项战斗对照未变，18 项回归通过。实机未穷举组合。MH04 远距 mip、中间发层、胡须保护块、UI 缩放、动态遮挡、法师历史孤立图形及特殊消费者仅保留观察边界。菜单排序与逻辑编号可能不同。

## 本地复核与恢复

项目根目录运行 `.venv/Scripts/python.exe -B scripts/checkpoint017_verify.py`。只读核对最终包、原版安装及独立恢复源、CP016、工程证据、部署回读和十级构建清单及逆差分。使用既有回归与逆恢复结果，不重建生产包，不读存档。保留本地清单对应目录、逐级 package、build.json、undo、原画、审图和操作日志。Git 不含游戏资产或备份。

离线逆恢复 070 → 068 → 067 r3 → 065 → 064 每级六文件。064 → 063 单独用 resources.assets.undo 撤回八处四字节网格修改并校验原版配套哈希，五文件链经 063 → 062 → 059 → 058 r3 → 055 → CP016。勿混用 067 试版。

[安装恢复](../reports/task071/stageB.json)只用 Task029 原版五件和 Task069 独立原版 resources.assets。实际安装已恢复 A 6/6，身份 `829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c`。071 恢复前后五个存档摘要一致。勿重放旧部署，后续操作需另行授权。

## 未完成的 M3 范围

P1 职业服装装备已有 ShieldBearer、Rogue、Archer、Mage 首件，全职业与进阶职业覆盖待盘点。P2 特殊角色及附加资产待调查，保留 Daryl、艾莉莎、奥拉及其他叙事角色线索，资源实现未知。建议下一任务 Task072 先盘点职业装备与特殊角色资源，本次未启动。
