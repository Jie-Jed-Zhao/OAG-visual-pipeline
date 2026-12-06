# CP003 — 最终 M0 checkpoint 与 M1 交接

日期：2026-12-07。父基线为 CP002 `4772fbb`，分支 `master`。Supervisor 已批准下列 27 文件清单，用户已明确授权创建 CP003。本文规定关闭生效条件；实际 commit ID 和核验结果见 Git 历史及执行汇报，不预填提交成功结果。

## 验收与当前状态

用户在 Closure 003 任务中转达 Supervisor 已确认 Closure 001、002 通过。Closure 001 初评的 PASS WITH MINOR REVISIONS 保留为历史结果；Closure 002 的状态重建与场景推理已获接受。未检索历史对话，也未将本次确认扩展为新功能验收。

M0 工程开发已完成。CP003 按下列清单成功创建并通过核验后，M0 正式关闭生效；若提交失败或发现范围不一致，则停止并报告，关闭不生效。Task 006/007 验收范围、环境、证据限制及技术债以 [当前状态](current-state.md) 为准。当前授权仅包含三份收尾文档更新、27 路径暂存、检查及提交；禁止推送、删除、功能代码修改、功能测试及资源调查。准备阶段仅允许文档更新的限制已由本次明确执行授权推进。

## 已批准的提交精确清单

相对于仓库根目录，共 27 个路径：3 个已跟踪文件的修改和 24 个新增文件。这是相对 CP002 的增量；已提交的 AGENTS、Task 005 完整报告、依赖记录、基础调查/Harness 工具和 CP002 验收证据继续保留，无需重新列为增量。不使用目录通配暂存。

```text
README.md
docs/discovery.md
docs/current-state.md
docs/checkpoint-003.md
scripts/run_inspection.py
scripts/inspect_crossfile.py
scripts/test_crossfile.py
scripts/generate_test_portrait.py
artifacts/task007/README.md
artifacts/task007/custom_portrait_test.png
artifacts/task007/validation.json
reports/task006/README.md
reports/task006/d8db201baf524edc8fec83ed2f5c16cd/summary.json
reports/task006/d8db201baf524edc8fec83ed2f5c16cd/monoscripts.json
reports/task006/d8db201baf524edc8fec83ed2f5c16cd/mapping.json
reports/task006/d8db201baf524edc8fec83ed2f5c16cd/appearance.json
reports/task006/d8db201baf524edc8fec83ed2f5c16cd/local-graph.json
reports/task006/d8db201baf524edc8fec83ed2f5c16cd/errors.json
reports/task006/d8db201baf524edc8fec83ed2f5c16cd/monitor.json
reports/task006/d8db201baf524edc8fec83ed2f5c16cd/validation.json
reports/harness-maintenance001/tests-e0ca22efe8324e65b052fea41490338d.json
reports/harness-maintenance001/f9d24246589e4a4bb693509da89d30f0/monitor.json
reports/harness-maintenance001/77332249300a4936b62130c58b061384/monitor.json
reports/harness-maintenance001/4d0b6164c8c040ef98463b5beed2b6fc/monitor.json
reports/harness-maintenance001/1d957e496a9a4fbe92770c07d7b828c7/monitor.json
reports/harness-maintenance001/d321ed9c95f046a9be56e64917f0f560/monitor.json
reports/harness-maintenance001/3e748ac9ce3d44cdb286e2293436505c/monitor.json
```

选择理由：Task 006 正式运行的六份调查报告完整覆盖 monitor 的 report_hashes，另保留 monitor 和 20 项校验结果；后续 Harness 摘要所引用的六次运行均保留 monitor，包括预期失败、超时和内存阈值案例。Task 007 保留原创 PNG、验证记录、人工导入说明及生成器；后续人工验收结论保存在 current-state，不覆盖原交付时的“待验证”说明。

代码属于本轮开始前已有的 Task 006/007 成果，本轮不修改。run_inspection.py 的已有差异增加 Task 006 运行组、必需报告列表及入口；新增脚本复用已提交的工具、Task 005 报告和已记录依赖。原始游戏文件与本地虚拟环境不属于可移植基线，重新调查仍需对应输入及授权。

## 排除项（全部保留本地）

- `reports/task006/f27d222d624447f087a234a994e8a9b8/` 全部文件：初步运行，不与正式候选列表混用。
- 正式 Task 006 目录的 `ready.json`、`worker.json`、`stdout.log`、`stderr.log`：握手及辅助控制台输出；正式结果以完整报告、monitor、validation 为准。
- Harness 目录中未列入上述清单的未跟踪文件：包括重复试跑 monitor、握手与控制台输出，以及 `33fbe7c798f74adbb69745df6f443ebb/` 的六份重复调查 JSON。CP002 已提交的失败诊断和验收证据继续保留。
- 根目录 `任务运行结果.md`：人工诊断记录，不纳入正式基线。
- 已忽略的 `.venv/`、缓存及其他本地产物；不新增忽略规则来隐藏历史证据。

## 准备阶段检查与范围

只读核对 Git 状态、已有工具差异、脚本依赖路径及证据引用；Task 006 monitor 所列六份报告的 SHA-256 全部匹配，Task 007 PNG 的 SHA-256 与 validation 一致。Harness 后续摘要引用的六份 monitor 均存在，结果类型与案例一致，cleanup_errors 均为空。这些是既存证据的一致性检查，不是重跑测试或重新验收游戏行为。

首次 PowerShell 默认编码读取出现乱码，随后使用显式 UTF-8 正确读取；未据乱码改写文件。历史环境验证保留原日期，本轮不执行解释器或依赖检查。

## 阻塞项与 M1 交接

准备阶段未发现新增技术阻塞。执行时先核对暂存区与批准清单严格一致，并通过 `git diff --cached --check`；然后创建指定消息的提交，核验实际 commit ID、父基线、27 文件提交范围和剩余工作区状态。仅当上述核验通过时 M0 正式关闭生效。剩余排除文件应保持本地未跟踪，不能因其存在误判正式基线未完成；不得出现额外的已跟踪文件修改或暂存残留。成功后不再修改文档，实际 commit ID 与关闭结果在执行汇报中记录。

拟提交增量加上 CP002 足以支持 M1 目标选择和后续工程交接：治理、当前状态、工具、正式机器证据与原创 PoC 均有持久化入口。Task 007 截图位置未确认、重启持久性/战斗联动未测试，以及 Task 006 图处理和自定义结构限制继续明确保留；不作为已通过 M0 范围的新阻塞项，也不能据此承诺 M1 机制研究已具备全部条件。

M1 实施仍需目标、验收标准和操作授权。建议先明确原生自定义立绘交付及一致性评价；若选择外观机制研究，再申请最小必要输入/工具权限。不得自动重跑调查或继承历史临时授权。

指定提交消息：`chore: checkpoint M0 deliverables and M1 handover (CP003)`。
