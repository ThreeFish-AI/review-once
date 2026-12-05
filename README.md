# review-once

Portable Agent Skill，用于在 Conductor 或普通 Git workspace 中执行有界的 Review-Fix loop：读取 Review 规则、审查当前 Diff、直接修复明确缺陷、运行验证，再重新 Review，直到经收敛门确认收敛，或以自审收敛、有界停止、阻塞安全停止。

## 适用场景

仅当显式调用（Claude Code 使用 `/review-once`，Codex 使用 `$review-once`，或以执行意图点名 review-once，如“用 review-once 审查当前变更”），用户明确要求多轮 Review-Fix 循环（“反复 Review 当前 workspace 的变更，发现问题后直接修复，再 Review，直到没有明显问题”），或以第一人称指出本 Skill 自身缺陷并要求按 RSI 沉淀（不走 Review-Fix 主循环）时使用：

```text
使用 review-once 反复执行 Review request.md 中的 Review，
把发现的明确缺陷挂载到 Chat 并直接修复，再 Review，直到收敛。
```

普通 Review 请求（含“review 并修复”这类无循环表述的单轮请求）不适用本 Skill，按普通单轮 Review 处理即可；此时可一句话提示 `/review-once` 可用。

Skill 不负责自动 Commit、Push、创建或合并 PR，也不替用户完成 OAuth/SSO。

## 两种 Mode

| Mode | 反馈载体 | Diff 来源 | 适用环境 |
| --- | --- | --- | --- |
| Conductor | Chat 过程留痕 + 终态 Checks 挂载 | `GetWorkspaceDiff` | Conductor MCP 工具可用 |
| Git fallback | Chat | `git merge-base` + `git diff` | 普通 Claude Code、Codex 或无 Conductor 工具 |

Conductor Mode 的详细规则见 [references/conductor-mode.md](./references/conductor-mode.md)，Git fallback Mode 的详细规则见 [references/git-mode.md](./references/git-mode.md)。共同的 Finding 判定、终止条件和报告格式见 [references/review-contract.md](./references/review-contract.md)。

## 核心约束

