# `review-once` Evals

这些评测资产用于验证 Skill 的触发准确率和输出行为，不参与运行时循环，也不应包含真实 Repo 凭证、Cookie、Token 或用户数据。

## Output eval

`evals.json` 覆盖：

- Conductor Mode 的 Diff → Chat 报告 → Fix → Verify → Re-review，默认终态挂载制下完全收敛零新增评论（eval 12）；
- audit 模式：用户显式要求逐条留痕时逐轮挂载、终态只补新待处理项（eval 1）；
- 评论回显防循环：自身产物回显（`[review-once]` 署名）无批注不重复挂载、不追加回执，新 Finding 与终态挂载不受限（eval 13）；
- 验证环境阻塞时终态为阻塞，已修复未验证的 Finding 按待处理项挂载（eval 14）；
- 最终报告人读友好格式：概述 ≤3 句先给结论、效果与影响收益与风险两面落位且挂依据、改进建议范围外不构成 Finding 不进修复循环、总分总以改进建议与下一步收束且无复述式总结段、写作约束豁免结构化字段、真问题不降格（不进风险面或建议，收敛作废回修或超预算有界停止）与原样披露标注豁免（eval 15）；
- 审查范围声明：Chat/AskUserQuestion/经回显核验批注扩大/收窄范围时记录范围对象与原话并传入盲审信息包（范围超 Diff 附全文）、扩大＝与声明对象取并集只增不减（Diff 内其余文件仍按默认判据审）、声明对象内存量缺陷计为 Finding（经并集纳入的默认面存量仍按默认判据）、降级自审通读声明内全文（eval 16；收窄方向见 eval 23）；
- 范围外真实观察第三分支：不修复、不进 DISPUTED，披露范围依据后写改进建议/下一步，其余结果照常收敛（eval 17）；
- 收敛门只读判据与门后核对：不运行写工作区命令、必要验证归主 Agent、gate 返回后核对工作区与送审时一致、违规写入先恢复再作废重过门（eval 18）；
- 每次过收敛门委派新的 reviewer 实例，不续用/resume 旧会话（eval 19）；
- 事实性改写同批同步全部出现处：修复侧检索 + 镜头侧同主题词核对，检索用最小词集（前后原词＋公共词干，取最长公共子串且不少于 2 个字符），reviewer 无 Repo 直访能力时主 Agent 预跑检索或如实降级（eval 20）；
- 派生物同批再生、工具写入预快照、迟到快照按「Delta 不可得」降级（漏快照文件满足资格——首轮 BASELINE 已记录 HEAD SHA、文件被该 SHA 跟踪且不在 porcelain -z 清单内、无用户外部改写或提交记录——时「重建自版本库」，清单内文件仍不可得），派生物按形态判定、修复自致问题不在收窄豁免之列（eval 21）；
- 用户要求提交的时序、hook 改写作废重过门、终态翻转重核对与再收敛后补发布（eval 22）；
- 复合声明（兼含纳入与排除）按先并集后排除解析：排除区按收窄规则（声明边界优先于 Change-introduced）、纳入区按扩大规则（eval 24）；
- 多来源范围裁决冲突以时间轴在后者为准，无法判定先后停止询问（eval 25）；
- 并行编排可选增强档：多 agent 派发能力＋已获委派许可＋Diff 规模大默认关闭，仅宿主可派发＋用户本次请求显式要求并行＋Diff 属 L 档三条件同时满足才启用（任一不满足回落默认档不阻塞，Agent 不自行权衡启用；宿主能力缺失仍回落并披露），候选上限 6 条、编排合计 ≤ 9M Token，镜头独立 finder fresh-context 互不知晓、按规范化 Fingerprint 机械去重、3 skeptic（静态证据/触发场景/判定标准）复核（每票为候选整体的 Finding 判定裁定）、≥2 票多数决对抗复核，淘汰者留痕票型与淘汰依据；编排轮计一轮不虚增轮次预算，收敛门仍单 reviewer fresh-context 不被多数决替代；finder/skeptic 同受只读纪律、「不提供」与「提供」材料面约束——任务提示不含 Finding 历史、至少含完整 Diff 与审查范围声明，无直访能力时主 Agent 预跑检索或如实披露镜头 2 降级（eval 26）；Diff 属 L 档且宿主可派发但用户未显式要求时不启用（eval 27）；
- FIX 前修复方向复核：修复方向来自 finder/reviewer 建议且非显然机械替换（逐字改写、格式修正、直接引用常量的替换类除外）时，实施前独立复核边界语义与被引惯例的正确性——修复方向是建议而非可信输入，被引先例自身可能有 bug、惯例对齐不豁免语义缺陷；有缺陷按最小根因修正方向并在 Chat 留痕原建议、缺陷证据与修正依据，复核无法判定（既不能确认成立、也不能证实缺陷）时不得默认照抄——留痕依据后按缺陷处置修正或停止并请求决策，不以复核为名跳过修复、推迟轮次或扩大为无关重构（eval 28）；
- 运行预算：墙钟 600s / Token 30M 硬上界、起点与检查点时间戳、验证超时上限、reviewer 实例上限 3 个、到期即有界停止（预算时限）与报告「运行预算」行（eval 29）；L 档按风险排序、送审包截断披露、未查项非空不得收敛（eval 30）；XS 档低效益动作裁剪与 reviewer 规则面只读 Contract（eval 31）；
- Git fallback Mode 的 base 探测和双份 Diff；
- 初始无 Finding 时仍须经收敛门（独立复审，或降级为自审收敛）；
- 自审无 Finding 不得直接宣布收敛、盲审信息包不含 Finding 历史（eval 9）；
- 独立 reviewer 的 Finding 不被单方驳回：误报分支不改代码、不换方向重修，由新 reviewer 复核，再次报出则有界停止（eval 10）；
- 收敛后任何改动使结论作废、修复 Delta 由快照或版本库重建求得（无资格/重建失败时不可得）、第 2 轮后预算耗尽则有界停止（eval 11）；
- 修复后继续下一轮；
- 重复 Finding（首次再现换根因方向重修一次、仍复现才停止，eval 5）、连续无进展和第 2 轮的有界停止；
- 验证失败时不宣称完成。

