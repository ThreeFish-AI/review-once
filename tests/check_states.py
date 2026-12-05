#!/usr/bin/env python3
"""契约状态词汇出现性矩阵 + 图-契约词汇登记表断言。

不变量（RSI-007）：契约 11 态均须在图示资产可追踪（节点 id/label/sublabel 或边标签）；
终态节点集 = 交付格式四终态；DISPUTED 双出边可追踪；HTML 与 candidate.json 节点集零漂移。
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "references" / "review-contract.md"
RUNTIME = {
    "SKILL.md": ROOT / "SKILL.md",
    "review-contract": CONTRACT,
    "conductor-mode": ROOT / "references" / "conductor-mode.md",
    "git-mode": ROOT / "references" / "git-mode.md",
}
CANDIDATE = ROOT / "docs" / "assets" / "review-once-workflow.candidate.json"
HTML = ROOT / "docs" / "assets" / "review-once-workflow.html"

STATES = ["BASELINE", "REVIEW", "REPORT", "FIX", "VERIFY",
          "CONVERGENCE_GATE", "CONVERGED", "SELF_REVIEWED", "DISPUTED", "BOUNDED_STOP", "BLOCKED"]
FINGERPRINT = ["open", "fixed", "verified", "blocked", "disputed"]
CN_TERMINALS = ["已收敛（独立复审）", "自审收敛", "有界停止", "阻塞"]

texts = {name: p.read_text(encoding="utf-8") for name, p in RUNTIME.items()}
cand = json.loads(CANDIDATE.read_text(encoding="utf-8"))
html = HTML.read_text(encoding="utf-8")
errors = []

# —— 硬断言：契约自身必须完整定义 11 态 + 5 Fingerprint 态 ——
for s in STATES + FINGERPRINT:
    if s not in texts["review-contract"]:
        errors.append(f"契约缺状态定义: {s}")

# —— 硬断言：交付格式的中文四终态在 SKILL.md 与 contract 双处（运行时出口口径） ——
for term in CN_TERMINALS:
    for name in ("SKILL.md", "review-contract"):
        if term not in texts[name]:
            errors.append(f"{name} 缺交付终态口径: {term}")

# —— 硬断言：终态挂载制/回显防循环/audit 模式（RSI-008）、最终报告人读友好/总分总（RSI-009）、RSI-010 七项、自改进回路钩子（RSI-011）、包管理器副作用禁令（RSI-013）、重建自版本库（RSI-014）、并行编排（RSI-015）、修复方向复核（RSI-017）与触发硬约束（RSI-018）的新契约词汇跨文档存在（RSI-007 护栏化） ——
NEW_CONTRACT = {
    "SKILL.md": ["终态挂载制", "人读友好", "审查范围声明", "范围外", "同批同步", "派生物", "新的收敛门 reviewer 实例", "Git 发布", "送审", "词干", "收窄豁免", "补记最终 SHA", "形态判定", "违规写入", "自改进回路", "旁路登记", "G0–G4 门禁", "门禁全绿", "硬禁令", "不热改", "版本库重建", "`HEAD` 提交 SHA", "porcelain -z", "并行编排", "多数决", "修复方向复核", "被引先例", "不盲从照抄", "显式点名", "明确循环意图", "修后再审", "对单轮的显式否定", "单轮「review 并修复」", "纯提及", "执行意图", "当作讨论或审查对象的纯提及", "运行预算", "预算时限", "档位", "L 档", "Token 账本", "600s", "30M", "默认关闭", "逐文件 hash", "Git 发布时序"],
    "review-contract": ["终态挂载制", "Checks 面板", "人读友好", "效果与影响", "改进建议", "总分总", "审查范围声明", "范围外观察", "只读＝", "全部出现处", "reviewer 实例", "Git 发布", "生成器", "迟到快照", "访问边界", "词干", "兼含纳入与排除", "只增不减", "预跑", "时间轴在后者为准", "包管理器", "重建自版本库", "cat-file --filters", "被该 SHA 跟踪", "porcelain -z", "numstat", "任一条件不满足", "并行编排", "多数决", "对抗复核", "机械去重", "finder", "skeptic", "整体裁定", "跨轮编排", "物理前提", "finder 组", "票型", "淘汰依据", "任务提示", "修复方向复核", "被引惯例", "可信输入", "不盲从照抄", "边界语义", "不得默认照抄", "运行预算", "预算时限", "事前效益评估", "硬上界", "时间检查点", "Token 账本", "低效益动作裁剪", "600s", "30M", "默认关闭", "候选上限 6 条", "逐文件 hash", "Git 发布时序", "不重读 Diff 与全文"],
    "conductor-mode": ["终态挂载", "Checks 面板", "回显", "audit 模式", "审查范围声明", "范围外", "收敛门 reviewer 实例", "生成器", "经回显核验", "运行预算"],
    "git-mode": ["审查范围声明", "范围外", "收敛门 reviewer 实例", "生成器", "运行预算"],
}
for name, kws in NEW_CONTRACT.items():
    for kw in kws:
        if kw not in texts[name]:
            errors.append(f"{name} 缺新契约词汇: {kw}")
# evals 不得静默丢失新行为覆盖（audit 模式 / 回显防循环 / 最终报告人读友好与总分总 / RSI-010 七项 / 并行编排 / 修复方向复核）
_evals_text = (ROOT / "evals" / "evals.json").read_text(encoding="utf-8")
for kw in ("audit 模式", "回显", "人读友好", "总分总", "审查范围声明", "范围外观察", "只读＝", "reviewer 实例", "同批同步", "派生物", "Git 发布", "词干", "porcelain", "porcelain -z", "迟到快照", "只增不减", "修复自致", "预跑", "补记最终 SHA", "时间轴在后者为准", "再应用排除", "重建自版本库", "numstat", "并行编排", "多数决", "skeptic", "整体裁定", "finder 组", "淘汰依据", "任务提示", "修复方向复核", "被引惯例", "边界语义", "不得默认照抄", "预算时限", "候选上限 6 条", "默认关闭", "覆盖矩阵有未查项", "逐文件 hash"):
    if kw not in _evals_text:
        errors.append(f"evals.json 缺新行为覆盖关键词: {kw}")
# 触发例不得静默丢失 RSI 用法覆盖（RSI-011）与 RSI-018 触发硬约束覆盖：正例须含 RSI 沉淀入口与显式点名，负例须含非 RSI 用法的普通 review、无循环表述的 review 并修复与英文普通短语 review once——按极性分别断言，防关键词跨极性对冲（一词同时出现在正负例时删负例不红灯）
_trig = json.loads((ROOT / "evals" / "trigger-evals.json").read_text(encoding="utf-8"))
_pos_q = "\n".join(t["query"] for t in _trig if t["should_trigger"])
_neg_q = "\n".join(t["query"] for t in _trig if not t["should_trigger"])
for kw in ("按 RSI", "/review-once"):
    if kw not in _pos_q:
        errors.append(f"trigger-evals.json 正例缺触发覆盖关键词: {kw}")
for kw in ("帮我 review", "并修复", "review once"):
    if kw not in _neg_q:
        errors.append(f"trigger-evals.json 负例缺触发覆盖关键词: {kw}")

# —— 图-契约词汇登记表（RSI-007）——
# 契约 11 态必须在图示资产可追踪：节点 id/label/sublabel 或边 label 至少一处出现
# （免责声明仅适用于 CONVERGENCE_GATE：契约自注非终态，以边标签呈现即可追踪）
DIAGRAM_TEXT = json.dumps(cand, ensure_ascii=False)
_traceable = {
    "BASELINE": "request" in DIAGRAM_TEXT and "建立基线 BASELINE" in DIAGRAM_TEXT,
    "REVIEW": any(s["id"] == "review" for s in cand["states"]),
    "REPORT": any(s["id"] == "report" for s in cand["states"]),
    "FIX": any(s["id"] == "fix" for s in cand["states"]),
    "VERIFY": any(s["id"] == "verify" for s in cand["states"]),
    "CONVERGENCE_GATE": "收敛门" in DIAGRAM_TEXT,  # 边标签表示（契约自注非终态，可追踪即可）
    "CONVERGED": any(s["id"] == "converged" for s in cand["states"]),
    "SELF_REVIEWED": any(s["id"] == "self_reviewed" for s in cand["states"]),
    "DISPUTED": any(s["id"] == "disputed" for s in cand["states"]),
    "BOUNDED_STOP": any(s["id"] == "bounded" for s in cand["states"]),
    "BLOCKED": any(s["id"] == "blocked" for s in cand["states"]),
}
for st, ok in _traceable.items():
    if not ok:
        errors.append(f"图示资产缺契约状态的可追踪呈现: {st}")
# DISPUTED 两条出边必须在图上可追踪（RSI-007）
_edges = {(t["from"], t["to"]) for t in cand["transitions"]}
for pair in [("disputed", "converged"), ("disputed", "bounded")]:
    if pair not in _edges:
        errors.append(f"图示缺 DISPUTED 关键转移: {pair[0]}->{pair[1]}")
# 终态集合与交付格式四选一一致（图的终态节点 = 收敛/自审收敛/有界停止/阻塞）
_terminal_nodes = {s["id"] for s in cand["states"] if s["lane"] == "terminal"}
if _terminal_nodes != {"converged", "self_reviewed", "bounded", "blocked"}:
    errors.append(f"图终态节点集与契约四终态不一致: {sorted(_terminal_nodes)}")
# HTML 与 candidate 同步（节点集一致）
_html_nodes = set()
import re as _re
for m in _re.finditer(r'data-node-id="([a-z_]+)"', html):
    _html_nodes.add(m.group(1))
if _html_nodes != {s["id"] for s in cand["states"]}:
    errors.append(f"HTML 与 candidate.json 节点集漂移: {sorted(_html_nodes ^ {s['id'] for s in cand['states']})}")

# —— 现状矩阵打印（漂移对比用） ——
print("[states] 契约 11 态 × 运行时文档覆盖矩阵（●=出现）：")
hdr = f"  {'state':<18}" + "".join(f"{n[:12]:>14}" for n in RUNTIME) + f"{'candidate.json':>16}{'html':>8}"
print(hdr)
for s in STATES:
    row = f"  {s:<18}"
    for name in RUNTIME:
        row += f"{'●':>14}" if re.search(rf"\b{s}\b", texts[name]) else f"{'·':>14}"
    row += f"{'●':>16}" if _traceable[s] else f"{'·':>16}"
    row += f"{'●':>8}" if s in html or s.lower() in html else f"{'·':>8}"
    print(row)
print(f"[states] Fingerprint 5 态: " + ", ".join(f"{s}={'●' if s in texts['review-contract'] else '·'}" for s in FINGERPRINT))
cand_ids = [st["id"] for st in cand["states"]]
print(f"[states] candidate.json 节点({len(cand_ids)}): {', '.join(cand_ids)}")
for e in errors:
    print("  FAIL:", e)
print(f"[states] errors={len(errors)}")
sys.exit(1 if errors else 0)
