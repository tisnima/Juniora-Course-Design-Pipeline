"""`jcs lint`: deterministic checks on written lessons (structure, Persian, components).

Rule families: LS = structure/tokens, LL = language, LC = components.
Every rule has a good and a bad fixture in tests/test_lint.py.
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import yaml

from . import blueprint as bpmod
from . import persian
from .content import (QUESTION_TYPES, TOKEN_LINE_RE, Lesson, body_lines_outside_code, load_lessons,
                      split_token, token_for)
from .spec_lint import Finding

RULES = {
    "LS-001": "blueprint step without a file, or a step file not in the blueprint",
    "LS-002": "step front matter missing or wrong",
    "LS-003": "embed token not alone on its line with blank lines around",
    "LS-004": "question token is not the last element / more than one question in a step",
    "LS-005": "token points to a missing component file or the wrong type",
    "LS-006": "step does not embed the component the blueprint planned",
    "LS-007": "heading rule: `#` only in the lesson's first step, `##` after",
    "LS-008": "unbalanced <details>",
    "LS-009": "stray % in prose",
    "LS-010": "placeholder left (TODO / IMAGE_PLACEHOLDER)",
    "LS-011": "code fence without a known language",
    "LS-012": "component slug used twice in the course",
    "LL-001": "Arabic ي/ك instead of Persian ی/ک",
    "LL-002": "missing half-space after می/نمی",
    "LL-003": "em dash in Persian text",
    "LL-004": "ASCII quotes around Persian words (use «»)",
    "LL-005": "comma before «و»",
    "LL-006": "emoji: > 1 per paragraph, or any in assessment text",
    "LL-007": "formal/written verb form (use the spoken form)",
    "LL-008": "cliché or filler",
    "LL-009": "sentence or paragraph too long",
    "LL-010": "Latin digits in Persian prose",
    "LL-011": "bare URL",
    "LL-012": "hamza misspelling (رییس → رئیس, مساله → مسئله)",
    "LL-013": "not the Academy's preferred spelling (اطاق → اتاق, بلیط → بلیت)",
    "LL-014": "ezafe after silent «ه» must be «هٔ», not «ه‌ی»",
    "LL-015": "half-space after silent «ه» (خانه‌ای، خانه‌ها)",
    "LL-016": "stray or doubled half-space",
    "LC-001": "component file missing required fields",
    "LC-002": "multi-choice rules (2-4 choices, one answer, no «همه‌ی موارد», index range)",
    "LC-003": "correct-answer positions unbalanced across the course",
    "LC-004": "code-completion rules (blanks, trap rule, feedback)",
    "LC-005": "completion rules (≤ 2 blanks, regex compiles, ≥ 10 positive / ≥ 3 negative samples)",
    "LC-006": "chatbot rules (no initial_message, safety block, message cap)",
    "LC-007": "interactive rules (2-4 choices, one content per choice)",
    "LC-008": "web preview file missing",
    "LX-001": "blueprint lesson has no content folder (course-level)",
    "LX-002": "more than one chatbot / interactive in a chapter (written content)",
    "LX-003": "component count above the spec cap (written content)",
}

KNOWN_FENCES = {"python-editor", "cpp-editor", "python", "cpp", "html", "css", "js", "javascript", "json",
                "text", "bash", "markdown", "yaml", "sql", "mermaid", "web-editor"}
BLANK_RE = re.compile(r"\[\[(.*?)\]\]", re.S)
INLINE_CODE_RE = re.compile(r"`[^`]*`")
URL_RE = re.compile(r"https?://\S+")
TOKEN_ANY_RE = re.compile(r"%[A-Za-z][A-Za-z0-9_.\-]*%")
MD_LINK_RE = re.compile(r"\]\([^)]*\)")
PERSIAN = r"؀-ۿ"
# words that start with می/نمی but are not verbs (false positives of LL-002)
MI_NOUNS = ("میز", "میوه", "میله", "میخ", "میش", "میل", "میدان", "میراث", "میان", "میانگین", "میلیون",
            "میلیارد", "میکروب", "میکروسکوپ", "میمون", "میهن", "میگو", "میکروفون", "میکس", "مینی", "میزان", "میهمان",
            "میلاد", "میترا", "میرزا", "نمیر")
MI_RE = re.compile(rf"(?<![{PERSIAN}‌])(نمی|می)([{PERSIAN}]+)")
FORMAL = ["می‌باشد", "می‌باشند", "نمی‌باشد", "می‌گردد", "گردید", "می‌نماید", "نموده", "نمایید",
          "می‌شود", "نمی‌شود", "می‌توانید", "می‌بایست", "جهت ", "بدین ", "لذا", "فلذا"]
CLICHES = ["قلب تپنده", "منحصربه‌فرد", "منحصر به فرد", "بی‌نظیر", "فوق‌العاده جذاب", "دنیای شگفت‌انگیز",
           "سفر هیجان‌انگیز", "همان‌طور که می‌دانید", "لازم به ذکر است", "قابل توجه است", "در این راستا"]
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF]")
BANNED_CHOICES = ["همهٔ موارد", "همه‌ی موارد", "همه موارد", "هیچ‌کدام", "هیچکدام", "همهٔ گزینه‌ها", "همه‌ی گزینه‌ها", "موارد ۱ و ۲"]
CODEY_RE = re.compile(r"[(){}\[\]=<>;]|^\s*[a-z_]+\s*$|print|def |import ")


def _mask(line: str) -> str:
    """Hide inline code, tokens, URLs and link targets before language checks."""
    for rx in (INLINE_CODE_RE, TOKEN_ANY_RE, URL_RE, MD_LINK_RE):
        line = rx.sub(lambda m: " " * len(m.group(0)), line)
    return line


def _texts_of_component(c: dict) -> list[tuple[str, str]]:
    out = []
    for k in ("title", "description", "correct_answer_text", "wrong_answer_text", "content"):
        if isinstance(c.get(k), str):
            out.append((k, c[k]))
    for k in ("choices", "contents"):
        if k == "choices" and c.get("force_ltr_choices"):
            continue  # code choices: Persian prose rules do not apply
        for i, v in enumerate(c.get(k) or []):
            if isinstance(v, str):
                out.append((f"{k}[{i}]", v))
    return out


class _Ctx:
    def __init__(self, ignore: set[str]):
        self.findings: list[Finding] = []
        self.ignore = ignore

    def add(self, rule, sev, path, msg):
        if rule not in self.ignore:
            self.findings.append(Finding(rule, sev, str(path), msg))


# ---------------------------------------------------------------------------
def check_language(ctx: _Ctx, where: str, text: str, assessment: bool = False) -> None:
    paragraphs, para = [], []
    for no, raw, in_fence in body_lines_outside_code(text):
        if in_fence:
            continue
        line = _mask(raw)
        loc = f"{where}:{no}"
        if "ي" in line or "ك" in line:
            ctx.add("LL-001", "error", loc, "use Persian ی/ک, not Arabic ي/ك")
        for rule, sev, msg in persian.check(line):
            ctx.add(rule, sev, loc, msg)
        for m in MI_RE.finditer(line):
            word = m.group(0)
            if not word.startswith(MI_NOUNS) and len(m.group(2)) > 1:
                ctx.add("LL-002", "error", loc, f"«{word}» → «{m.group(1)}‌{m.group(2)}»")
        if "—" in line:
            ctx.add("LL-003", "error", loc, "no em dash in Persian text; use a comma, colon or a new sentence")
        if re.search(rf'[{PERSIAN}]\s*["\']|["\']\s*[{PERSIAN}]', line):
            ctx.add("LL-004", "warning", loc, "use «» around Persian words")
        if re.search(r"،\s*و\s", line):
            ctx.add("LL-005", "error", loc, "no comma before «و»")
        for w in FORMAL:
            if w in line:
                ctx.add("LL-007", "warning", loc, f"«{w.strip()}» is written style; use the spoken form (می‌شه، می‌تونی…)")
        for w in CLICHES:
            if w in line:
                ctx.add("LL-008", "warning", loc, f"cliché «{w}»")
        if re.search(rf"[{PERSIAN}][^0-9\n]{{0,3}}(?<![A-Za-z0-9_])[0-9]+(?![A-Za-z0-9_])|(?<![A-Za-z0-9_])[0-9]+(?![A-Za-z0-9_])[^0-9\n]{{0,3}}[{PERSIAN}]", line):
            ctx.add("LL-010", "warning", loc, "use Persian digits (۰-۹) in prose; Latin only in code")
        if URL_RE.search(raw) and not MD_LINK_RE.search(raw):
            ctx.add("LL-011", "warning", loc, "wrap URLs as [text](url)")
        emojis = EMOJI_RE.findall(raw)
        if assessment and emojis:
            ctx.add("LL-006", "error", loc, "no emoji in assessment text")
        # paragraph bookkeeping
        if line.strip() and not line.lstrip().startswith(("#", "-", "*", "|", ">", "%", "<")):
            para.append((no, line, len(emojis)))
        elif para:
            paragraphs.append(para)
            para = []
    if para:
        paragraphs.append(para)
    for p in paragraphs:
        start = p[0][0]
        text_ = " ".join(x[1] for x in p)
        if not assessment and sum(x[2] for x in p) > 1:
            ctx.add("LL-006", "warning", f"{where}:{start}", "max 1 emoji per paragraph, at its end")
        words = len(text_.split())
        if words > 80:
            ctx.add("LL-009", "warning", f"{where}:{start}", f"paragraph of {words} words (max 80)")
        for sentence in re.split(r"[.!؟?]\s", text_):
            if len(sentence.split()) > 30:
                ctx.add("LL-009", "warning", f"{where}:{start}", f"sentence of {len(sentence.split())} words (max 30)")
                break


# ---------------------------------------------------------------------------
def check_step(ctx: _Ctx, lesson: Lesson, sid: str, planned: dict | None, first_in_lesson: bool) -> None:
    sf = lesson.steps[sid]
    where = sf.path.as_posix()
    if sf.error:
        ctx.add("LS-002", "error", where, sf.error)
        return
    if sf.meta.get("id") != sid or not sf.meta.get("title"):
        ctx.add("LS-002", "error", where, "front matter needs id (= file name) and title")
    lines = sf.body.splitlines()
    tokens = []
    for no, raw, in_fence in body_lines_outside_code(sf.body):
        if in_fence:
            if raw.strip().startswith("```") and raw.strip() != "```":
                lang = raw.strip()[3:].strip()
                if lang not in KNOWN_FENCES:
                    ctx.add("LS-011", "warning", f"{where}:{no}", f"unknown code fence language {lang!r}")
            elif raw.strip() == "```" and not _closing_fence(lines, no):
                ctx.add("LS-011", "warning", f"{where}:{no}", "code fence without a language")
            continue
        stripped = raw.strip()
        tm = TOKEN_LINE_RE.match(stripped)
        if tm:
            tokens.append((no, tm.group(1)))
            before = lines[no - 2].strip() if no >= 2 else ""
            after = lines[no].strip() if no < len(lines) else ""
            if before or after:
                ctx.add("LS-003", "error", f"{where}:{no}", "embed token needs a blank line before and after")
        elif TOKEN_ANY_RE.search(_strip_inline_code(raw)):
            ctx.add("LS-003", "error", f"{where}:{no}", "embed token must be alone on its line")
        elif "%" in _mask(raw):
            ctx.add("LS-009", "warning", f"{where}:{no}", "stray % (use ٪ for percent in Persian text)")
        if stripped.startswith("# ") and not first_in_lesson:
            ctx.add("LS-007", "error", f"{where}:{no}", "`#` only in the lesson's first step; use `##`")
        if "TODO" in raw or "IMAGE_PLACEHOLDER" in raw:
            ctx.add("LS-010", "warning", f"{where}:{no}", "placeholder left; publish is blocked until it is filled")
    if first_in_lesson and not any(l.startswith("# ") for l in lines):
        ctx.add("LS-007", "error", where, "the lesson's first step starts with a `# ` title")
    if sf.body.count("<details") != sf.body.count("</details>"):
        ctx.add("LS-008", "error", where, "<details> and </details> do not match")

    # tokens vs components
    question_tokens = []
    for no, tok in tokens:
        parts = split_token(tok)
        if parts is None:
            if not re.match(r"^(ai_for_oceans_|video\.)", tok):
                ctx.add("LS-005", "error", f"{where}:{no}", f"unknown embed %{tok}%")
            continue
        ctype, slug = parts
        comp = lesson.components.get(slug)
        if comp is None:
            ctx.add("LS-005", "error", f"{where}:{no}", f"no components/{slug}.yaml for %{tok}%")
        elif comp.get("type") != ctype:
            ctx.add("LS-005", "error", f"{where}:{no}", f"%{tok}% is a {ctype} token but the file says {comp.get('type')}")
        if ctype in QUESTION_TYPES:
            question_tokens.append(no)
    if len(question_tokens) > 1:
        ctx.add("LS-004", "error", where, "one question per step")
    if question_tokens:
        last_content = max((i for i, l in enumerate(lines, 1) if l.strip()), default=0)
        if question_tokens[-1] != last_content:
            ctx.add("LS-004", "error", where, "the question token must be the last element of the step")
    if planned and planned.get("type") in ("multi_choice", "code_completion", "completion", "interactive",
                                            "chatbot", "web_preview", "dataset", "blockpy", "form"):
        want = token_for(planned["type"], planned["slug"]).strip("%")
        if want not in [t for _, t in tokens]:
            ctx.add("LS-006", "error", where, f"blueprint plans %{want}% here")
    check_language(ctx, where, sf.body)


def _closing_fence(lines, no) -> bool:
    opens = sum(1 for l in lines[: no - 1] if l.strip().startswith("```"))
    return opens % 2 == 1


def _strip_inline_code(line: str) -> str:
    return INLINE_CODE_RE.sub("", line)


# ---------------------------------------------------------------------------
def check_component(ctx: _Ctx, ws: Path, slug: str, c: dict) -> None:
    where = Path(c["_path"]).as_posix()
    if c.get("_error"):
        ctx.add("LC-001", "error", where, c["_error"])
        return
    ctype = c.get("type")
    if c.get("slug") != slug:
        ctx.add("LC-001", "error", where, "slug must equal the file name")
    for k, v in c.items():
        if isinstance(v, str) and "TODO" in v or (isinstance(v, list) and any(isinstance(x, str) and "TODO" in x for x in v)):
            ctx.add("LS-010", "warning", f"{where}:{k}", "placeholder left")
    if ctype in QUESTION_TYPES:
        for k, text in _texts_of_component(c):
            check_language(ctx, f"{where}:{k}", text, assessment=True)
    if ctype == "multi_choice":
        _mcq(ctx, where, c)
    elif ctype == "code_completion":
        _cc(ctx, where, c)
    elif ctype == "completion":
        _completion(ctx, where, c)
    elif ctype == "interactive":
        ch, co = c.get("choices") or [], c.get("contents") or []
        if not 2 <= len(ch) <= 4 or len(ch) != len(co):
            ctx.add("LC-007", "error", where, f"{len(ch)} choices / {len(co)} contents; need 2-4 and one content per choice")
    elif ctype == "chatbot":
        if "initial_message" in c:
            ctx.add("LC-006", "error", where, "initial_message breaks the server (mcp-gaps); greet in instructions")
        ins = c.get("instructions") or ""
        if "ایمنی" not in ins and "safety" not in ins.lower():
            ctx.add("LC-006", "error", where, "instructions need the fixed safety block (skill comp-chatbot)")
        if not isinstance(c.get("messages_count_limit"), int) or not 1 <= c["messages_count_limit"] <= 50:
            ctx.add("LC-006", "error", where, "messages_count_limit 1-50")
        if not c.get("model"):
            ctx.add("LC-001", "error", where, "chatbot needs model")
    elif ctype == "web_preview":
        p = ws / str(c.get("path") or f"web-previews/{slug}/index.html")
        if not p.is_file():
            ctx.add("LC-008", "error", where, f"{p.relative_to(ws).as_posix()} does not exist")


def _mcq(ctx, where, c):
    for k in ("title", "choices", "correct"):
        if not c.get(k):
            ctx.add("LC-001", "error", where, f"multi_choice needs {k}")
            return
    choices, correct = c["choices"], c["correct"]
    if not 2 <= len(choices) <= 4:
        ctx.add("LC-002", "error", where, f"{len(choices)} choices; use 2-4")
    if not isinstance(correct, list) or not all(isinstance(i, int) for i in correct):
        ctx.add("LC-002", "error", where, "correct must be a list of 0-based indices, e.g. [1]")
        return
    if any(not 0 <= i < len(choices) for i in correct):
        ctx.add("LC-002", "error", where, f"correct {correct} out of range for {len(choices)} choices")
    if not c.get("is_multi") and len(correct) != 1:
        ctx.add("LC-002", "error", where, "single-answer question needs exactly one correct index")
    if len(set(map(str, choices))) != len(choices):
        ctx.add("LC-002", "error", where, "two choices are identical")
    for ch in choices:
        if any(b in str(ch) for b in BANNED_CHOICES):
            ctx.add("LC-002", "error", where, f"choice «{ch}» (no «همه‌ی موارد/هیچ‌کدام», R20)")
    if re.search(r"(نیست|نادرست|غلطه|اشتباهه)\s*[؟?]", str(c.get("title"))):
        ctx.add("LC-002", "warning", where, "negative stem; ask for the correct one (R10)")
    if all(CODEY_RE.search(str(x)) for x in choices) and not c.get("force_ltr_choices"):
        ctx.add("LC-002", "warning", where, "choices look like code: set force_ltr_choices: true")
    if not c.get("wrong_answer_text"):
        ctx.add("LC-001", "error", where, "wrong_answer_text must point to the fix (R7)")
    lens = [len(str(x)) for x in choices]
    if len(choices) >= 3 and isinstance(correct, list) and len(correct) == 1 and 0 <= correct[0] < len(lens):
        if lens[correct[0]] == max(lens) and sorted(lens)[-1] > 1.5 * sorted(lens)[-2]:
            ctx.add("LC-002", "warning", where, "the correct choice is clearly the longest (giveaway)")


def _cc(ctx, where, c):
    codes = c.get("codes")
    if not isinstance(codes, dict) or not codes:
        ctx.add("LC-001", "error", where, "codes must map file names to code, e.g. {main.py: '...'}")
        return
    blanks = [b for code in codes.values() for b in BLANK_RE.findall(str(code))]
    if not blanks:
        ctx.add("LC-004", "error", where, "no [[blank]] in codes")
        return
    traps = c.get("extra_buttons") or []
    if not isinstance(traps, list):
        ctx.add("LC-004", "error", where, "extra_buttons must be a list")
        return
    want = 0 if len(blanks) >= 3 else 1
    if c.get("trap_override") is None and len(traps) != want:
        ctx.add("LC-004", "error", where, f"{len(blanks)} blank(s) → {want} trap button(s), found {len(traps)} "
                "(rule: 3+ blanks no trap; 1-2 blanks exactly one)")
    if set(map(str, traps)) & set(blanks):
        ctx.add("LC-004", "error", where, "a trap duplicates a correct button")
    if c.get("cc_type") not in ("python", "web"):
        ctx.add("LC-001", "error", where, "cc_type: python | web")
    if not c.get("wrong_answer_text"):
        ctx.add("LC-001", "error", where, "wrong_answer_text must explain the trap / common mistake (R7)")
    if c.get("cc_type") == "python" and not c.get("show_preview"):
        ctx.add("LC-004", "warning", where, "show_preview: true so the learner sees the result")


def _completion(ctx, where, c):
    answers = c.get("answers")
    if not isinstance(answers, list) or not 1 <= len(answers) <= 2:
        ctx.add("LC-005", "error", where, "1-2 answers (the site has first/second_answer_regex only)")
        return
    for i, a in enumerate(answers):
        rx = (a or {}).get("regex", "")
        try:
            re.compile(rx)
        except re.error as e:
            ctx.add("LC-005", "error", f"{where}:answers[{i}]", f"regex does not compile: {e}")
            continue
        pos, neg = a.get("positive") or [], a.get("negative") or []
        if len(pos) < 10 or len(neg) < 3:
            ctx.add("LC-005", "error", f"{where}:answers[{i}]",
                    f"{len(pos)} positive / {len(neg)} negative samples; need ≥ 10 / ≥ 3 (R9)")
        for s in pos:
            if not re.search(rx, str(s)):
                ctx.add("LC-005", "error", f"{where}:answers[{i}]", f"regex rejects a correct answer: {s!r}")
        for s in neg:
            if re.search(rx, str(s)):
                ctx.add("LC-005", "error", f"{where}:answers[{i}]", f"regex accepts a wrong answer: {s!r}")


# ---------------------------------------------------------------------------
def lint_workspace(ws: Path, only: str | None = None, ignore: set[str] | None = None) -> list[Finding]:
    ctx = _Ctx(ignore or set())
    bp_path = ws / "blueprint.yaml"
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    planned_by_lesson: dict[str, dict[str, dict | None]] = {}
    for s in bpmod.walk(bp or {}):
        planned_by_lesson.setdefault(f"{s.chapter}/{s.lesson}", {})[s.data.get("id")] = s.component
    lessons = load_lessons(ws, only)
    if only and not lessons:
        ctx.add("LS-001", "error", only, "lesson folder not found; run `scaffold` first")
    slugs: dict[str, str] = {}
    positions: Counter = Counter()
    for lesson in lessons:
        plan = planned_by_lesson.get(lesson.key, {})
        planned_ids = list(plan)
        for sid in planned_ids:
            if sid not in lesson.steps:
                ctx.add("LS-001", "error", f"{lesson.key}/{sid}.md", "planned in the blueprint but missing")
        for sid in lesson.steps:
            if plan and sid not in plan:
                ctx.add("LS-001", "error", f"{lesson.key}/{sid}.md", "not in the blueprint")
        order = planned_ids or sorted(lesson.steps)
        for i, sid in enumerate(x for x in order if x in lesson.steps):
            check_step(ctx, lesson, sid, plan.get(sid), first_in_lesson=(i == 0))
        for slug, comp in lesson.components.items():
            if slug in slugs:
                ctx.add("LS-012", "error", Path(comp["_path"]).as_posix(), f"slug also used in {slugs[slug]}")
            slugs[slug] = lesson.key
            check_component(ctx, ws, slug, comp)
            if comp.get("type") == "multi_choice" and isinstance(comp.get("correct"), list) \
                    and len(comp["correct"]) == 1 and isinstance(comp["correct"][0], int):
                positions[comp["correct"][0]] += 1
    total = sum(positions.values())
    if total >= 4:
        n_pos = max(positions) + 1
        mean = total / n_pos
        skewed = {k: v for k, v in sorted(positions.items()) if abs(v - mean) > max(1.0, 0.35 * mean)}
        if skewed or len(positions) < min(n_pos, 3):
            ctx.add("LC-003", "warning", "components", f"correct positions {dict(sorted(positions.items()))} "
                    f"over {total} MCQs; spread them evenly (R20)")
    if only is None:
        course_checks(ctx, ws, bp or {}, lessons)
    return ctx.findings


def course_checks(ctx: _Ctx, ws: Path, bp: dict, lessons: list[Lesson]) -> None:
    """Checks that need the whole course (run by `lint` without --lesson)."""
    have = {le.key for le in lessons}
    for ch in bp.get("chapters") or []:
        for le in (ch or {}).get("lessons") or []:
            key = f"{ch.get('id')}/{le.get('id')}"
            if key not in have:
                ctx.add("LX-001", "error", key, "in the blueprint but not written yet (scaffold + write it)")
    per_chapter: dict[str, Counter] = {}
    totals: Counter = Counter()
    for le in lessons:
        for comp in le.components.values():
            t = comp.get("type")
            totals[t] += 1
            per_chapter.setdefault(le.chapter, Counter())[t] += 1
    for chapter, counts in sorted(per_chapter.items()):
        for t in ("chatbot", "interactive"):
            if counts[t] > 1:
                ctx.add("LX-002", "warning", chapter, f"{counts[t]} {t} components in one chapter (max 1)")
    spec_path = ws / "spec.yaml"
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path.exists() else {}
    caps = ((spec or {}).get("components") or {}).get("max") or {}
    for t, n in sorted(totals.items()):
        if isinstance(caps.get(t), int) and n > caps[t]:
            ctx.add("LX-003", "error", "components", f"{n} {t} written; spec cap is {caps[t]}")
