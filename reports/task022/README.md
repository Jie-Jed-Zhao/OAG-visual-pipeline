# Task022 · Hair_01 × Face01 · CLOSED / PASS

2026-12-14，用户确认联合组件游戏内验收通过，接受[现场记录](stage2.md)中未逐项确认的内容，不追加测试。安装资源已恢复原版。见[结项证据](closure-evidence.json)。图片、资源包、逆补丁及现场原始日志仅在本地工作区可用。

## 2026-12-13 离线验证 · CP007 `b30d357b41c4e0bb6ba528000bd373714cc65633`

[立绘与眼部](../../artifacts/task022/portrait.png) · [动态头部与战斗眼部](../../artifacts/task022/battle.png) · 四列从左至右为 Original、Hair-only、Face-only、Hair+Face。均由对应资源流重载合成。男性样本沿用 Task021，女性仅核验发型 1488。白发绿眼浅肤、红发蓝眼深肤为离线示例。立绘可同时看到发束层次和虹膜变化，战斗眼部变化较小，建议查看局部放大。保留 Task020 已接受的动态边缘瑕疵。

## 输入与实际改动

[Task020](../task020/README.md) 与 [Task021](../task021/README.md) 共用 sharedassets2.assets 的对象映射和 sharedassets2.assets.resS 的 BC3 数据。分别从 Task020 原版备份重放两份补丁，完整哈希均命中验收版本。Face v2 与 v1 在 Texture 119 外全流一致，含已验收动态眼部。

| 组件 | S2 资源链 | 纹理字节区间，左闭右开 | 实改块数 |
|---|---|---|---:|
| Hair 立绘 | 7487 → 1308、1488 → Atlas 7040 → T126 | 106021792–106720880 | 7922 |
| Hair 动态 | 3559 → 6199 → 1098 → T50 | 2204848–2292256 | 305 |
| Face 立绘 | 7468 → 2130、1896、2197 → Atlas 7018 → T119 | 103045136–103219936 | 665 |
| Face 动态 | 3343 → 11300 → 6114、5827 → 2364、968 → Atlas 7015 → T56 | 3340976–4040064 | 4 |

## 验证结果

- [字节证据](validation.json) 的 inputs 顺序为原版、Hair v2、Face v2、Face v1。四张纹理区间与其他 S2 流纹理无交叠，补丁字节与块交集均为空。原版上一次合入 60,096 + 3,355 = 63,451 个变化字节，无重编码。仅涉及 mip0–2，T56 仅 mip0。
- 配套 .assets 原哈希一致，11,716 个对象不变。四张纹理的 mip0–2 与对应单项候选逐字节一致。UnityPy/Pillow 重载 mip0 与 texture2ddecoder 解码 RGBA 完全一致。图集矩形含邻图，按网格屏蔽外部像素后，复核的 S2 图层仅表列八个 Sprite 有变化。眼部高光 1438、嘴部 T48、头部及 Body 保持原样。
- [装配证据](review.json) 使用 S1:2952 的同原点挂点、8797 的 resources.assets 头部三层及 S2 原生位置和排序。静态头部用 S1:1796、1862、2423。沿用 [Task013](../task013/README.md) 的颜色映射，分别改变发色、眼色和肤色含阴影，立绘、待机、攻击均有对应响应。受击和吟唱不消费眼色，联合图与 Hair-only 一致。未运行游戏，未验证完整 Shader、动画时序或联合实战表现。
- 从磁盘重读 联合候选（仅本地），SHA-256 为 `576f50c2c0b9c68b9277c59668d9d9185e2d9a8d82f17357bb0a07cc7c6ff08e`。重读 逆补丁（仅本地），逐项校验当前值并在内存恢复全部 451,186,736 字节，SHA-256 回到 `a8ea7ec8feb9f6817ee977d7208079ed2e48a72795d901054a0753b9b4edc862`。

项目根目录依次运行 `.venv\Scripts\python.exe -I -B scripts/task022.py` 和 `.venv\Scripts\python.exe -I -B scripts/task022_review.py` 可复核。后者只读安装目录中的头部模板依赖。无 Gemini 调用、安装写入、存档操作或 Git 提交。

后续受控部署、人工观察和恢复见 [Stage 2](stage2.md)。
