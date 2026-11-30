"""Metabase evidence for one course (dashboard 155 cards, filtered by course slug).

The `analyst` agent runs the saved questions through the Metabase MCP tool and saves each
result verbatim; the CLI imports, maps rows to local keys and writes the report:
  analytics import --card 2920 <file>   (2920 churn points, 2917 blocker questions, 2921 funnel)
  analytics report                      → reports/analytics.md (+ .jcs/analytics/summary.json)
Churn points are matched to local steps by subsection title (and section title), questions
by slug. The report also scores the playbook's predictions (blueprint churn risk, the
learner-simulator's first-try) against what learners really did.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

import yaml

from . import blueprint as bpmod

CARDS = {2920: "churn points (subsections, problems, lesson pages)", 2917: "blocker questions",
         2921: "course funnel"}
DIR = Path(".jcs") / "analytics"
QUIT_BUG_PCT = 30.0          # R11: a step that loses ≥ 30 % of arrivals is probably broken
FIRST_TRY_MIN = 50.0         # R8
REGEX_NEVER_RIGHT = 30.0     # R9: completion never-right above this → regex too strict


def _norm(text: str) -> str:
    t = (text or "").replace("‌", " ").replace("ي", "ی").replace("ك", "ک")
    t = t.translate(str.maketrans("0123456789٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹۰۱۲۳۴۵۶۷۸۹"))
    return re.sub(r"\s+", " ", re.sub(r"[!؟?.،,:«»\"']", "", t)).strip()


def import_card(ws: Path, card: int, path: Path) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):                      # MCP content blocks
        data = next(json.loads(b["text"]) for b in data if isinstance(b, dict) and "text" in b)
    cols = [c["name"] if isinstance(c, dict) else c for c in data.get("cols", [])]
    rows = [dict(zip(cols, r)) for r in data.get("rows", [])]
    out = ws / DIR / f"card-{card}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"card": card, "name": CARDS.get(card, ""), "truncated": data.get("truncated"),
                               "imported_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                               "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    return len(rows)


def _rows(ws: Path, card: int) -> list[dict] | None:
    p = ws / DIR / f"card-{card}.json"
    return json.loads(p.read_text(encoding="utf-8"))["rows"] if p.exists() else None


QUESTION_TYPE = {"multiple choice": "multi_choice", "code completion": "code_completion",
                 "completion": "completion", "interactive": "interactive"}


def _local_steps(bp: dict) -> list[dict]:
    """Every blueprint step with its key, its title and its section's title (as on the site)."""
    out = []
    for ch in bp.get("chapters") or []:
        for le in ch.get("lessons") or []:
            for se in le.get("sections") or []:
                for st in se.get("steps") or []:
                    out.append({"key": f"{ch.get('id')}/{le.get('id')}/{se.get('id')}/{st.get('id')}",
                                "title": st.get("title", ""), "section": se.get("title", "")})
    return out


