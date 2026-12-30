# Task020 — Hair_01 native integration

**2026-12-12 结项 · Hair_01 Vertical Slice 通过。** 原版已恢复，完整哈希与 A′ 视觉确认均通过。基线 CP005 `a3f483a9e106cac8deb2f4117328bc5ab5a8e31c`。

使用 Task019 已接受静态稿 1308／1488，以及最新动态 `dynamic-repaint-v2/1098_input.png`，保留动态边界瑕疵作为 provisional candidate。[输入来源](input-manifest.json)。没有新美术生成或资产再设计。

既有映射：Hair_01 S2:7487 → 立绘 1308／1488 → Atlas7040／Texture126；动态 Prefab3559 → Renderer6199／Sprite1098 → 直接 Texture50。两纹理不同，但同为 BC3、共用外置 stream。发色分别经 PortraitUI Image 与 HairMonoB Renderer 消费；高光、轮廓与肤色层不改。完整已有依据沿用 Task013、Task018，不重新调查。M0 的自定义整图导入不满足本任务要求；目前已验证的是 Task017 的单文件安装替换路径，不是官方 mod/override。

## 已验证候选

`artifacts/task020/runs/candidate-v2/package/sharedassets2.assets.resS`

SHA-256：`68bf128c27fa9335e10922082f9d1137ced6ca0d874d5551ceb1d0e4613b499f`

[重载合成对照](../../artifacts/task020/review/comparison.png)，右栏来自副本重载；不是游戏截图。[验证](runs/candidate-v2/validation.json)：8,227 个 RGB 半块，60,096 字节变化；原 alpha、七个非目标 Sprite 保护区、11,716 个序列化对象原字节保持一致。mip0–2 修改，mip3 及以下不变。完整逆补丁恢复原哈希已通过。

首次 candidate-v1 被旧 max32 视觉门槛拒收，无 package。Task020 的 candidate-v2 仅将视觉门槛改为记录，所有结构、越界和回滚断言保留；历史代码未改。最大单通道误差40、各纹理／mip平均误差2.99–4.68，作为临时工程候选接受，不声称最终美术通过。编码完成后的附加质量日志写入曾有路径类型错误；仅局部补写报告，未重复编码，详见 [quality-review](runs/candidate-v2/quality-review.json)。

## 精确安装申请与回滚

唯一拟替换文件：`__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data\sharedassets2.assets.resS`，451,186,736 字节。不替换同名 `.assets`、DLL 或其他安装文件。

原始及恢复 SHA-256：`a8ea7ec8feb9f6817ee977d7208079ed2e48a72795d901054a0753b9b4edc862`。
配套 `.assets`：`9e41da63b17a6536a1e7f8e1c3a74fff37efd0bd6554aae586fde7604405a285`。

现场原始备份已验证：`artifacts/task020/install-backup/sharedassets2.assets.resS`。[精确路径、空间及身份记录](deployment-proposal.json)。准备时只读进程检查未见游戏／Steam；实际部署前必须重新确认。

批准后：先确认一次性测试存档与原存档保护、Steam Cloud 情况；在游戏与 Steam 退出时，将候选复制到目标同目录的唯一临时文件，核对哈希后采用已验证 ReplaceFile 同卷替换，再核验安装与 companion 哈希。原始存档不直接编辑，不自动恢复存档，不自动改变 Cloud 设置。

结束测试并退出游戏／Steam后，独立恢复入口（无需 Agent 在线）：

```powershell
# 在项目根目录执行；默认仅核验，不写入
.venv\Scripts\python.exe -I -B scripts/task020_restore.py
# 获得本任务安装授权后恢复；拒绝未知安装哈希
.venv\Scripts\python.exe -I -B scripts/task020_restore.py --restore
```

恢复脚本使用验证备份生成同目录临时文件、ReplaceFile 替换、核对原始 stream 与 companion 哈希。脚本复用 Task017 进程检查。完成候选观察后应正常退出游戏和 Steam，等待同步结束，再运行恢复。若 Agent 无法继续，可用上面的独立入口。

