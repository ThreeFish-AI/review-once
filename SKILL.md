---
name: review-once
description: >-
  Run this bounded, evidence-driven review-fix loop ONLY when the user explicitly
  invokes this skill — /review-once, $review-once, or names review-once as the
  tool to run ("use review-once to review the changes") — asks for an iterative
  review-fix loop (review, fix, review again until no clear defects remain), or
  files an RSI sedimentation request. Do NOT trigger for plain review requests —
  "review this PR", "review the changes", or a single "review and fix" with no
  iteration wording; handle those with a normal one-pass review (you may mention
  /review-once for the full loop). A bare mention in a question or complaint is
  not an invocation; plain-English "review once" ("just review once and fix") is
  not a name mention. Do not trigger for code explanations, test-only requests,
  security audits without an iteration loop, or release/merge automation. When
  triggered: read Review request.md as the standard, fix actionable findings,
  verify, and loop; prefer Conductor Diff/Comments tools, else git
  merge-base/diff.
license: MIT
metadata:
  short-description: Convergent Review-Fix loops for workspace changes
---

# review-once

一次授权，执行多轮 Review；不是只审一次。将人工驱动的 Review/Fix 流程收敛为有证据、有边界、可停止的循环，默认不要求用户反复点击 Review/Fix。只修复当前 Review 范围内（默认即当前变更）明确、可证明且严格的 PR reviewer 会要求修改的缺陷。

## 触发边界

本 Skill 的触发判据（硬约束）：仅当请求满足以下任一触发形态时才进入本 Skill，其余请求一律不触发——普通 Review 需求按普通单轮 Review 处理，不进入 Review-Fix 主循环：

1. **显式点名**：用户以执行意图点名本 Skill——`/review-once`、`$review-once`，或把 `review-once`／`Review Once` 作为要运行的工具点名（如「用 review-once 审查当前变更」「run review-once」）。以下不算点名：英文普通短语「review once」（如「just review once and fix」——大小写变化不改变其普通短语性质）；把本 Skill 当作讨论或审查对象的纯提及（「review-once 是什么」「review 一下 review-once 这次的改动」）。纯提及不构成触发、不进入本 Skill；经其他触发形态进入后遇到纯提及也只应答所问，不启动主循环。点名触发后按请求性质路由：执行审查或循环请求进入 Review-Fix 主循环，缺陷沉淀走第 3 形态。
2. **明确循环意图**：自然语言明确要求多轮 Review-Fix 循环，满足以下任一形态——循环词（反复、循环、多轮、repeat、loop）；修后再审序列（修复后重新/再次 Review、fix … then review again）；终止条件句（直到收敛、直到没有明显（值得修复的）问题、until no … remain）；对单轮的显式否定（不要只修一次、不在第一轮结论后停止、不要让我手动点击 Review 和 Fix）；条件延续句（有 Finding 就修复并再审查）。典型入口：
   - “Please review the changes in this workspace @Review request.md and fix every actionable finding, then review again.”；
   - “自动反复审查当前 Diff 并修复 Findings”；
   - “不要让我手动点击 Review 和 Fix，持续到收敛”。
