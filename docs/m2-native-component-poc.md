# M2：原生组件替换 PoC（CP005）

Task013–016已获工程阶段验收，Task017现为CLOSED — PASS。本记录汇总既有证据，不开展新调查。目标是工程可逆性，不是最终美术品质或完整M2关闭。

| 阶段 | 已确认结果 |
| --- | --- |
| Task013 | PortraitUI按Character参数向UI Image分层赋图／着色；AppearanceManager实例化发型、脸、胡须Prefab。Beard01同时引用S2:1422立绘Sprite和S2:2769战斗Prefab，后者Renderer指向S2:1067 |
| Task014 | 还原1024×1024立绘逻辑画布和37×25战斗组件；mesh覆盖及Atlas uvTransform正确定位。两组件轻量RGB修改保持alpha，双发色离线预览及独立BC3解码核对通过 |
| Task015 | 在副本内只改BC3 RGB半块，alpha／元数据不变；mip0修改153块、918字节，559／123目标像素变化。11,716个序列化对象原字节一致，26个非目标图集Sprite保护检查通过；完整回滚哈希匹配 |
| Task016 | UI sizeDelta不等于屏幕像素。经mesh footprint、其他Sprite的2 texel采样保护及黑色块限制，增加mip1／2诊断：108块、648字节。mip3及更小层不改，不能为可见性牺牲隔离 |
| Task017 | 只临时替换获批的一个.resS；用户观察原生立绘及编辑器模型目标变化；恢复后A′外观复原、安装完整哈希复原、全部4个.save字节未变。没有直接编辑或回灌存档 |

S2代表sharedassets2.assets。样本图集为S2:7012，Texture2D为S2:101；两组件共享纹理流但不是同一个Sprite。动态材质为Shader Graphs/Dissolve，发色通过SpriteRenderer.color输入；不能要求输出精确测试RGB。

条件LOD估算必须将完整1024逻辑画布映射到实际屏幕像素，而非用约115×78图集区域除以整个UI尺寸。运行时Canvas、投影、Shader导数及采样覆盖仍有限制。

## 决策边界

已证明这个样本的“提取→离线修改→最小副本写回→人工加载观察→原始恢复”路径可行。没有证明通用PNG无损写回、任意组件替换、实战动画、跨分辨率或长期稳定性，也没有独立解码测试角色的保存资源ID。

可复用脚本归档于scripts/task013_*至task016_*。这些是当时的有限任务脚本，不是安装即用工具：依赖已有项目环境、精确游戏版本、原始资源以及本地排除的历史证据；固定输出会拒绝覆盖。不要在恢复会话中盲目执行它们，不自动获得游戏读写或新依赖安装权限。

Task017部署／备份脚本含本机账户绑定，继续保留本地，不纳入本checkpoint。完整本地报告、原始机器证据及副本亦保留原位；CP005中的[脱敏结项证据](../reports/task017/closure-evidence.json)和[报告](../reports/task017/README.md)供交接使用。