- 只报告当前 Review 范围内（默认即当前变更）、离散、可证明且严格的 PR reviewer 会要求修改的缺陷；用户在运行中显式扩大或收窄范围时记录审查范围声明并传入收敛门盲审信息包，范围外的真实观察不修复、不进争议，写入改进建议。
- 每轮覆盖四个审查镜头：行为正确性、契约一致性、修复回归、仓库惯例。
- 自审无 Finding 不构成收敛：宣布收敛前须经收敛门，由 fresh-context 独立 reviewer 盲审；无法委派时只能标「自审收敛」并披露未经独立复审。
- 收敛门 reviewer 按只读判据工作（不运行会写入 tracked 或未忽略路径的命令），每次过门委派新的 reviewer 实例，gate 返回后核对工作区与送审时一致。
- 改写事实性陈述时按最小词集（改写前后原词＋公共词干，取最长公共子串且不少于 2 个字符）检索全部出现处并同批同步，属最小根因修复不构成扩大范围；被改文件的派生物按 Repo 既有流程同批再生，运行会写入文件的工具先按修复 Delta 预快照。
- 用户明确要求提交时，Git 发布排在最终报告核对完成之后、快照清理之前；提交流程改写文件按收敛后改动处理。
- 修复后重新获取 Diff 和 Review 结果，不依赖陈旧结论；收敛 Review 之后任何文件改动都使收敛作废。
- 运行预算硬上界：墙钟 10 min、Token 30M；BASELINE 后按 Diff 规模定档（XS/S/M/L）决定 Review 形态、验证范围与送审包体积，时间检查点（定档 60s、首轮 Review 180s、首轮 Fix + Verify 300s、收敛门 420s/540s、报告 600s）到期即有界停止；并行编排默认关闭，仅 L 档且用户显式要求时启用；Diff 全量只读一次、送审记录用逐文件 hash、报告核对不重读全文，见 [Review Contract 运行预算](./references/review-contract.md#运行预算)。
- 最多 2 轮；同一根因两次不同方向修复后仍复现、连续两轮无进展、误报争议待裁决、工具/验证阻塞，或修复需要超出 Review 范围的产品、架构或安全决策时安全停止。
- 测试失败必须分类处理；存在未解释失败时不得宣称 Review 已完成。
- 不默认向 GitHub 发布 Review；Conductor 评论使用 Checks 面板的 `DiffComment`，且默认**终态挂载**——只挂仍需用户处理的 Finding，收敛时零新增评论、零人工 resolve；用户显式要求逐条留痕时进入 [audit 模式](./references/conductor-mode.md#audit-模式逐条-inline-留痕)。
- 最终报告给人看：总分总——概述先给结论、字段承载细节、改进建议与下一步收束；效果与影响两面落位挂依据，改进建议仅范围外可选、不构成 Finding。
- 本 Skill 自身文本的缺陷与经验经统一 RSI 回路沉淀（协议 SSOT 在 ThreeFish-AI/rsi，台账在 `docs/.agents/issue.md`）；被 Review 的目标仓库自身缺陷属作业对象，不入该回路。

## 安装

Repo 根目录即 Skill 根目录，不需要额外嵌套目录。

Claude Code 用户级安装（目录已存在时先检查，不覆盖）：

```bash
git clone --branch main https://github.com/ThreeFish-AI/review-once.git "$HOME/.claude/skills/review-once"
```

Codex 用户级安装：

```bash
git clone --branch main https://github.com/ThreeFish-AI/review-once.git "$HOME/.agents/skills/review-once"
```

符号链接安装（单一检出，`git pull` 即可更新，多个 Agent 共享同一份）：

```bash
git clone https://github.com/ThreeFish-AI/review-once ~/projects/review-once
mkdir -p ~/.claude/skills
ln -s ~/projects/review-once ~/.claude/skills/review-once
```

Codex 侧复用同一份检出，把链接注册到 `~/.agents/skills/review-once`：

```bash
mkdir -p ~/.agents/skills
ln -s ~/projects/review-once ~/.agents/skills/review-once
```

目标路径已存在时 `ln -s` 会把链接嵌进旧目录内，切换安装方式前先移除旧路径。

Claude Code 使用 `/review-once`，Codex 使用 `$review-once`，同时提供具体 Repo、base（如 `origin/feature/1.x.x`）与 Review request。发现不到 Skill 时重启当前 Agent 会话。安装路径及显式调用按 [Claude Code 文档](https://code.claude.com/docs/en/skills) 与 [OpenAI 文档](https://developers.openai.com/codex/skills/)；这里不引入插件、后台守护或新的全局权限。

Skill 是 instruction-only workflow，不是能绕过 Harness 权限的脚本。Plan Mode 下只做规划；无修复权限时停止并说明。无需 Conductor UI 自动点击、GitHub Token 配置或第三方 Agent 依赖。

## 校验与打包

仓库刻意不携带 `scripts/`。把 `CREATOR` 指向本机已安装的官方 [Skill Creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) 根目录（须包含 `scripts/quick_validate.py` 与 `scripts/package_skill.py`），从该目录以 module 运行：

```bash
SKILL_ROOT="/absolute/path/to/review-once"
CREATOR="/absolute/path/to/skill-creator"
cd "$CREATOR"
PYTHONPATH="$CREATOR" uv run --no-project --with pyyaml python "$CREATOR/scripts/quick_validate.py" "$SKILL_ROOT"
```

打包器会递归读取文件，并不保证排除 `.git/`、`.context/` 或 `.temp/`。先把运行时文件复制到仓库之外的干净 staging 目录，再打包（不是直接打包整个 clone）：

```bash
STAGE=$(mktemp -d)
mkdir -p "$STAGE/review-once"
cp "$SKILL_ROOT/SKILL.md" "$SKILL_ROOT/LICENSE" "$STAGE/review-once/"
cp -R "$SKILL_ROOT/agents" "$SKILL_ROOT/references" "$STAGE/review-once/"
PYTHONPATH="$CREATOR" uv run --no-project --with pyyaml python "$CREATOR/scripts/package_skill.py" "$STAGE/review-once" "$SKILL_ROOT/.temp/dist"
unzip -l "$SKILL_ROOT/.temp/dist/review-once.skill"
```

发布包只含 Skill 入口、UI 元数据、三份运行时 Reference 和 License；README、调研、评测及 `.git/` 永不进入包。若已安装官方 `skills-ref`，额外执行 `skills-ref validate "$SKILL_ROOT"`；未安装则如实记录“不适用”，不冒称 Portable 校验执行过。

仓库自身的护栏校验（evals schema、Markdown 链接锚点、图-契约状态词汇矩阵、`git diff --check`）由 [tests/run_all.sh](./tests/run_all.sh) 提供，仅供仓库维护，不进入发布包。

## 评测

评测资产位于 [evals/README.md](./evals/README.md)：

- `evals/evals.json` 验证双 Mode、无 Finding、收敛门与自审收敛、重复 Finding、误报复核、修复 Delta、无进展、测试失败、终态挂载（默认模式收敛零新增、audit 模式逐轮留痕）、评论回显防循环与验证阻塞挂载、最终报告人读友好格式（概述、效果与影响、改进建议、真问题不降格），以及审查范围声明传导（eval 16、收窄方向 eval 23）、范围外观察分支（eval 17）、收敛门只读判据与门后核对（eval 18）、reviewer 实例换新（eval 19）、事实改写同批同步（eval 20）、派生物再生与工具写入预快照（eval 21）、用户要求提交的时序（eval 22）、复合声明先并集后排除解析（eval 24）、多来源范围裁决时间轴 tiebreak（eval 25）、并行编排默认关闭与显式要求例外（eval 26、27）、运行预算硬上界与检查点（eval 29）、L 档风险排序与缺口披露（eval 30）、XS 档低效益动作裁剪（eval 31）、修复方向复核（eval 28）等输出行为；
- `evals/trigger-evals.json` 验证触发准确率：正例覆盖显式点名（`/review-once`）、明确循环意图（反复 Review、Conductor 循环 Review）与 RSI 沉淀入口；负例覆盖普通 Review（含无循环表述的 review 并修复与纯提及）、非 RSI 用法与近邻 collision case。

## 许可证

本项目使用 [MIT License](./LICENSE)。

全量文档索引见 [Knowledge Map](./docs/.agents/knowledge-map.md)，运行契约仍以 [SKILL.md](./SKILL.md) 与直接引用的 References 为唯一入口。
