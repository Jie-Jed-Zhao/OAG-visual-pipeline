# Our Adventurer Guild — Visual Enhancement

> **私人脱敏归档 · CP001–CP020**
>
> 本副本保留 20 次提交的说明、顺序与时间。文中的历史提交 ID 和校验值对应原库。
> 可直接查看评审图及脱敏报告。标注“仅本地”的材料包含实机截图、游戏资源、安装包或运行记录。
> 代码里的 `__WORK_VOLUME__`、`__GAME_VOLUME__` 和 `__TOOLS_VOLUME__` 代表已隐去的卷。此副本缺少运行依赖和恢复材料，请勿用它部署、回滚或校验游戏。

本项目以 Agent Engineering 能力建设为首要目标：练习证据驱动调查、权限控制、环境隔离及可复核的工程协作。游戏视觉美化为次要目标，也是实践载体。项目仅用于个人学习及私人、非商业使用，不以公开发布或商业化为目标。

视觉目标是改善角色静态立绘与战斗动态形象，并研究两者的视觉一致性。

- 工作区：`__WORK_VOLUME__\OAG-Workspace`
- 游戏安装：`__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild`
- **[当前工程状态与 CP020 交接](docs/current-state.md)**　M4 选定 Task087 r01 私人便携包，实机装卸往返通过，冻结时为原版 A。见[使用、复核与维护交接](docs/checkpoint-020.md)。[CP019 美术生产基线](docs/checkpoint-019.md)仍以 Task082 为唯一后续生产父包。
- [历史调查记录](docs/discovery.md)：按任务保留当时的结论和授权，不作为当前执行许可。
- [操作边界](AGENTS.md)

**审图**　[通用外观](artifacts/task066/clean/index.md) · [职业衣装与武器](artifacts/task076/review/index.md) · [艾莉莎三稿](artifacts/task080/review/index.md) · [固定队员](artifacts/task082/review/index.md)

## 本地环境

2026-12-06 本地复核：CPython 3.12.10（基础解释器 `__TOOLS_VOLUME__\Python\Python312`），项目 `.venv`，UnityPy 1.25.4、Pillow 13.0.0。无需激活环境或修改 PowerShell Execution Policy，直接运行：

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
```

完整版本见 [运行依赖锁定记录](reports/task005/requirements-lock.txt)。后续安装仍需明确授权，且一律安装到 `.venv`；不修改系统 Python 或全局依赖。虚拟环境不纳入 Git。

## M0 当时的范围与关闭记录

**M0 工程开发已完成；Supervisor 已确认 Closure 001、002 通过。CP003 成功创建且核验通过时，M0 正式关闭生效。M1 尚未启动。** 已完成两个 Unity 资源快照的对象级调查、跨文件脚本关联及 Watchdog 验证。Human 和 Supervisor 已确认 Task 007 原生自定义立绘通过原定 M0 PoC 范围内的游戏内人工验收。

CP003 在 CP002 `4772fbb` 基础上纳入 Task 006、Task 007 及工程状态整理，实际提交身份以 Git 中消息为 `chore: checkpoint M0 deliverables and M1 handover (CP003)` 的提交及执行核验结果为准。原始证据保留。未开展反编译、原始资产导出或运行时注入。历史调查授权不自动延续到 M1；以 [AGENTS.md](AGENTS.md) 和新任务明确授权为准。

[CP003 清单与关闭条件](docs/checkpoint-003.md) 列出已批准的 27 个精确路径、保留本地的输出及 M1 交接条件；提交失败或核验不一致时，M0 不视为正式关闭。

外部许可信息来自人工提供的调查摘要，本轮未联网复核；它们不构成无条件的修改、反编译或分发授权。详见调查记录。