## 游戏内验证方案与结果

选一个原生分层肖像的 Hair_01 测试角色，仅使用一次性存档副本。先拍原版A，保留相同发色／UI尺寸。部署后拍原生立绘、实际战斗精灵（编辑器预览仅补充），切换至少一种发色观察两端；保存到测试槽、退出重载，复核外观及无关组件。退出后恢复安装原文件，采集A′并核对保存状态。

用户确认 Hair_01 对应发型 20/26，男性原生立绘、动态预览、白色与红色发色、保存退出后重载和实战 Sprite 均通过。美术质量已接受。

## 现场进度

- 用户已授权仅在 `test-slot` 内执行游戏验证，并接受当前动态组件的局部美术瑕疵。磁盘上已确认存在 `test-slot.save`。三个既有具名槽和共享 `自动存档` 的 SHA-256 与 Task017 备份清单相同。五个槽的 SHA-1 均匹配各自的本地 Steam Cloud 缓存条目。云端状态待定，按正常同步可能发生处理。
- 已独立读取并核对安装资源、配套 `.assets`、candidate-v2 和 Task020 现场备份的完整 SHA-256，均与上列记录一致。首次主机进程复核发现 Steam 及 Steam WebHelper，恢复入口在写入前拒绝。已请用户提供原版 A 观察并正常退出游戏和 Steam。当前无安装替换、无游戏内候选观察。
- [部署入口](../../scripts/task020_deploy.py) 在 Steam 与游戏退出后再次运行独立恢复入口的只读检查，将游戏存档目录与该游戏的本地 Cloud 缓存备份到 Task020 工作区，保存 `preflight-*.json`，通过 Task017 的 ReplaceFile 机制部署并记录 `deploy-*.json`。接管时先确认实际安装哈希，再决定下一步。若已经是 candidate-v2，应继续人工观察或按恢复入口恢复。
- 用户已提交原版 A 截图（仅本地），归档与附件的 SHA-256 均为 `3b788b55a46d579bfc45f4a2bfb0fda6b32c0cb3c99bf58bd23d1424e62182ba`。画面显示外观编辑器的原生立绘与动态模型预览，发型 20/26、发色 `#FFFFFF`、胡须 2/15、五官 1/14。UI 序号记录对照条件，资源映射依据见前文。此 A 仅覆盖外观编辑器。
- 2026-12-10 00:00 NZDT，进程检查与独立恢复入口只读检查均通过，备份了该游戏的存档目录和本地 Cloud 缓存，共 10 个文件，详见部署前清单（仅本地）。部署日志（仅本地）记录同卷替换成功。部署后独立复核确认安装 stream 为 candidate-v2、配套 `.assets` 哈希匹配、临时文件已消耗，清单中 10 个源文件及备份的 SHA-256 全部匹配。
- 2026-12-12 战斗视觉证据来自本次对话的用户附件。画面右侧前排银甲骑士红发可见深色分束和亮部，未见明显错位。用户确认与其他角色画风兼容，未观察到非目标组件异常。附件未提供可读取的文件路径，工作区暂存文字观察，原图保留在对话中。
- 主机进程检查通过，恢复前确认安装为 candidate-v2。Task020 恢复脚本已执行，独立复核目标与原版备份 SHA-256 相同，配套文件匹配。恢复后核验（仅本地）显示 111、222、2222 未变，测试槽、共享 autosave、两个日志及 remotecache 有变化。部署前 autosave 备份已复核完整。五个存档均匹配各自本地云缓存条目，远端状态未知。未回灌存档。
- A′ 通过。用户观察到恢复后立绘发型细节减少，并明确接受。对话截图可见棕色头发的立绘与模型预览，原版 A 为白发，结论限于定性观察。截图原件留在对话中。
- A′ 后再次计算完整 SHA-256，安装目标与现场备份均匹配原版，配套文件匹配。三个原有具名槽及测试槽与恢复后记录一致。共享自动存档再次变化，SHA-256 为 `732077e365951288107e600cee9e934c14741aa5f0cc0f727865361990693357`。未直接修改或回灌存档。
