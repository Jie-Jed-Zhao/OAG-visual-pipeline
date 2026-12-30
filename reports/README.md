# Checkpoint 002 证据选择

此目录仅保存元数据、依赖记录与运行诊断，不包含游戏原始资产或程序集。历史文件不删除、不改写。

- `task005/`：保留完整首轮证据及安装/诊断记录，作为回归基线。`objects.json`（约 4.57 MB）和 `references.json`（约 7.49 MB）是唯一纳入版本管理的完整对象/引用列表。
- `harness-maintenance001/tests-a363162a56dd44e9ac22097a8e59bb3b.json`：正式 5 项验收摘要；其列出的 6 次 Worker 运行各保留 `monitor.json`。
- `harness-maintenance001/regression-33fbe7c798f74adbb69745df6f443ebb.json`：回归比较结果及基线哈希；对应运行保留 `monitor.json`、`summary.json`。
- `harness-maintenance001/d30df591c3964ac699a725f9bbb55092/`：保留 `monitor.json` 和 `stderr.log`，支持并发握手 PermissionError 的诊断记录。

回归运行中的 objects、references、appearance-evidence、fields、externals、errors 共 6 份报告，经本次本地 SHA-256 比较，与 task005 基线逐字节一致，总计 12,133,165 字节；不重复提交。其预期哈希已记录在回归 monitor/report 中，可与已提交的原始基线核对。

其余重复试跑结果、PID/token 握手文件及冗余控制台输出只保留在本地、未跟踪。它们不是凭据，亦无需充当长期证据。没有为隐藏它们而删除文件；新运行仍需人工选择证据纳入 Git。

根目录人工诊断文件（包括 `运行结果.txt`、`任务运行结果.md`）不属于正式交付物，不纳入此基线。建立本 checkpoint 时未发现 `运行结果.txt`，未执行删除；现有 `任务运行结果.md` 保持本地未跟踪。

`.gitattributes` 对 reports 禁用换行转换，确保后续检出保留历史证据的字节与哈希。`task005/validation.json` 的脚本哈希属于修订前运行，不代表 checkpoint 中修订后的脚本；修订后验收见 Harness 测试/回归记录。