def _spearman(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 4:
        return None

    def ranks(v):
        order = sorted(range(n), key=lambda i: v[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return round(num / den, 2) if den else None


def predicted_first_try(ws: Path) -> dict[str, float]:
    """Mean first-try the learner-simulator predicted per component slug (latest round)."""
    out: dict[str, list[float]] = {}
    for f in (ws / "reviews").glob("*/r*/learner.yaml") if (ws / "reviews").exists() else []:
        data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        for p in data.get("personas") or []:
            for slug, v in (p.get("first_try") or {}).items():
                if isinstance(v, (int, float)):
                    out.setdefault(slug, []).append(float(v))
    return {k: sum(v) / len(v) for k, v in out.items()}


def analyse(ws: Path) -> dict:
    bp_path = ws / "blueprint.yaml"
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    bp = bp or {}
    steps = _local_steps(bp)
    by_title: dict[str, list[dict]] = {}
    for s in steps:
        by_title.setdefault(_norm(s["title"]), []).append(s)
    churn, unmatched = [], []
    for r in _rows(ws, 2920) or []:
        cands = by_title.get(_norm(r.get("subsection") or r.get("item") or ""), [])
        if len(cands) > 1:
            cands = [c for c in cands if _norm(c["section"]) == _norm(r.get("section") or "")] or cands
        key = cands[0]["key"] if cands else None
        entry = {**r, "key": key}
        (churn if key else unmatched).append(entry)
    questions = []
    for r in _rows(ws, 2917) or []:
        qtype = QUESTION_TYPE.get(str(r.get("question_type", "")).lower(), str(r.get("question_type")))
        questions.append({**r, "key": f"comp:{qtype}:{r.get('question_slug')}"})
    risk = {path: score for score, path, _ in bpmod.churn_risk(bp)}
    pairs = [(risk[c["key"]], float(c["quit_pct"])) for c in churn if c["key"] in risk and c.get("quit_pct") is not None]
    pred = predicted_first_try(ws)
    ft_pairs = [(pred[q["question_slug"]] * 100, float(q["first_try_right_pct"])) for q in questions
                if q.get("question_slug") in pred and q.get("first_try_right_pct") is not None]
    summary = {
        "churn_points": churn, "unmatched": unmatched, "questions": questions,
        "funnel": _rows(ws, 2921),
        "bugs": [c for c in churn + unmatched if (c.get("quit_pct") or 0) >= QUIT_BUG_PCT],
        "hard_questions": [q for q in questions if (q.get("first_try_right_pct") or 100) < FIRST_TRY_MIN],
        "strict_regex": [q for q in questions if "ompletion" in str(q.get("question_type"))
                         and (q.get("never_right_pct") or 0) >= REGEX_NEVER_RIGHT],
        "risk_vs_quit_spearman": _spearman([a for a, _ in pairs], [b for _, b in pairs]),
        "first_try_mae": round(sum(abs(a - b) for a, b in ft_pairs) / len(ft_pairs), 1) if ft_pairs else None,
        "first_try_pairs": len(ft_pairs),
    }
    out = ws / DIR / "summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary


def report(ws: Path) -> Path:
    s = analyse(ws)
    out = ["# داده‌های واقعی دوره (Metabase)", ""]
    if not any(_rows(ws, c) is not None for c in CARDS):
        out += ["هنوز داده‌ای import نشده. skill `course-analytics` رو ببین."]
    funnel = s["funnel"] or []
    if funnel:
        out += ["## قیف دوره (کارت 2921)", ""]
        cols = list(funnel[0])
        out += ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        out += ["| " + " | ".join(str(r.get(c, "")) for c in cols) + " |" for r in funnel[:5]]
        out.append("")
    out += [f"## احتمال باگ: زیربخش‌هایی که ≥ {QUIT_BUG_PCT:.0f}٪ رسیده‌ها رو از دست می‌دن (R11)", ""]
    out += [f"- `{c.get('key') or '?'}` {c.get('subsection') or c.get('item')}: {c.get('quit_pct')}٪ "
            f"({c.get('learners_quit_here')} از {c.get('learners_arrived')}) · {c.get('step_type')}" for c in s["bugs"]] \
        or ["- هیچ"]
    out += ["", "## ۱۰ نقطهٔ اول ریزش (کارت 2920)", "",
            "| زیربخش | محلی | نوع | جایگاه | ٪ دوره | رسیده | رها کرده | ٪ |", "|---|---|---|---|---|---|---|---|"]
    top = sorted(s["churn_points"] + s["unmatched"], key=lambda c: -(c.get("learners_quit_here") or 0))[:10]
    for c in top:
        out.append(f"| {c.get('subsection') or c.get('item')} | `{c.get('key') or '-'}` | {c.get('step_type')} | "
                   f"{c.get('position')} | {c.get('course_progress_pct')} | {c.get('learners_arrived')} | "
                   f"{c.get('learners_quit_here')} | {c.get('quit_pct')} |")
    out += ["", f"## سؤال‌های سخت: first-try زیر {FIRST_TRY_MIN:.0f}٪ (R8, کارت 2917)", ""]
    out += [f"- `{q['question_slug']}` ({q.get('question_type')}): first-try {q.get('first_try_right_pct')}٪، "
            f"هیچ‌وقت درست نشد {q.get('never_right_pct')}٪، مسدود {q.get('blocked_pct')}٪، "
            f"میانگین تلاش {q.get('avg_tries_when_never_right')}" for q in s["hard_questions"]] or ["- هیچ"]
    out += ["", f"## regex احتمالاً سخت‌گیر: جای خالی با never-right ≥ {REGEX_NEVER_RIGHT:.0f}٪ (R9)", ""]
    out += [f"- `{q['question_slug']}`: {q.get('never_right_pct')}٪" for q in s["strict_regex"]] or ["- هیچ"]
    out += ["", "## پیش‌بینی در برابر واقعیت", "",
            f"- همبستگی رتبه‌ای ریسک ریزش blueprint با ریزش واقعی: {s['risk_vs_quit_spearman'] if s['risk_vs_quit_spearman'] is not None else 'دادهٔ کافی نیست'}",
            f"- خطای میانگین first-try پیش‌بینی‌شده (شبیه‌ساز) با واقعی: "
            f"{str(s['first_try_mae']) + ' واحد درصد روی ' + str(s['first_try_pairs']) + ' سؤال' if s['first_try_mae'] is not None else 'دادهٔ کافی نیست'}",
            "", "اگه همبستگی پایین یا خطا زیاده، در retro وزن‌های churn_risk و دستور learner-simulator رو بازبینی کن."]
    if s["unmatched"]:
        out += ["", f"({len(s['unmatched'])} ردیف به زیربخش محلی وصل نشد: عنوانشون در blueprint نیست.)"]
    p = ws / "reports" / "analytics.md"
    p.parent.mkdir(exist_ok=True)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return p
