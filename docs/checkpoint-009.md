# CP009 首件工程交接

父提交为 CP008 `0789da8abed7189b74adc93d86e5ec5e87abbea7`。进度与验收结论见[当前状态](current-state.md)。本页说明脚本如何衔接、哪些证据可以复查，以及为何仅凭 Git 检出无法重建美术成品。

## 证据和范围

[脱敏摘要](../reports/checkpoint009/evidence.json)取自 Task023 清单、Task024 装配记录、Task025–026 构建记录和 Task026 部署前后本地记录。R、S1、S2 分别指 resources.assets、sharedassets1.assets、sharedassets2.assets。Sprite 以容器和 PathID 联合识别。补丁写入对应的外部 .resS 流。

- **调查**。[task023_inventory.py](../scripts/task023_inventory.py)检查 R 和 S0–4，以引用、挂点和路径分类。去重得到 499 张立绘、2,658 张战斗候选，涉及 167 张纹理。独立武器库、状态特效和其他加载路径未穷尽。54 套职业外观共用动态头图和挂点相对路径，身体与完整骨架不能据此通用。
- **装配**。[task024_save.py](../scripts/task024_save.py)按本作样本读取 NRBF 记录和引用，不加载游戏程序集。以已招募关系及资源 ID 选定男性盾卫。对象号 636 只适用于该样本。[task024_assemble.py](../scripts/task024_assemble.py)按 UI 层级、颜色、网格和图集复原立绘，按挂点、绑定矩阵和顶点权重装配待机与剑盾。13 个静态层、32 个待机 Renderer 中含 16 个蒙皮身体件。禁用蒙皮的对照出现持剑手脱位。另换 Hair_01 的实验单独标记。
- **试制**。[task025.py](../scripts/task025.py)把筛选后的美术稿按可见区域和三角形映射回分件，合入 Task021 Face01 v2，保留原有乘色。实际立绘和待机共 45 张中改变 28 张。攻击虹膜随 Face v2 带入，未计入待机统计。
- **返工**。[task026.py](../scripts/task026.py)以 025 的流、图像和双向补丁为输入，新增静动态 Beard01 两张和 19 张独立身体图。受击、攻击和攻击性施法各一张，吟唱 16 件中 12 件复用同轮廓配色，4 件手臂独立配准。保留头型与鼻唇耳部。短须允许网格内透明度变化，身体保留原 alpha。摘要中两轮 changedSpritesInSample 的比较基准分别为原版与 025，mipBlocksByTexture 按 mip0–2 顺序记录各轮新编码块数。026 的两条完整补丁均以原版为恢复终点。

## 恢复工作区

1. 在原工作区使用 `.venv\Scripts\python.exe -B`，保留断言。此次清点环境为 Python 3.12.10、UnityPy 1.25.4、Pillow 13.0.0、etcpak 0.9.15、texture2ddecoder 1.0.6。依赖安装及历史任务权限不随检查点继承。
2. Task023 需要对应版本的游戏、Task006 类名映射，以及本机 `reports/task013/{resources/sources,containers/sources,containers/instances}.json` 和 `reports/task020/deployment-proposal.json`。完整输出 `reports/task023/inventory.json` 留本机。Task024 还依赖 Task021 映射及 `artifacts/task022/package`。
3. **保留 Task024、025 的已有结果**。现场测试后 111 和共享自动存档哈希变化，三个其他具名槽未变。111 当前为 Hair_01、绿发、红眼、MEDIUM_EASTERN。原样本为 Hair23、白发、绿眼、PALE。Task024 与 025 直接读取当前 111 并校验原配置，现状下会触发断言。不要为复现覆盖存档。026 使用 `artifacts/task024/evidence.json` 的 appearance 快照，仍检查 111 文件在构建前后是否一致。025 和 026 会读取 024 脚本的指定源码段，修改分段标记时需复查调用方。
4. 025 另需 Task021 candidate-v2 的流和逆补丁、Task024 原图以及本地 portrait、battle 生成记录。026 需要 025 的 verification.json、package、两份 delta.zlib、两张 *-rgba.png，以及 026 的 armor、arms 两组 *-ref.png、*-v1.png 和 *-v1.json。casting 整身试稿弃用。原始参考、提示词、生成结果和费用回执均留本地。生成使用[已有 Gemini 工具](../scripts/gemini_image.py)与 google-genai 3.8.0，独立于离线构建。历史两轮分开估算约 NZD 0.14 和 0.21，按 1 USD 折 2 NZD 及未分类 token 补估，非账单。
5. 在后续获准的原版工作区副本中，运行 scripts/task026.py 重新构建，再用 [review](../scripts/task026_review.py) 比较三版短须和原版／候选全身，[actions](../scripts/task026_actions.py) 核对独立身体层，[tints](../scripts/task026_tints.py) 核对换色。后者还依赖本地 installation/original。脚本会刷新本地输出。仅复核现有成品时可直接将 `artifacts/task026/package` 两条流及 R、S2 的 delta.zlib 文件 SHA-256 与摘要比对。

## 现场与恢复

[task026_install.py](../scripts/task026_install.py)依赖未跟踪的本机 task017_installation.py，使用 Windows 进程检查及 ReplaceFileW。prepare 核对原版、备份，在副本模拟首条替换后中断及完整双流回退。deploy 逐文件替换，两个文件之间存在中间状态。restore 依赖本地 installation/recovery.json 和 original 备份，只接受已知哈希。遇到未知状态停止。检查点不授予再次部署许可。

历史部署、恢复和备份校验均通过。六张截图支持立绘、模型预览、发须与眼色变化、替代外观及其他角色抽查。受击时间短，Human 肉眼观察正常，未报告明显动画异常或报错。没有逐帧录屏，离线身体层不包含完整动画、运行时材质及所有遮挡变化。共享影响、装备与施法组合仍未全面覆盖。放大后可见发缘、盾纹和手甲的局部压缩损失。

[task026_close.py](../scripts/task026_close.py)依赖原始截图及该次安装日志，按一次现场记录归档。CP009 仅复核既有证据、备份和产物，没有再次执行安装操作。建议以 026 的同配置、同取景对照作为美术探索的参照，另行评价审美收益。