每条用例都应以 transcript、工具调用记录、Diff 或测试输出作为 evidence。不能只凭最终一句“已完成”判定通过。

`evals.json` 使用官方 schema 的字段（`skill_name`、`id`、`prompt`、`expected_output`、`expectations`），并附加项目自定义 `mode` 字段（`conductor` / `git` / `either`）标注用例的目标运行环境；官方工具链不读取 `mode`，接入官方 improve/benchmark 流程时可原样保留或删除。

## Trigger eval

`trigger-evals.json` 使用官方 `run_eval.py` 接受的 JSON array，共 33 条 query（14 正 / 19 负）。每项包含 `query` 与 `should_trigger`：

- 正例覆盖显式点名（`/review-once`）、明确循环意图（“反复 Review”、修后再审/终止条件/对单轮的显式否定等形态，`@Review request.md` 仅在伴随循环表述时计入）、Conductor Checks 循环、“自动修复再审查”与 RSI 经验沉淀（指出本 Skill 契约缺陷并要求按 RSI 沉淀）等同义入口；
- 负例覆盖一次性 Review 与无循环表述的单轮 review 并修复（含“帮我 review 这个 PR”“review 一下当前 workspace 的变更”“帮我 review 这个 PR 并修复发现的问题”）、纯提及（询问/比较 skill 本身，如“review-once 是什么”）、英文普通短语「review once」（id 33，与专名点名区分）、解释代码、只跑测试、普通开发、PR 发布和 Release；
- collision case 使用共享的“检查/修复/变更”词汇，但目标是 Security Audit、测试编写、一次性 Review、UI 视觉评审或 Release 发布；英文碰撞对 id 31 与 id 3 同为面向 workspace 变更的 review+fix 请求，id 3 另含 "then review again" 循环句而 id 31 无任何循环表述，钉住循环表述的判定边界。

建议每条 query 重复运行 3 次；官方 Runner 的默认判定是正例 trigger rate `>= 0.5`、负例 `< 0.5`。若需要更严格的质量门槛，应另行标注为项目额外标准。Description 优化时固定 60/40 train/validation 切分，只用 train 失败项改写，按 validation 结果选择版本。官方 Runner 会直接读取数组，不需要额外的 `skill_name` 或 `queries` 包装层。

## 本地校验

```bash
bash tests/run_all.sh
```

## 本机 Smoke 记录

2026-10-04 在本机执行官方 `run_eval.py` 的 24 条单次 smoke：12 条负例通过、12 条正例未被 Runner 记录，汇总为 `12/24`。该次 smoke 针对当时的 24 条版本；其后新增的条目（id 25 起，含 Release 负例、RSI 触发正负例与 RSI-018 触发硬约束新增的正负例）均未包含在内。单 query trace 同时确认临时 Skill 命令已进入 Claude 的 command registry，但模型先读取 `Review request.md`，未显式调用临时命令对应的 `Skill` tool。该结果属于 Runtime/Runner 触发证据不足，不作为 Trigger accuracy 通过结论；应在支持原生 Skill loader 的 Runtime 中重复运行。