3. **RSI 沉淀入口**：用户以第一人称指出本 Skill 自身缺陷并要求按 RSI 沉淀时，本 Skill 作为统一 RSI 回路的仓内入口触发（见[自改进回路](#自改进回路rsi)），但该请求不走 Review-Fix 主循环。

以下请求不触发本 Skill：一次性 Review 与无循环表述的单轮「review 并修复」请求（含「帮我 review 这个 PR」「review 一下当前 workspace 的变更」「帮我 review 这个 PR 并修复发现的问题」）、英文普通短语「review once」（如「just review once and fix」）、把本 Skill 当作讨论或审查对象的纯提及、解释已有代码、只运行测试、创建或合并 PR、发布 Release，以及没有待审查变更的普通开发任务。不触发时按普通单轮 Review 处理，可一句话提示「如需完整 Review-Fix 循环可显式调用 `/review-once`」（提示不构成触发）。逐条挂载/inline 留痕类表述本身不构成循环意图，仅在请求已满足上述触发形态时作为 [audit 模式](references/conductor-mode.md#audit-模式逐条-inline-留痕)的进入信号。

## 不变量

1. **规则优先级**：首先服从当前 Harness 的 System/Developer 指令、权限和执行模式；在其允许范围内，用户明确要求与适用 Repo 规则优先于本 Skill 默认规则。指定的 `Review request.md` 提供具体 Review 标准，不可覆盖更高层限制；未提供时使用 [Review Contract](references/review-contract.md)。明确指定却无法读取时停止并报告，不静默替换。
2. **证据优先**：Finding 必须指向当前 Review 范围内（默认即当前变更引入）的离散行为、影响场景和证据；不因“看起来不优雅”而制造 Finding。
3. **最小根因修复**：修复应局部、可验证，不顺手重构无关模块，不改变用户未授权的产品决策。
4. **每轮重新取证**：修复后重新获取 Diff、评论和测试结果；禁止使用上一轮的陈旧结论宣称收敛。
5. **安全边界**：不自动完成 OAuth/SSO，不读取或索取密码、Cookie、Token，不执行破坏性 Git 操作，不默认向 GitHub 发布 Review。
6. **提交边界**：本 Skill 默认只修改工作区，不自动 Commit、Push、创建或合并 PR；只有用户另行明确要求时才进入 Git 发布流程。Git 发布排在终态确定且最终报告核对完成之后、快照清理与终态挂载及发送最终报告之前，其耗时不计入运行预算；预快照、提交流程改写文件的处理、hook 中断与补记最终 SHA、终态翻转重核对的完整规则见 [Git 发布时序](references/review-contract.md#git-发布时序)。

## 执行路由

先确认目标 Repo/worktree 与 Conductor 绑定的 workspace 一致，再判断当前 Runtime 是否提供 Conductor 的 Diff/Comments 工具：

- **Conductor Mode**：工具可用时，读取 [Conductor Mode](references/conductor-mode.md)，以 Chat 为过程留痕载体、Checks 面板为终态挂载载体。
- **Git fallback Mode**：工具不可用时，读取 [Git Mode](references/git-mode.md)，以 merge-base Diff、仓库检查和 Chat 记录完成同等闭环。

如果 Conductor 工具在执行中失效，但 Git 信息完整可取，可降级到 Git fallback；必须在 Chat 中说明降级。两种 Mode 都遵循 [Review Contract](references/review-contract.md)。

## 主循环

每轮严格按以下顺序执行：

1. **加载上下文**：定位用户指定的 `Review request.md`；读取适用的 Repo 规则、当前 Diff、已有 Review 评论和相关测试入口。
2. **建立基线**：记录本轮基线 Ref、工作区未提交 Diff、待审查文件、审查范围声明（默认＝当前 Diff）和当前轮次。首轮另把 `HEAD` 提交 SHA 与 `git status --porcelain -z` 清单记入 Chat 证据（版本库重建基线的资格前置，不记录则该例外不适用；见[修复 Delta](references/review-contract.md#修复-delta)），并以 `date +%s` 记运行起点、按[运行预算](references/review-contract.md#运行预算)定档。无法确认正确基线时停止，不盲审错误范围。
3. **Review**：按 Review Contract 筛选 Findings，并覆盖其中的四个[审查镜头](references/review-contract.md#审查镜头)（逐项记录，不得只做行为一个维度）；一次 Finding 只代表一个离散问题，评论范围尽量保持在能理解问题的最短行区间。宿主具备多 agent 派发能力、Diff 属 L 档且用户显式要求并行执行时，本轮按[并行编排](references/review-contract.md#并行编排)执行同一镜头覆盖（默认关闭，Agent 不自行启用），计轮与收敛门均不受编排形态影响。
4. **Chat 报告**：先列出 Finding 的严重性、位置、影响场景和证据。没有 Finding 时明确报告“本轮无明确值得修复的缺陷”。
5. **挂载反馈（终态挂载制）**：中间轮的 Findings 只在 Chat 报告留痕，**不挂 `DiffComment`**——自动循环中会被本轮修复的 Finding 若在中间轮挂载，修复后即成为无法自动 resolve 的死线程，等于把收尾转嫁为人工操作。`DiffComment` 仅在**终态**为仍需用户处理的 Finding（未修复、blocked、DISPUTED 待裁决、已修复但必要验证未通过）挂载，一条一句可行动摘要；完全收敛时 Checks 面板零新增评论、零人工 resolve。用户显式要求逐条 inline 留痕时进入 [audit 模式](references/conductor-mode.md#audit-模式逐条-inline-留痕)，按其规则逐轮挂载。Git fallback 恒只在 Chat 中记录，不伪造 Conductor 评论。
6. **修复**：对本轮 Findings 实施最小根因修复。Finding 的修复方向来自 finder/reviewer 建议且非显然机械替换时，实施前按[修复方向复核](references/review-contract.md#修复方向复核)独立复核其边界语义与被引惯例的正确性——修复方向是建议而非可信输入，被引先例自身可能有 bug；复核发现建议有缺陷时按最小根因修正方向并留痕，不盲从照抄。改写事实性陈述（数值、术语、口径、全称或限定措辞）时，先检索该事实的全部出现处——检索词至少含改写前原词、改写后新词与二者的公共词干——取最长公共子串且不少于 2 个字符（如「准确率上限→当前准确率」取「准确率」），并列多个最长公共子串时全部纳入，最长公共子串不足 2 个字符时无词干可取、以改写前原词＋改写后新词为最小词集，转述/别名出现处经词干命中（检索面不限审查范围）——并同批同步，同批同步属最小根因修复的组成部分，不构成扩大范围；出现处落在审查范围外时按范围外判据路由，不静默忽略：默认或仅扩大（并集）范围下，由本次改写引发或加剧的一并修（即满足 Change-introduced 任一析取支，属同批同步的组成部分）；有收窄声明时一律按声明边界路由——声明外出现处即使由本次改写引发也只留痕（复合声明下声明边界优先仅及于排除所及区域，排除区之外的集合外位置仍按默认或仅扩大的声明外判据处理），按收敛与停止的范围外分支留痕（需用户决定扩围的写「下一步」；Agent 修复动作直接写入或改写的文件与内容——派生物再生产物、生成器/格式化器/`--fix` 类检查或 hook 间接改写的文件——中新产生的问题属修复回归（修复自致），不在收窄豁免之列；声明外文件仅因事实改写而陈旧失准的出现处不属此列，仍按前句留痕）。首次修改某个 BASELINE 时已存在的文件前，先按[修复 Delta](references/review-contract.md#修复-delta)把它快照到仓库之外的临时目录；运行会写入文件的生成器、格式化器、`--fix` 类检查或 hook 之前，同样先快照其可能写入的文件。被修改文件存在派生物（生成文件、hash/计数回执、索引——按形态判定：生成标记头、被构建目标/manifest 声明为产物、或内容含源文件 hash/计数回执，不要求生成流程有文档记载）时，同批按 Repo 既有生成流程再生并纳入本轮 Diff 与验证，不手改派生物，无法再生（含疑似派生物但无可复现生成流程）时停止并请求决策，不静默收敛，不默认当作非派生物静默跳过。若修复需要产品取舍、扩大范围或修改外部系统，停止并请求决策。
7. **验证**：先运行与改动最相关的测试、Lint、类型检查或静态检查，剩余时间充足（T < 300s）时再运行仓库允许的更广检查；单次命令超时不超过 90s、累计不超过 180s（Repo 更严则从 Repo），超时如实报告。验证命令必须成功退出且覆盖修改行为；不得通过删测试或放宽断言制造绿灯。
8. **重新 Review**：修复后重新获取 Diff 和评论，再进入下一轮；禁止只检查工作树“看起来干净”。

Review 与 Fix 使用不同职责。中间轮可由主 Agent 自审以控制成本，但**自审无 Finding 不构成收敛**：修复者对自己刚写的修复天然失明，宣布收敛前必须经过**收敛门**——由 fresh-context 的只读 reviewer（Subagent/Task/独立会话）按[盲审信息包](references/review-contract.md#盲审信息包)独立复审最新 Diff，主 Agent 不得自审后自行宣布收敛。无法委派（运行环境没有 Subagent 能力，或未获委派许可）时按[降级协议](references/review-contract.md#降级协议)执行冷启动自审，终态只能标「自审收敛」并披露未经独立复审。审查必须覆盖修复与其相邻契约（调用方、文档、示例、测试），不只验证上一轮 Findings。Review 轮另有默认关闭的增强档：宿主具备多 agent 派发能力、Diff 属 L 档且用户显式要求并行执行时，可按[并行编排](references/review-contract.md#并行编排)以镜头独立 finder＋机械去重＋多数决对抗复核执行该轮 Review（中间轮默认仍是主 Agent 自审）；并行编排不替代收敛门——收敛门仍须单 reviewer fresh-context 复审，多 finder 多数决不构成收敛。

## 运行预算

受控副本，权威定义见 [Review Contract 运行预算](references/review-contract.md#运行预算)。硬上界：墙钟 600s、Token 30M，任一触顶即有界停止（预算时限）。BASELINE 后按 Diff 规模定档（XS ≤ 200 行机械类 / S ≤ 800 行 / M ≤ 3000 行 / L > 3000 行），档位决定验证范围与送审包体积；L 档按风险排序审查，覆盖矩阵有未查项时不得收敛。时间检查点：定档 60s、首轮 Review 180s、首轮 Fix + Verify 300s、首次收敛门 420s、第 2 轮收敛门 540s、报告 600s。Token 账本：主 Agent ≤ 15M，收敛门 reviewer 每实例 ≤ 2M、一次运行最多 3 个实例，并行编排 ≤ 9M；reviewer 实例用尽或 T > 420s 后再报 Finding 或争议即有界停止。低效益动作默认不做（重复全量读 Diff、逐文件取 Diff、送审记录贴 Diff 内容、报告核对重读全文、无改动跑测试）；Git 发布不计入预算。

## 收敛与停止

**轮次预算**：

- 默认最多 2 轮；一次完整的 Diff Review 计为一轮。
- 验证失败后不能在同一轮里无限重试 Fix，必须回到新的 Review 并计数。
- 收敛门复审与触发它的自审计为同一轮；收敛结论作废后重新过门计入新一轮；收敛门 Finding 修复后的重入门复审即该修复轮的 Review（跳过主 Agent 自审），计入该轮而不另计。

**提前停止条件**（满足任一即停止）：

1. **收敛门通过**：独立复审（或降级的冷启动自审）确认审查范围内（默认即当前 Diff）不再有明确值得修复的 Finding；
2. **同一根因复发**：同一根因在**两次不同方向**的修复尝试后仍再次出现。身份按路径、失败模式与触发场景识别，行号只作定位；首次再现时必须换根因方向重修一次并记录两次尝试，不得直接停止，也不得重复同一补丁；
3. **连续两轮无进展**：进展指 Finding 被有效验证为解决、或必要验证从失败变为通过，不是编辑了文件或又提出新问题。按最近两轮 Review 的结果判定并标注来源；首次再现后的换方向重修轮不计入；有界停止是保守结局，中间轮自审结果也可触发它，但不能导向收敛；
4. **环境不可用**：Diff、Review 工具、测试环境或权限不可用；
5. **决策不足**：修复需要超出当前 Review 范围的产品、架构或安全决策；
6. **运行预算耗尽**：墙钟 600s 或 Token 30M 触顶，或[运行预算](references/review-contract.md#运行预算)检查点到期的到期动作要求停止；停止原因记「预算时限」，未复审的修改标注「最后修改尚未复审」。

正常收敛须同时满足 [Review Contract 状态机](references/review-contract.md#状态机)定义的收敛条件：独立复审无 Finding、必要验证在最后一次文件改动之后有效通过、该次 Review 之后未再改任何文件（无法委派时由冷启动自审判定，终态降为「自审收敛」）。收敛门 reviewer 返回后，主 Agent 先核对工作区与送审时一致——送审时记录逐文件 hash（每个文件一行 sha256，不贴 Diff 内容；Diff 全量只读一次，后续轮只重读改动文件），返回后按 hash 核对（`git status --porcelain` 只反映状态码，对已修改文件的内容变化不敏感，不足以判定一致）；不一致视同收敛后文件改动，按状态机作废重过门，不得据此收敛——reviewer 违规写入的文件先按送审时完整记录恢复并如实披露，无法恢复的按收敛后改动处理并交用户决断。独立 reviewer 报告的 Finding 主 Agent 不得单方驳回（范围外分支除外）；reviewer 实例已用尽 3 个或 T > 420s 时不再派发新实例，直接有界停止并列出双方依据（预算时限）：

- 认定真实：回到修复轮并计入轮次，该轮 Review 由新的收敛门 reviewer 实例执行（跳过主 Agent 自审）；
- 认为是误报：不改代码，按[误报复核](references/review-contract.md#误报复核)披露证据并交由新的盲审 reviewer 复核，再次被报出即有界停止并交用户裁决。
- 单列为范围外观察，或位置可机械判定落在审查范围声明之外：reviewer 单列项由主 Agent 按同一位置机械判据核对，判定落在范围内、或在默认或仅扩大（并集）范围下满足 Change-introduced 任一析取支（由当前变更引入或加剧——调用方失效、说明漂移类）的按认定真实分支处理（主 Agent 有可复现证据认为其不真实的，按误报复核处理，不得借范围外分支驳回）；有收窄声明时声明边界优先，声明外问题即使与当前变更相关也只留痕（复合声明下边界优先仅及于排除所及区域，排除区之外的集合外位置按扩大规则的声明外条款处理；Agent 修复动作直接写入或改写的文件与内容——派生物再生产物、工具/hook 间接改写的文件——中新产生的问题属修复回归（修复自致），不在收窄豁免之列；声明外文件仅因事实改写而陈旧失准的出现处不属此列，仍按前句留痕）。确认范围外的才不修复、不进 DISPUTED，在 Chat 披露范围依据后写入「改进建议」，需用户决定是否扩大范围的写入「下一步」（同一事项不双写）；范围无法机械判定的仍走前两条分支。其余 Finding 按对应分支处理，无其余 Finding 且验证有效则按既有条件收敛。

**第 2 轮边界**：

- 第 2 轮仍有 Finding：可做本轮安全修复和验证，但因预算不足不能再 Review，必须有界停止并标注“最后修改尚未复审”，不能宣称收敛；
- 第 2 轮收敛之后又改动文件：同样因预算不足有界停止，标注“最后修改尚未复审”；
- 第 2 轮收敛之后在最终报告核对中发现符合 Finding 判定的新问题（此后未再改动文件）：同样因预算不足有界停止，不修复，发现项列入「剩余问题」；
- 第 2 轮内收敛门出现误报争议：因预算不足有界停止，交用户裁决；
- 无 Finding 且未修改代码时，无需为了形式补跑无关测试。

停止时报告轮数、已修复和未解决 Findings、验证命令/退出状态、覆盖缺口与下一步。环境/权限阻塞不能冒充无 Finding；确证的存量失败也须独立列出并标为阻塞，不擅自扩大修复范围。

## 交付格式

最终 Chat 报告使用 [Review Contract 最终报告](references/review-contract.md#最终报告)定义的模板：以概述开篇，含「效果与影响」「改进建议」字段，叙述性内容遵守该节的人读友好写作约束（结构化字段口径不受影响）；事实不足时写明“未验证”，不得补写推测。发送前按 Contract §最终报告 完成「最终报告核对」（报告逐项对照当前 Diff 与验证结果；核对中发现符合 Finding 判定的问题按状态机处理），核对完成是快照清理、Git 发布（用户要求时）与终态挂载的前置。Review 状态四选一（受控副本，权威定义见 Contract）：已收敛（独立复审）/ 自审收敛 / 有界停止 / 阻塞。报告含「运行预算」行（档位、用时、Token 实测或估算、预算截断项）；核对只对照本轮已采集的证据，不重读 Diff 与全文。详细的 Finding 判定、评论格式和状态转移见 [Review Contract](references/review-contract.md)。

## 自改进回路（RSI）

本 Skill 自身文本的缺陷与经验沉淀走统一 RSI（Recursive Self-Improvement）回路，协议主体不在本仓：触发白名单与信任边界、旁路捕获、G0–G4 门禁、确认与豁免文法一律以统一协议 SSOT（[references/protocol.md](https://github.com/ThreeFish-AI/rsi/blob/main/references/protocol.md)）为准；本仓适配契约——ledger 为 [docs/.agents/issue.md](docs/.agents/issue.md)（条目号 RSI-NNN 顺延）、分支与 commit 式样等参数——以适配档案（[repos/review-once.md](https://github.com/ThreeFish-AI/rsi/blob/main/repos/review-once.md)）为准。

使用本 Skill 过程中发现其文本自身的缺陷（门禁无法判定、规约自相矛盾、死链/锚点失效、模板缺位、宿主能力不符且无降级路径）时，先旁路登记台账，不打断 Review 循环；被 Review 的目标仓库自身的缺陷属作业对象，不入账。交付后调用统一 `rsi` skill 走 Steward / Verifier 回路，门禁全绿并经用户逐批确认后向本仓提 PR。硬禁令：不推默认分支、不合并上游 PR、不 force-push、严禁 rebase；会话内不热改已安装的 Skill 目录。
