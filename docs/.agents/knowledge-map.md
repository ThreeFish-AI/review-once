# Knowledge Map

本文件是 `review-once` Repo 的文档索引，避免使用分散的死文本引用。

## 入口

| 文档 | 内容 |
| --- | --- |
| [SKILL.md](../../SKILL.md) | Skill 触发边界、双 Mode 路由、主循环、收敛与停止预算、交付格式与自改进回路（RSI）入口 |
| [README.md](../../README.md) | 安装、调用、验证和评测入口 |
| [LICENSE](../../LICENSE) | MIT License |

## Review Contract

| 文档 | 内容 |
| --- | --- |
| [review-contract.md](../../references/review-contract.md) | 运行预算（10 min / 30M 硬上界、档位、检查点、Token 账本 SSOT）、Finding 判定、Fingerprint、状态机、Git 发布时序、证据和最终报告（报告格式与人读友好写作约束 SSOT） |
| [conductor-mode.md](../../references/conductor-mode.md) | Conductor Diff/Comments/Checks 工作流 |
| [git-mode.md](../../references/git-mode.md) | Git fallback 的 base 探测、Diff 获取和验证 |

## Evals

| 文档 | 内容 |
| --- | --- |
| [evals/README.md](../../evals/README.md) | Output eval 与 Trigger eval 运行说明 |
| [evals/evals.json](../../evals/evals.json) | 双 Mode 和收敛行为评测 |
| [evals/trigger-evals.json](../../evals/trigger-evals.json) | Skill 触发准确率评测 |

## Agent 接口与治理

| 文档 | 内容 |
| --- | --- |
| [openai.yaml](../../agents/openai.yaml) | Codex 侧 UI 元数据与 default prompt |
| [issue.md](./issue.md) | RSI Issue 台账（发布前 Review 发现的漂移与假收敛教训） |
| [tests/run_all.sh](../../tests/run_all.sh) | 仓库护栏校验器：evals schema、Markdown 链接锚点、图-契约状态词汇矩阵与 `git diff --check` |

## Research and Visual Evidence

| 文档 | 内容 |
| --- | --- |
| [Progressive Loop Research](../research/2026-10-04-review-once-progressive-loop-research.md) | Agent Skills、evaluator-optimizer、Conductor review gate 与真实案例调研 |
| [Lifecycle Candidate](../assets/review-once-workflow.candidate.json) | Archify Lifecycle 的可编辑事实源，完整表达 Verify → Re-review 回路 |
| [Lifecycle Diagram](../assets/review-once-workflow.html) | 通过 Archify validate、deliver、check、browser-check 的 standalone HTML |

## 外部规范

- [Agent Skills specification](https://agentskills.io/specification)
- [Claude Agent Skills best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Conductor review and merge](https://conductor.build/docs/guides/review-and-merge)
