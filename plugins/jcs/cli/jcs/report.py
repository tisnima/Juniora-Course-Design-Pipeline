"""`jcs report pilot`: the gate-2 page (reports/qa-pilot.md).

One file the human reads: QA numbers, open findings, the lesson's riskiest steps,
then the whole lesson as the learner will meet it, with components rendered.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from . import blueprint as bpmod
from .content import load_lessons, split_token, TOKEN_LINE_RE
from .lint import BLANK_RE, lint_workspace
from .testrun import test_workspace


def render_component(c: dict) -> str:
    t = c.get("type")
    if t == "multi_choice":
        correct = set(c.get("correct") or [])
        lines = [f"> **سؤال چندگزینه‌ای**: {c.get('title')}"]
        lines += [f"> - {'✅' if i in correct else '⬜'} {ch}" for i, ch in enumerate(c.get("choices") or [])]
        lines += [f"> - توضیح: {c.get('description') or '-'}",
                  f"> - بازخورد درست: {c.get('correct_answer_text') or '-'}",
                  f"> - بازخورد غلط: {c.get('wrong_answer_text') or '-'}"]
        return "\n".join(lines)
    if t == "code_completion":
        code = "\n".join(str(v) for v in (c.get("codes") or {}).values())
        shown = BLANK_RE.sub(lambda m: "⟦____⟧", code)
        buttons = BLANK_RE.findall(code) + [str(x) for x in (c.get("extra_buttons") or [])]
        return "\n".join([
            f"> **تکمیل کد** `{c.get('slug')}` ({c.get('cc_type')})", ">", "> ```",
            *[f"> {ln}" for ln in shown.splitlines()], "> ```",
            f"> - دکمه‌ها: {' · '.join(f'`{b}`' for b in buttons)}",
            f"> - جواب: {' · '.join(f'`{b}`' for b in BLANK_RE.findall(code))}",
            f"> - خروجی: `{(c.get('expected_output') or '').strip()}`",
            f"> - بازخورد غلط: {c.get('wrong_answer_text') or '-'}"])
    if t == "completion":
        return (f"> **تکمیل‌کردنی** `{c.get('slug')}`: {c.get('title')}\n> {c.get('content')}\n"
                + "\n".join(f"> - regex {i + 1}: `{a.get('regex')}`" for i, a in enumerate(c.get("answers") or [])))
    if t == "interactive":
        return f"> **سؤال تعاملی** `{c.get('slug')}`: {c.get('title')}\n" + "\n".join(
            f"> - {ch} → {co}" for ch, co in zip(c.get("choices") or [], c.get("contents") or []))
    if t == "chatbot":
        return f"> **چت‌بات** `{c.get('slug')}`: {c.get('title')} (حداکثر {c.get('messages_count_limit')} پیام)"
    if t == "web_preview":
        return f"> **وب‌پریوی** `{c.get('slug')}`: `{c.get('path')}`"
    return f"> **{t}** `{c.get('slug')}`"


def _rel(ws: Path, path) -> str:
    """Workspace-relative path for a finding (absolute paths are noise on a gate page)."""
    text = str(path).replace("\\", "/")
    for root in {str(ws).replace("\\", "/"), str(ws.resolve()).replace("\\", "/")}:
        if text.lower().startswith(root.lower() + "/"):
            return text[len(root) + 1:]
    return text


def _finding_where(ws: Path, bp: dict, lesson_key: str, f) -> str:
    """«زیربخش ۳» for a step file, «سؤال «…»» for a component file, else the relative path."""
    from . import gatepage as gp
    rel = _rel(ws, f.path)
    m = re.search(r"/(s\d+)-(\d+)\.md", rel)
    if m:
        return f"زیربخش {gp.fa(int(m.group(2)))}"
    if "/components/" in rel:
        return "یکی از سؤال‌ها (" + rel.rsplit("/", 1)[-1].split(":")[0] + ")"
    return rel


def _lesson_page(ws: Path, bp: dict, lesson_key: str, level: int) -> tuple[list[str], int, int]:
    h = "#" * level
    lessons = load_lessons(ws, lesson_key)
    if not lessons:
        raise ValueError(f"{lesson_key}: no such lesson folder")
    lesson = lessons[0]
    lint = lint_workspace(ws, lesson_key)
    tests = test_workspace(ws, lesson_key)
    findings = lint + tests
    errors = [f for f in findings if f.severity == "error"]
    warns = [f for f in findings if f.severity == "warning"]
    plan = [s for s in bpmod.walk(bp) if f"{s.chapter}/{s.lesson}" == lesson_key]
    risk = [r for r in bpmod.churn_risk(bp) if r[1].startswith(lesson_key + "/")][:5]
    comps = lesson.components.values()
    by_type: dict[str, int] = {}
    for c in comps:
        by_type[c.get("type")] = by_type.get(c.get("type"), 0) + 1

    from . import gatepage as gp
    types = [t for t, n in by_type.items() for _ in range(n)]
    out = [f"{h} {gp.lesson_label(bp, lesson_key)}", "",
           f"- هدف: {lesson.meta.get('goal', '-')}",
           f"- زیربخش‌ها: {gp.fa(len(lesson.steps))} · سؤال‌ها و کامپوننت‌ها: {gp.count_types(types)}",
           f"- جملهٔ آخر درس برای درس بعد: {bpmod.next_hook(lesson.meta) or '-'}", "",
           f"{h}# بررسی خودکار: {gp.fa(len(errors))} خطا، {gp.fa(len(warns))} هشدار", ""]
    out += [f"- {_finding_where(ws, bp, lesson_key, f)}: {gp.msg_fa(f.message)} ({f.rule})"
            for f in errors + warns] or ["- همه سبز ✅"]
    out += ["", f"{h}# زیربخش‌هایی که احتمال ریزش توشون بیشتره (تخمین از آمار)", ""]
    out += [f"- زیربخش {gp.fa(int(path.rsplit('-', 1)[-1]))}: "
            f"{'، '.join(bpmod.RISK_FA.get(w, w) for w in why.split(', '))}"
            for score, path, why in risk if why and why != "-"] or ["- چیز خاصی نیست"]
    out += ["", f"{h}# متن کامل درس (همون چیزی که در پیش‌نمایش هست، به‌صورت متن)", ""]
    sections = {s.get("id"): s.get("title") for s in lesson.meta.get("sections", [])}
    current = None
    for st in plan or []:
        sid = st.data.get("id")
        if st.section != current:
            current = st.section
            out += [f"{h}## بخش {gp.fa(str(current).lstrip('s'))}: {sections.get(current, '')}", ""]
        sf = lesson.steps.get(sid)
        out += [f"{h}### زیربخش {gp.fa(str(sid).split('-')[-1].lstrip('0') or '0')}: {st.data.get('title')}", ""]
        if sf is None:
            out += ["**(فایل این زیربخش نوشته نشده)**", ""]
            continue
        for line in sf.body.splitlines():
            m = TOKEN_LINE_RE.match(line.strip())
            parts = split_token(m.group(1)) if m else None
            if parts and parts[1] in lesson.components:
                out.append(render_component(lesson.components[parts[1]]))
            else:
                out.append(re.sub(r"^(#{1,2}) ", h + "#### ", line))
        out.append("")
    return out, len(errors), len(warns)


def pilot_report(ws: Path, lesson_keys: str | list[str] | None = None) -> Path:
    """Gate-2 page for one or more pilot lessons (default: the blueprint's pilot list)."""
    bp_path = ws / "blueprint.yaml"
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    if isinstance(lesson_keys, str):
        lesson_keys = [lesson_keys]
    keys = list(lesson_keys or bpmod.pilot_lessons(bp))
    if not keys:
        raise ValueError("no pilot lesson: give one, or set `pilot:` in blueprint.yaml")
    from . import gatepage as gp
    from .preview import build as build_preview
    build_preview(ws, keys)
    pages = [(k, *_lesson_page(ws, bp, k, 2)) for k in keys]
    out = ["# درس نمونه", "",
           "**اول پیش‌نمایش رو باز کن:** `reports/preview/index.html` (با مرورگر؛ شبیه گوشی). "
           "سؤال‌ها رو جواب بده و وب‌پریوی‌ها رو امتحان کن. کادر زرد یعنی تصویری که هنوز ساخته نشده.", ""]
    out += gp.questions_block(ws, "pilot")
    out += ["## وضعیت", "", "| درس | خطا | هشدار |", "|---|---|---|"]
    out += [f"| {gp.lesson_label(bp, k)} | {gp.fa(e)} | {gp.fa(w)} |" for k, _, e, w in pages]
    for _, page, _, _ in pages:
        out += ["", "---", ""] + page
    report = ws / "reports" / "qa-pilot.md"
    report.parent.mkdir(exist_ok=True)
    report.write_text("\n".join(out) + "\n", encoding="utf-8")
    return report


def lesson_statuses(ws: Path, only: str | None = None) -> list:
    """Review status of every written lesson (or one), with its own lint/test error count."""
    from . import review
    spec_path = ws / "spec.yaml"
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path.exists() else {}
    rubric_min = (((spec or {}).get("acceptance") or {}).get("qa") or {}).get("rubric_min", review.RUBRIC_MIN)
    out = []
    for le in load_lessons(ws, only):
        types = {c.get("type") for c in le.components.values()}
        errs = sum(f.severity == "error" for f in lint_workspace(ws, le.key) + test_workspace(ws, le.key))
        out.append(review.status(ws, le.key, types, errs, rubric_min=rubric_min))
    return out


def qa_report(ws: Path) -> Path:
    """reports/qa.md: the course-level QA page shown before the sync plan (gate 3)."""
    lint = lint_workspace(ws)
    tests = test_workspace(ws)
    findings = lint + tests
    errors = [f for f in findings if f.severity == "error"]
    warns = [f for f in findings if f.severity == "warning"]
    sts = lesson_statuses(ws)
    bp_path = ws / "blueprint.yaml"
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    passed = sum(s.verdict == "PASS" for s in sts)
    escalated = [s for s in sts if s.verdict == "ESCALATE"]
    out = ["# QA دوره", "",
           f"- درس‌نامه‌ها: {len(sts)} · PASS: {passed} · نیاز به نظر تو (ESCALATE): {len(escalated)}",
           f"- lint و test کل دوره: {len(errors)} خطا، {len(warns)} هشدار", ""]
    if escalated:
        out += ["## نیاز به نظر تو", ""]
        for s in escalated:
            out.append(f"### `{s.lesson}` (بعد از {s.round} دور)")
            out += [f"- **{i['severity']}** `{i['checklist']}` {i['where']}: {i['evidence']} ({i['state']})"
                    for i in s.open_issues if i["severity"] in ("blocker", "major")] \
                or [f"- فقط {sum(i['severity'] == 'minor' for i in s.open_issues)} ایراد ریز باز مونده"
                    if s.open_issues else "- (فقط امتیاز rubric پایینه)"]
            out.append("")
    out += ["## وضعیت ریویو هر درس‌نامه", "",
            "| درس‌نامه | دور | وضعیت | blocker/major باز | کمترین امتیاز | خطای lint/test | منتقد جامانده |",
            "|---|---|---|---|---|---|---|"]
    for s in sts:
        hard = sum(i["severity"] in ("blocker", "major") for i in s.open_issues)
        out.append(f"| `{s.lesson}` | {s.round} | {s.verdict} | {hard} | "
                   f"{s.min_score if s.min_score is not None else '-'} | {s.machine_errors} | "
                   f"{', '.join(s.missing_critics) or '-'} |")
    low = []
    for s in sts:
        for p in s.personas:
            for slug, v in (p.get("first_try") or {}).items():
                if isinstance(v, (int, float)) and v < 0.5:
                    low.append((v, s.lesson, slug, p.get("persona")))
    out += ["", "## سؤال‌هایی با first-try پیش‌بینی‌شدهٔ زیر ۵۰٪ (R8)", ""]
    out += [f"- `{slug}` در `{lesson}`: {v:.0%} برای {persona}" for v, lesson, slug, persona in sorted(low)] or ["- هیچ"]
    out += ["", "## خطاهای lint و test", ""]
    out += [f"- `{f.rule}` {f.severity} `{_rel(ws, f.path)}`: {f.message}" for f in errors + warns] or ["- همه سبز ✅"]
    out += ["", "## ۱۰ زیربخش پرریسک (تخمین playbook)", ""]
    out += [f"- {score} `{path}`: {why}" for score, path, why in bpmod.churn_risk(bp or {})[:10]] or ["- -"]
    report = ws / "reports" / "qa.md"
    report.parent.mkdir(exist_ok=True)
    report.write_text("\n".join(out) + "\n", encoding="utf-8")
    return report


def audit_report(ws: Path) -> Path:
    """reports/audit.md (revise mode): what is wrong with the live course, before the change-spec."""
    import json
    from collections import Counter
    from . import analytics
    lint = lint_workspace(ws)
    tests = test_workspace(ws)
    ex_path = ws / ".jcs" / "export" / "findings.json"
    exported = json.loads(ex_path.read_text(encoding="utf-8")) if ex_path.exists() else []
    findings = lint + tests
    errors = [f for f in findings if f.severity == "error"]
    by_rule = Counter(f.rule for f in findings)
    out = ["# audit دورهٔ فعلی", "",
           f"- خطای export: {sum(e['severity'] == 'error' for e in exported)} · lint/test: {len(errors)} خطا، "
           f"{len(findings) - len(errors)} هشدار", ""]
    bug = [e for e in exported if e["rule"] == "EX-002"]
    if bug:
        out += ["## فوری: سؤال‌هایی که روی سایت جواب اشتباه نشون می‌دن (mcp-gaps #4)", ""]
        out += [f"- `{e['path']}`: {e['message']}" for e in bug] + [""]
    has_data = any((ws / analytics.DIR / f"card-{c}.json").exists() for c in analytics.CARDS)
    if has_data:
        s = analytics.analyse(ws)
        out += ["## شواهد Metabase", "",
                f"- زیربخش‌های با ریزش ≥ {analytics.QUIT_BUG_PCT:.0f}٪: {len(s['bugs'])} · سؤال‌های first-try زیر "
                f"{analytics.FIRST_TRY_MIN:.0f}٪: {len(s['hard_questions'])} · regex سخت‌گیر: {len(s['strict_regex'])}",
                "- جزئیات: reports/analytics.md", ""]
        analytics.report(ws)
    else:
        out += ["## شواهد Metabase", "", "- هنوز import نشده (skill `course-analytics`).", ""]
    out += ["## قاعده‌هایی که بیشتر نقض شدن", ""]
    out += [f"- `{r}` × {n}" for r, n in by_rule.most_common(12)] or ["- هیچ"]
    out += ["", "## همهٔ خطاها", ""]
    out += [f"- `{f.rule}` `{f.path}`: {f.message}" for f in errors[:150]] or ["- هیچ"]
    if len(errors) > 150:
        out.append(f"- … و {len(errors) - 150} مورد دیگه (`lint --json`)")
    out += ["", "## export", ""] + ([f"- `{e['rule']}` `{e['path']}`: {e['message']}" for e in exported] or ["- تمیز"])
    p = ws / "reports" / "audit.md"
    p.parent.mkdir(exist_ok=True)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return p
