# Task 006 跨文件引用证据

正式运行：`d8db201baf524edc8fec83ed2f5c16cd`（仅本地）。此前 `f27d222d624447f087a234a994e8a9b8` 为初步运行，保留，不作为最终精简候选列表。

| 报告 | 内容 |
| --- | --- |
| summary.json（仅本地） | 输入哈希、基线来源、覆盖率、Beard00 目标、只读访问记录 |
| monoscripts.json（仅本地） | 3,962 个 MonoScript 的文件+PathID、类名、命名空间、程序集名 |
| mapping.json（仅本地） | 4,247 条实例到脚本映射；未匹配数 0 |
| appearance.json（仅本地） | 25 个候选脚本类型、已知实例、同物体组件、祖先关系、8 组显示层级 |
| local-graph.json（仅本地） | 有文件身份的节点与基线可复核引用边；保留未解析外部边 |
| monitor.json（仅本地） | 双进程退出码、资源指标、报告哈希 |
| [validation.json](d8db201baf524edc8fec83ed2f5c16cd/validation.json) | 20 项合成与报告校验，无游戏输入测试 |

仅实际读取 globalgamemanagers.assets，resources.assets 的关系来自已验收 Task 005 报告，没有再次读取资源或 DLL。输入文件版本混用风险以两份输入 SHA-256 标注；本轮未重新哈希 resources.assets 当前磁盘内容，因此结论严格针对 Task 005 快照与本轮 globalgamemanagers 快照的关联。

复现（会创建独立运行目录）：

```powershell
.\.venv\Scripts\python.exe -I -B scripts/run_inspection.py --task006
.\.venv\Scripts\python.exe -I -B scripts/test_crossfile.py reports/task006/<本次run_id>
```

可复核链（R = resources.assets，G = globalgamemanagers.assets）：

- `R:18776 Beard00 --m_Script(FileID 1)--> G:2862 Beard`，命名空间为空，程序集名 Assembly-CSharp.dll（仅读取名称字符串）。
- `R:7527 BardClass_Female --m_Component[3].component--> R:22136 --m_Script(FileID 1)--> G:1139 AppearanceManager`。
- 同一 `R:7527 --m_Component[2].component--> R:22703 --m_Script(FileID 1)--> G:468 BattleCharacter`。
- 同一 `R:7527 --m_Component[1].component--> R:13197 Animator --m_Controller--> R:1453 AnimatorController BardClass_Female`。
- `R:6108 Ebene 23 --m_Component[1].component--> R:16974 SpriteRenderer --m_Sprite--> R:1998 Sprite Ebene 23`；同一 GameObject 的 `m_Component[2].component` 指向 `R:21868 --m_Script(FileID 1)--> G:1440 UnityEngine.U2D.Animation.SpriteSkin`。

这些链证明资源中有对应类型及结构绑定，不证明运行时执行、不确定组件自定义字段，也不证明该层级生成静态立绘。SpriteRenderer 统计包括状态特效、阴影及底座，不能当作人体部件数。引用图来自已记录的部分结构类型，缺失边不能解释为不存在关系。
