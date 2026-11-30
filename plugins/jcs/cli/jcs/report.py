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
        lines = [f"> **سؤال چندگزینه‌ای** `{c.get('slug')}`: {c.get('title')}"]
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


def pilot_report(ws: Path, lesson_key: str) -> Path:
    lessons = load_lessons(ws, lesson_key)
    if not lessons:
        raise ValueError(f"{lesson_key}: no such lesson folder")
    lesson = lessons[0]
    lint = lint_workspace(ws, lesson_key)
    tests = test_workspace(ws, lesson_key)
    findings = lint + tests
    errors = [f for f in findings if f.severity == "error"]
    warns = [f for f in findings if f.severity == "warning"]
    bp_path = ws / "blueprint.yaml"
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    plan = [s for s in bpmod.walk(bp) if f"{s.chapter}/{s.lesson}" == lesson_key]
    risk = [r for r in bpmod.churn_risk(bp) if r[1].startswith(lesson_key + "/")][:5]
    comps = lesson.components.values()
    by_type: dict[str, int] = {}
    for c in comps:
        by_type[c.get("type")] = by_type.get(c.get("type"), 0) + 1

    out = [f"# درس pilot: {lesson.meta.get('title', lesson_key)}", "",
           f"- درس: `{lesson_key}` · هدف: {lesson.meta.get('goal', '-')}",
           f"- گام‌ها: {len(lesson.steps)} (blueprint: {len(plan)}) · کامپوننت‌ها: "
           + (", ".join(f"{k}×{v}" for k, v in sorted(by_type.items())) or "-"),
           f"- قلاب فردا: {lesson.meta.get('tomorrow_hook') or '-'}", "",
           f"## QA: {len(errors)} خطا، {len(warns)} هشدار", ""]
    out += [f"- `{f.rule}` {f.severity} `{f.path}`: {f.message}" for f in errors + warns] or ["- همه سبز ✅"]
    out += ["", "## گام‌های پرریسک این درس (playbook)", ""]
    out += [f"- {score} `{path}`: {why}" for score, path, why in risk] or ["- -"]
    out += ["", "---", "", "## متن کامل درس", ""]
    sections = {s.get("id"): s.get("title") for s in lesson.meta.get("sections", [])}
    current = None
    for st in plan or []:
        sid = st.data.get("id")
        if st.section != current:
            current = st.section
            out += [f"### بخش {current}: {sections.get(current, '')}", ""]
        sf = lesson.steps.get(sid)
        out += [f"#### گام `{sid}`: {st.data.get('title')}", ""]
        if sf is None:
            out += ["**(فایل این گام نوشته نشده)**", ""]
            continue
        for line in sf.body.splitlines():
            m = TOKEN_LINE_RE.match(line.strip())
            parts = split_token(m.group(1)) if m else None
            if parts and parts[1] in lesson.components:
                out.append(render_component(lesson.components[parts[1]]))
            else:
                out.append(re.sub(r"^(#{1,2}) ", "##### ", line))
        out.append("")
    report = ws / "reports" / "qa-pilot.md"
    report.parent.mkdir(exist_ok=True)
    report.write_text("\n".join(out) + "\n", encoding="utf-8")
    return report
