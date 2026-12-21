# CP013 ｜ 首批通用外观组件及工程质量加固

父基线 [CP012](checkpoint-012.md) `2e2e466396e760f0f5cbe86361ce722fe1beb70b`。M3 IN PROGRESS。Human 与 Mira 有条件通过首批试生产。冻结内容为本批候选身份、已验证的局部修正和工程工具。全局画风、全部生产工艺及全量生产放行仍待决定。

## 产品与现场证据

| 原生组件 | 男 | 女 |
|---|---|---|
| 发型 | H01、12、24、29 | H04、15、26、32 |
| 五官 | F03、05、06 | F02、08、10 |
| 胡须 | B02、04、09 | — |

- Task035 首轮外审通过 9/17，Task036 保留九件并返工八件。见[对照及生产说明](task036.md)。[Task037](task037.md) 现场确认攻击、受击动画正常，绿色尖须暴露附着问题。
- Task038 结合现场及数据库识别绿色组合为 H31、B03，五官 F01/03/05。B03 的后续修正不另计计划数量。界面序号详见[复验卡](task041.md)，B04 上卷须的 5/15 为推断。保留 [Task039](task039.md) 的双眼与唇线校正、B03/B04 定位和 [Task040](task040.md) 的共享男性鼻梁及 B04 近翼修正。只采用最终包。
- Task041 针对性现场复验通过本次有条件验收。认可已观察的自由组合、染色、双眼大小和高度、鼻眼空间、须口附着与实际 UI 中的风格协调性。未穷举角色、组件、动作或运行环境。Task037 的动画确认不外推为 Task041 全量重测。
- 遗留观察项包括男性鼻部轻微偏向远侧、部分胡须错位、女性 H04 后发厚重、未适配发型与新头部衔接差异、部分女性五官动静态气质差异、序号映射不完整及旧组件兼容性边界。

## 复现与质量

[核验摘要](../reports/checkpoint013/evidence.json)记录原版、阶段包、最终包及六份绑定记录的 SHA-256。Git 保存工具与轻量证据。原生资源、候选、图像、存档与备份均留在本地。保留根目录 .venv、原版游戏及目录结构，沿用 CP012 依赖。另保留 artifacts/task035、036、037、039、040、041、042，含图层、角色配置、包、逆差分、检验图、构建及部署记录。仅 Git 检出无法恢复这些资产。

1. 在获准的独立工作副本中才可复建。035 的 task035_probe、paint、build、check、audit、review 依次执行，036 通过 task036_run.py 分阶段重建。两者都从 CP012 构建。审计使用当时 111 存档快照，后续存档覆盖统计可能不同。脚本会写同名产物。
2. Task039 基于 036，Task040 基于 039。两次离线逆差分只回各自父包。最终 [Task040 五文件](../artifacts/task040/package/) 已包含 CP012 和全部批次变更，无需重新叠加旧图集。
3. [Task042 及补充整改](task042.md) 收录 R01 日志与恢复解耦、R02 独立目录重试、R03 构建及父子包与审计绑定、R04 时序交接、R05 资产排除、R06 历史诊断导入保护。保留 task028_mesh_diagnostic.py 与 test_task042.py。勿在历史目录执行 --rebuild。017 的历史云存档检查需本地环境变量 OAG_STEAM_USERDATA_ID，当前五文件部署和恢复不需要账户信息。
4. 本次复跑 `.\.venv\Scripts\python.exe -B scripts/test_task042.py`，12 项通过。复核 039、040 包与六份绑定记录、五张审阅图。沿用既有 98/120 项保护指纹、各 26 张离线姿态、25 组须口与全尺寸隔离恢复记录。模拟 I/O 故障与复制中断，未模拟断电。未重新进行生产或游戏内测试。历史 snapshot、restore_trial 脚本要求安装仍为 Task041，原版状态不运行。

## 原版恢复与后续部署

CP013 实测起点为 Task041。游戏关闭，核对清单与 [Task029 原版备份](../artifacts/task029/installation/original)，用 Task041 restore 恢复五项，再独立 check 确认 Original。保留 [037 清单](../artifacts/task037/installation/recovery.json)、[041 清单](../artifacts/task041/installation/recovery.json)及 task042/latest.json 指向的六组 bound.json 与对应图片。

后续获得部署授权并确认游戏关闭后，在仓库根目录分步运行。每步都须成功，核对返回状态和摘要中的完整哈希后再继续。不要重新 prepare。

```powershell
.\.venv\Scripts\python.exe -B scripts/task041_install.py check   # Original
.\.venv\Scripts\python.exe -B scripts/task037_install.py deploy
.\.venv\Scripts\python.exe -B scripts/task037_install.py check   # Joint candidate
.\.venv\Scripts\python.exe -B scripts/task041_install.py deploy
.\.venv\Scripts\python.exe -B scripts/task041_install.py check   # Task041
```

完整 037 是 041 部署前提。若第二阶段预检失败，安装可能仍在 037。游戏关闭且具备恢复授权时，用以下入口处理已知原版、037、041 文件及其中断混合状态。未知哈希或备份异常立即停止，勿启动游戏。

```powershell
.\.venv\Scripts\python.exe -B scripts/task041_install.py restore
.\.venv\Scripts\python.exe -B scripts/task041_install.py check   # Original
```

下一阶段建议先做一个职业的装备遮挡和动作共享检查。通用组件继续按不同脸型、发际线、胡须、深浅染色交叉抽样，以完整头部和正常 UI 尺度复核，保留人物气质差异。
