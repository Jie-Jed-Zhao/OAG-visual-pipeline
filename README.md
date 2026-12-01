# Our Adventurer Guild — Visual Enhancement

本项目以 Agent Engineering 能力建设为首要目标：练习证据驱动调查、权限控制、环境隔离及可复核的工程协作。游戏视觉美化为次要目标，也是实践载体。项目仅用于个人学习及私人、非商业使用，不以公开发布或商业化为目标。当前处于 Discovery / EDA。

视觉目标是改善角色静态立绘与战斗动态形象，并研究两者的视觉一致性。

- 工作区：`__WORK_VOLUME__\OAG-Workspace`
- 游戏安装：`__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild`
- [调查记录、证据与下一步方案](docs/discovery.md)
- [操作边界](AGENTS.md)

## 本地环境

使用现有 Python 3.12，通过标准库 `venv` 创建项目 `.venv`。无需激活环境或修改 PowerShell Execution Policy，直接运行：

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
```

后续获准安装的项目依赖一律安装到 `.venv`，不修改系统 Python 或全局依赖。本轮不安装第三方包。虚拟环境不纳入 Git。

## 当前范围

仅建立本地文档、Git 和隔离环境；尚未进行资源解析、导出、反编译、游戏修改或运行时注入。未经明确授权，不上传远程仓库或向外部服务上传游戏资产、程序集。

外部许可信息来自人工提供的调查摘要，本轮未联网复核；它们不构成无条件的修改、反编译或分发授权。详见调查记录。
