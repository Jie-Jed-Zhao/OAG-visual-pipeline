Task049 A · 主机游戏已关闭，5 个存档。安装未写。正在准备五文件核验与演练。中断先执行 .\.venv\Scripts\python.exe -B scripts/task049_install.py status，勿盲目部署。

2026-12-23T13:22:19.584814+00:00 预检通过，安装及备份 A、048 r2 T 各 5/5。trial-4a788064cf5b4ac4a20c49f0ec166b04/before.json。演练中，未写安装。中断先 status。

2026-12-23T13:24:27.654753+00:00 演练及 18 测试通过，安装仍 A。见 recovery.json。下一步 deploy；中断先 status，已知混合态关闭游戏后 restore。

2026-12-23T13:24:58.555513+00:00 deploy-57435b45dba446b0816d2cf788f7b151 逐项进度见 intent/done。中断先 status，未知状态停写。已知 A/T 混合态关闭游戏后执行 restore。

2026-12-23T13:25:40.850323+00:00 deploy-57435b45dba446b0816d2cf788f7b151 独立回读通过，T 已安装，等待人工实机及后续明确恢复指令。
阶段 A 完成。清单与独立读回已绑定 reports/task049/summary.json。下一步人工实机，勿重放部署。阶段 B 需后续明确指示，退出游戏后在工作区运行 .\.venv\Scripts\python.exe -B scripts/task049_install.py restore ，自动绑定当前存档并另起进程检查。

阶段 B 已获人工明确恢复授权。人工实机有条件通过，MB09 可见小缝待修，MB03/04 保留。主机 status 游戏关闭，T 与备份 A 各 5/5，游玩后 5 存档摘要 9a0491ee16a865f5e770ead091bfb708d0897b17cd2b3f625df995e9d531e2fc。下一步 restore，中断先 status，禁止重放部署。

2026-12-23T13:59:10.049567+00:00 restore-abf819b32f174ea68d060084cba5eba9 逐项进度见 intent/done。中断先 status，未知状态停写。已知 A/T 混合态关闭游戏后执行 restore。

2026-12-23T13:59:46.880719+00:00 restore-abf819b32f174ea68d060084cba5eba9 独立回读通过，A 已恢复。

阶段 B 完成。A 与备份各 5/5，伴随文件及游玩后 5 存档保护通过。见 reports/task049/stage-b.json 和 docs/task049-stage-b.md。人工实机有条件通过，MB09 后续必修。无剩余安装操作，停止，勿重放。
