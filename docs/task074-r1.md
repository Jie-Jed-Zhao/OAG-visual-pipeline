# TASK074-R1 · 圣者披肩

人工指出 074 B 的肩部气势弱于主教。本轮只改女圣者静态主层。CP017 仍冻结。父包 artifacts/task074/package 六件身份已实测匹配 0233c48e07509868ba56f613e55847e122de87d06e19b1f96710e4cbb9bc5d50。

## 审阅

先看 [01 两档界面](../artifacts/task074-r1/review/01-ui.png) 下排再看上排，随后看 [02 去背饰](../artifacts/task074-r1/review/02-mantles.png) 下排。A 原样，B 温和加宽但下摆短，C 大礼披肩，D 双层搭片。B、D 为压缩前试稿。A 与 C 分别从父包和候选回读。诊断遮罩仅近似分离同层背饰。

推荐 C。[可绘空间](../artifacts/task074-r1/space.png) 里青色表示网格内空区。以 520 单位画布估算，近肩外角从约 (120,441) 移到 (80,406)，内侧下摆垂至约 y=477。象牙白褶面向外铺开，红绒沿上臂下垂，远肩在合掌后仅露出窄翻面及垂片。未扩大躯干。D 的浅色下片在小图中削弱红白分界。C 的近肩和金色背饰仍能分开辨认，披肩遮住部分背饰下弧及上袖。主教双侧展开更宽，圣者靠斜向大色块与背饰形成礼仪感。仅服装能否压过主教待人工判断。

[03 发型与肤色](../artifacts/task074-r1/review/03-joins.png) 和 [04 接合](../artifacts/task074-r1/review/04-detail.png) 检查领口、胸宝石、肩扣、袖口、腕部与背饰。短发及长辫为两组装配样本。手势、胸前层次、袖型与头脸沿用父包。

## 验证和恢复

[计划](../reports/task074-r1/plan.json) 与 [审计](../reports/task074-r1/audit.json) 均限 R:3656，图集 R:18559，纹理 R:240。仅 resources.assets.resS 改动，序列化网格、UV、肤色两层、牧师、主教和战斗资源保留。独立进程重载，277 项保护指纹一致。两个肤色的手腕与合掌取样区分别逐像素一致，两组装配切换肤色均有 15977 个手部响应像素。mip 0–4 共 6961 个 BC3 块，570 个含 alpha 变化，邻居保护区零差异，无跳块。主层无网格外泄，压缩后最大 alpha 误差 31/255。未测试运行时过滤与游戏 UI。

[构建记录](../reports/task074-r1/build.json) 对应 artifacts/task074-r1/package 六件身份 995bb2ab86fd9281c6b42cb57d47fad3fb8a2bd31f542289fbd6a6985275e9b8。回退直接选用未变的 074 父包。verify 在内存用 undo.zlib 解压后的每条 <Q16s 偏移与原块还原流，核对父包哈希。无需写回历史包。

[阶段记录](../reports/task074-r1/resume.json) 保存中间件校验。项目根目录用 .venv\Scripts\python.exe -B -X utf8 scripts/task074r1.py 分进程按 survey、build、verify、views 执行。已有成品只需 verify 再 views。build 含试稿重绘，已有不同候选会拒绝覆盖。脚本复用 074 的编码和审计。未部署、未访问存档、未写 Git 或检查点。离线技术通过，美术待审。[生产指南](class-art-production-guide.md) 已加入三尺度检查，可按批推进，角色体量仍须逐职业判断。未启动后续任务。
