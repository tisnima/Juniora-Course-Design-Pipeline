"""`jcs blueprint lint|render`: structure checks for blueprint.yaml (gate 1).

A blueprint lists every chapter → lesson → section → step (= subsection) with
the concepts each step teaches and the one component (if any) that ends it.
That is enough to check the retention playbook and the traceability matrix
before a single lesson is written.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .spec_lint import Finding

RULES = {
    "BP-001": "required field missing or wrong type",
    "BP-002": "duplicate or malformed id/slug",
    "BP-003": "section length (R2)",
    "BP-004": "step budget vs spec targets (R17)",
    "BP-005": "lesson length outside session target (R15)",
    "BP-006": "spec outcome not assessed / unknown outcome (R22)",
    "BP-007": "question assesses a concept not taught yet (R19, R22)",
    "BP-008": "component count above spec cap",
    "BP-009": "risky step in the first 10% (R4)",
    "BP-010": "video placement/length (R5)",
    "BP-011": "missing hook or dry opener (R1, R15)",
    "BP-012": "too many new concepts in a lesson",
    "BP-013": "course/chapter opens with admin text (R6)",
    "BP-014": "judged exercise or problem in a starter (R18)",
    "BP-015": "more than one chatbot/interactive in a chapter",
    "BP-016": "final project not split into checkable steps (R13)",
    "BP-017": "concept taught but never assessed",
    "BP-018": "missing nudges (R16) or leads_to is not a known course",
    "BP-019": "unknown concept id",
    "BP-020": "structure differs from spec",
    "BP-021": "embedded input file not placed in any step",
    "BP-022": "media.source is not an embeddable spec input",
    "BP-023": "audio inside a lesson: embed form not confirmed",
    "BP-024": "pilot list names an unknown lesson or is too long",
    "BP-025": "goal says the learner builds, but the lesson has no hands-on component",
}
PILOT_MAX = 3

COMPONENT_TYPES = {"multi_choice", "code_completion", "completion", "interactive", "chatbot",
                   "web_preview", "dataset", "blockpy", "problem", "form"}
QUESTION_TYPES = {"multi_choice", "code_completion", "completion", "problem", "blockpy"}
MEDIA_TYPES = {"svg", "diagram", "illustration", "image", "gif", "video", "audio", "external_game"}
OPENERS = {"action", "image", "question", "story", "text"}
KINDS = {"lesson", "exercise", "project"}
ADMIN_WORDS = ["سرفصل", "هدف کلی", "اهداف دوره", "اهداف فصل", "معرفی دوره", "مقدمه", "syllabus"]
ID_RE = {"chapter": re.compile(r"^c\d{2}$"), "lesson": re.compile(r"^l\d{2}$"),
         "section": re.compile(r"^s\d+$"), "step": re.compile(r"^s\d+-\d{2}$")}
SLUG_RE = re.compile(r"^[a-z0-9]+([_-][a-z0-9]+)*$")


@dataclass
class Step:
    path: str           # c01/l01/s1/s1-01
    chapter: str
    lesson: str
    section: str
    index_in_section: int
    data: dict
    component: dict | None = field(default=None)


def _list(v) -> list:
    return v if isinstance(v, list) else []


def walk(bp: dict) -> list[Step]:
    steps: list[Step] = []
    for ch in _list(bp.get("chapters")):
        for le in _list(ch.get("lessons")) if isinstance(ch, dict) else []:
            for se in _list(le.get("sections")) if isinstance(le, dict) else []:
                for i, st in enumerate(_list(se.get("steps")) if isinstance(se, dict) else []):
                    if not isinstance(st, dict):
                        continue
                    comp = st.get("component") if isinstance(st.get("component"), dict) else None
                    steps.append(Step(f"{ch.get('id')}/{le.get('id')}/{se.get('id')}/{st.get('id')}",
                                      ch.get("id"), le.get("id"), se.get("id"), i, st, comp))
    return steps


class _Ctx:
    def __init__(self, bp, spec):
        self.bp, self.spec = bp, spec or {}
        self.findings: list[Finding] = []
        self.ignored = set(bp.get("lint_ignore") or []) if isinstance(bp, dict) else set()

    def add(self, rule, severity, path, msg):
        if rule not in self.ignored:
            self.findings.append(Finding(rule, severity, path, msg))

    def spec_get(self, *keys, default=None):
        node = self.spec
        for k in keys:
            if not isinstance(node, dict) or k not in node:
                return default
            node = node[k]
        return node


def _strings(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _strings(v, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, node


def _pair(v, default):
    return v if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) else default


def _need(ctx, obj, key, path, typ=str):
    v = obj.get(key) if isinstance(obj, dict) else None
    if v is None or (isinstance(v, str) and not v.strip()) or not isinstance(v, typ):
        ctx.add("BP-001", "error", f"{path}.{key}", f"required ({getattr(typ, '__name__', typ)})")
        return None
    return v


def check(bp: dict, spec: dict | None = None) -> list[Finding]:
    if not isinstance(bp, dict):
        return [Finding("BP-001", "error", "", "blueprint must be a YAML mapping")]
    ctx = _Ctx(bp, spec)
    for path, value in _strings(bp):
        if "TODO" in value:
            ctx.add("BP-001", "error", path, f"placeholder left: {value!r}")
    is_starter = ctx.spec_get("meta", "role") == "starter" or ctx.spec_get("meta", "level") == 0

    # ---- course / fit / narrative
    course = bp.get("course") or {}
    for k in ("slug", "title", "track_slug"):
        _need(ctx, course, k, "course")
    fit = bp.get("fit") or {}
    _need(ctx, fit, "position", "fit")
    leads_to = fit.get("leads_to")              # optional (house rule 2026-11-30)
    if leads_to and not _known_course(leads_to):
        ctx.add("BP-018", "error", "fit.leads_to", f"{leads_to!r} is not a course in the catalog snapshot")
    if not _list(fit.get("nudges")):
        ctx.add("BP-018", "warning", "fit.nudges", "propose nudge copy for days 1-3 (R16)")
    for k in ("arc", "learner_role", "final_project"):
        _need(ctx, bp.get("narrative") or {}, k, "narrative")

    # ---- concepts glossary
    concepts = {}
    for i, c in enumerate(_list(bp.get("concepts"))):
        if not isinstance(c, dict) or not c.get("id"):
            ctx.add("BP-001", "error", f"concepts[{i}]", "each concept needs id and fa")
            continue
        if c["id"] in concepts:
            ctx.add("BP-002", "error", f"concepts[{i}]", f"duplicate concept id {c['id']!r}")
        concepts[c["id"]] = c
    if not concepts:
        ctx.add("BP-001", "error", "concepts", "list the concepts taught, in teaching order")

    # ---- structure + ids
    chapters = _list(bp.get("chapters"))
    if not chapters:
        ctx.add("BP-001", "error", "chapters", "at least one chapter")
    seen_ids: set[str] = set()
    for ci, ch in enumerate(chapters):
        cp = f"chapters[{ci}]"
        if not isinstance(ch, dict):
            ctx.add("BP-001", "error", cp, "chapter must be a mapping")
            continue
        cid = _need(ctx, ch, "id", cp)
        if cid and not ID_RE["chapter"].match(cid):
            ctx.add("BP-002", "error", f"{cp}.id", f"{cid!r}: use c01, c02, …")
        if cid in seen_ids:
            ctx.add("BP-002", "error", f"{cp}.id", f"duplicate {cid!r}")
        seen_ids.add(cid)
        _need(ctx, ch, "title", cp)
        lesson_ids = set()
        for li, le in enumerate(_list(ch.get("lessons"))):
            lp = f"{cid}/lessons[{li}]"
            if not isinstance(le, dict):
                ctx.add("BP-001", "error", lp, "lesson must be a mapping")
                continue
            lid = _need(ctx, le, "id", lp)
            if lid and not ID_RE["lesson"].match(lid):
                ctx.add("BP-002", "error", f"{lp}.id", f"{lid!r}: use l01, l02, …")
            if lid in lesson_ids:
                ctx.add("BP-002", "error", f"{lp}.id", f"duplicate {lid!r} in {cid}")
            lesson_ids.add(lid)
            for k in ("title", "goal"):
                _need(ctx, le, k, lp)
            if le.get("kind") not in KINDS:
                ctx.add("BP-001", "error", f"{lp}.kind", f"one of {sorted(KINDS)}")
            if _need(ctx, le, "minutes", lp, int) is not None:
                lo, hi = _pair(ctx.spec_get("targets", "minutes_per_session"), [10, 15])
                if not lo <= le["minutes"] <= hi:
                    ctx.add("BP-005", "warning", f"{lp}.minutes",
                            f"{le['minutes']} min; session target is {lo}-{hi} (R15)")
            sections = _list(le.get("sections"))
            if not sections:
                ctx.add("BP-001", "error", f"{lp}.sections", "at least one section")
            section_ids = set()
            for si, se in enumerate(sections):
                sp = f"{cid}/{lid}/sections[{si}]"
                if not isinstance(se, dict):
                    ctx.add("BP-001", "error", sp, "section must be a mapping")
                    continue
                sid = _need(ctx, se, "id", sp)
                if sid and not ID_RE["section"].match(sid):
                    ctx.add("BP-002", "error", f"{sp}.id", f"{sid!r}: use s1, s2, …")
                if sid in section_ids:
                    ctx.add("BP-002", "error", f"{sp}.id", f"duplicate {sid!r}")
                section_ids.add(sid)
                _need(ctx, se, "title", sp)
                if se.get("opener") not in OPENERS:
                    ctx.add("BP-001", "error", f"{sp}.opener", f"one of {sorted(OPENERS)}")
                elif se["opener"] == "text":
                    ctx.add("BP-011", "warning", f"{sp}.opener", "start with action, image or a question (R1)")
                last_section = si == len(sections) - 1
                if not last_section and not se.get("closer_hook"):
                    ctx.add("BP-011", "warning", f"{sp}.closer_hook", "end the section with a hook to the next (R1)")
                steps = _list(se.get("steps"))
                n = len(steps)
                cap = ctx.spec_get("structure", "max_subsections_per_section", default=8)
                lo, hi = _pair(ctx.spec_get("targets", "subsections_per_section"), [4, 8])
                if n > cap:
                    ctx.add("BP-003", "error", sp, f"{n} steps > cap {cap}")
                elif n < lo:
                    ctx.add("BP-003", "warning", sp, f"{n} steps; short sections lose more learners at their start (R2: {lo}-{hi})")
                step_ids = set()
                for ti, st in enumerate(steps):
                    tp = f"{sp}/steps[{ti}]"
                    if not isinstance(st, dict):
                        ctx.add("BP-001", "error", tp, "step must be a mapping")
                        continue
                    tid = _need(ctx, st, "id", tp)
                    if tid and not ID_RE["step"].match(tid):
                        ctx.add("BP-002", "error", f"{tp}.id", f"{tid!r}: use {sid}-01, {sid}-02, …")
                    if tid in step_ids:
                        ctx.add("BP-002", "error", f"{tp}.id", f"duplicate {tid!r}")
                    step_ids.add(tid)
                    _need(ctx, st, "title", tp)
                    media = st.get("media")
                    if media is not None and (not isinstance(media, dict) or media.get("type") not in MEDIA_TYPES):
                        ctx.add("BP-001", "error", f"{tp}.media", f"media.type one of {sorted(MEDIA_TYPES)}")
        # one-per-chapter caps
        for ctype in ("chatbot", "interactive"):
            count = sum(1 for s in walk({"chapters": [ch]}) if s.component and s.component.get("type") == ctype)
            if count > 1:
                ctx.add("BP-015", "warning", cid or cp, f"{count} {ctype} components in one chapter (max 1)")

    # last lesson needs no next-lesson hook; every other lesson does. Courses are self-paced:
    # the learner may go on right away, so the hook teases the next lesson, never «فردا».
    all_lessons = [(ch.get("id"), le) for ch in chapters if isinstance(ch, dict)
                   for le in _list(ch.get("lessons")) if isinstance(le, dict)]
    for i, (cid, le) in enumerate(all_lessons):
        hook = next_hook(le)
        if i < len(all_lessons) - 1 and not hook:
            ctx.add("BP-011", "warning", f"{cid}/{le.get('id')}.next_hook",
                    "end the session with a next-lesson hook (R15)")
        elif isinstance(hook, str) and "فردا" in hook:
            ctx.add("BP-011", "warning", f"{cid}/{le.get('id')}.next_hook",
                    "the course is self-paced: tease the next lesson, do not say «فردا»")

    steps = walk(bp)
    total = len(steps)

    # ---- step budget
    target = ctx.spec_get("targets", "steps_total")
    tol = ctx.spec_get("targets", "tolerance", default=0.25)
    if is_starter and total > 40:
        ctx.add("BP-004", "error", "chapters", f"{total} steps; starters must be <= 40 (R17)")
    elif isinstance(target, int) and target and abs(total - target) > tol * target:
        ctx.add("BP-004", "warning", "chapters", f"{total} steps vs target {target} ±{int(tol * 100)}%")

    # ---- spec structure
    if ctx.spec:
        want = ctx.spec_get("structure", "lessons_per_chapter")
        have = [len(_list(ch.get("lessons"))) for ch in chapters if isinstance(ch, dict)]
        if isinstance(want, list) and want != have:
            ctx.add("BP-020", "warning", "chapters", f"lessons per chapter {have} differ from spec {want}")

    # ---- components, slugs, caps, safe zone, video
    slugs: dict[str, str] = {}
    counts: dict[str, int] = {}
    embeddable = {e.get("file") for e in (ctx.spec_get("inputs", default=[]) or [])
                  if isinstance(e, dict) and e.get("use") == "embed"}
    placed: set[str] = set()
    safe_n = max(1, math.ceil(total * 0.10))
    for idx, s in enumerate(steps):
        c = s.component
        media = s.data.get("media") if isinstance(s.data.get("media"), dict) else None
        in_safe_zone = idx < safe_n
        if c is not None:
            ctype = c.get("type")
            if ctype not in COMPONENT_TYPES:
                ctx.add("BP-001", "error", f"{s.path}.component.type", f"one of {sorted(COMPONENT_TYPES)}")
                continue
            counts[ctype] = counts.get(ctype, 0) + 1
            slug = c.get("slug")
            if not isinstance(slug, str) or not SLUG_RE.match(slug):
                ctx.add("BP-002", "error", f"{s.path}.component.slug", f"{slug!r}: lowercase a-z0-9 with - or _")
            elif slug in slugs:
                ctx.add("BP-002", "error", f"{s.path}.component.slug", f"{slug!r} already used at {slugs[slug]}")
            else:
                slugs[slug] = s.path
            if in_safe_zone and ctype in ("problem",):
                ctx.add("BP-009", "error", s.path, "no problem in the first 10% of the course (R4)")
            if is_starter and ctype == "problem":
                ctx.add("BP-014", "error", s.path, "no judged problem in a starter (R18)")
        if media:
            if media.get("type") == "video":
                dur = media.get("duration_sec")
                if not isinstance(dur, int):
                    ctx.add("BP-001", "error", f"{s.path}.media.duration_sec", "video needs duration_sec")
                else:
                    limit = 90 if in_safe_zone else 180
                    if dur > limit:
                        ctx.add("BP-010", "error", s.path, f"video {dur}s > {limit}s here (R5)")
                if s.index_in_section == 0:
                    ctx.add("BP-010", "error", s.path, "video must not open a section (R5)")
            if media.get("type") == "external_game" and in_safe_zone:
                ctx.add("BP-009", "error", s.path, "no external game in the first 10% (R4)")
            if media.get("type") == "audio":
                ctx.add("BP-023", "warning", s.path, "no documented audio embed in lessons (mcp-gaps "
                        "x-audio-embed); prefer narration inside a web preview")
            src = media.get("source")
            if src is not None:
                if src not in embeddable:
                    ctx.add("BP-022", "error", f"{s.path}.media.source",
                            f"{src!r} is not an inputs entry with use: embed in the spec")
                placed.add(src)
    for le_cid, le in all_lessons:
        if is_starter and le.get("kind") == "exercise":
            ctx.add("BP-014", "error", f"{le_cid}/{le.get('id')}", "no judged exercise lessons in a starter (R18)")
    keys = [f"{cid}/{le.get('id')}" for cid, le in all_lessons]
    pilot = bp.get("pilot")
    if pilot is not None:
        if not isinstance(pilot, list) or not pilot:
            ctx.add("BP-024", "error", "pilot", "a non-empty list of lesson keys (c01/l01), or leave it out")
        else:
            for k in pilot:
                if k not in keys:
                    ctx.add("BP-024", "error", "pilot", f"{k!r} is not a lesson ({', '.join(keys[:6])}…)")
            if len(pilot) > PILOT_MAX:
                ctx.add("BP-024", "warning", "pilot", f"{len(pilot)} pilot lessons; gate 2 is easier with "
                        f"≤ {PILOT_MAX}")
    for f in sorted(embeddable - placed - {None}):
        ctx.add("BP-021", "warning", "media", f"{f} is marked embed in the spec but no step uses it "
                "(media.source); place it or change its use")
    caps = ctx.spec_get("components", "max", default={}) or {}
    for ctype, n in counts.items():
        if ctype in caps and isinstance(caps[ctype], int) and n > caps[ctype]:
            ctx.add("BP-008", "error", "components", f"{n} {ctype} > spec cap {caps[ctype]}")

    # ---- admin opener (R6): first section of the course and of every chapter
    for ch in chapters:
        if not isinstance(ch, dict):
            continue
        les = _list(ch.get("lessons"))
        if not les or not isinstance(les[0], dict):
            continue
        secs = _list(les[0].get("sections"))
        if not secs or not isinstance(secs[0], dict):
            continue
        first_texts = [secs[0].get("title", "")] + [st.get("title", "") for st in _list(secs[0].get("steps"))[:1]
                                                    if isinstance(st, dict)]
        if any(w in (t or "") for t in first_texts for w in ADMIN_WORDS):
            ctx.add("BP-013", "error", f"{ch.get('id')}/{les[0].get('id')}/{secs[0].get('id')}",
                    "do not open with a syllabus/goals/intro text (R6)")

    # ---- concepts: taught before assessed, per-lesson load, never assessed
    taught: set[str] = set()
    assessed: set[str] = set()
    new_per_lesson: dict[str, set] = {}
    for s in steps:
        teaches = _list(s.data.get("teaches"))
        for cid_ in teaches:
            if concepts and cid_ not in concepts:
                ctx.add("BP-019", "error", f"{s.path}.teaches", f"unknown concept {cid_!r}")
            if cid_ not in taught:
                new_per_lesson.setdefault(f"{s.chapter}/{s.lesson}", set()).add(cid_)
        taught.update(teaches)  # a step may teach and then ask about the same thing
        if s.component and s.component.get("type") in QUESTION_TYPES | {"interactive"}:
            for a in _list(s.component.get("assesses")):
                if concepts and a not in concepts:
                    ctx.add("BP-019", "error", f"{s.path}.component.assesses", f"unknown concept {a!r}")
                elif a not in taught:
                    ctx.add("BP-007", "error", s.path, f"assesses {a!r} before it is taught (R19/R22)")
                assessed.add(a)
            if s.component.get("type") in QUESTION_TYPES and not _list(s.component.get("assesses")):
                ctx.add("BP-001", "error", f"{s.path}.component.assesses", "list the concepts this question checks")
    max_new = ctx.spec_get("targets", "new_concepts_per_lesson_max")
    if isinstance(max_new, int):
        for lesson, new in new_per_lesson.items():
            if len(new) > max_new:
                ctx.add("BP-012", "warning", lesson, f"{len(new)} new concepts > {max_new}: {sorted(new)}")
    for c in concepts:
        if c in taught and c not in assessed:
            ctx.add("BP-017", "warning", f"concepts.{c}", "taught but never assessed")

    # ---- outcomes traceability (R22)
    spec_outcomes = {o.get("id") for o in _list(ctx.spec_get("outcomes", "abilities")) if isinstance(o, dict)}
    used = {}
    for s in steps:
        if s.component and s.component.get("outcome"):
            o = s.component["outcome"]
            used.setdefault(o, []).append(s.path)
            if spec_outcomes and o not in spec_outcomes:
                ctx.add("BP-006", "error", f"{s.path}.component.outcome", f"{o!r} is not a spec outcome")
    for o in sorted(x for x in spec_outcomes if x):
        if o not in used:
            ctx.add("BP-006", "error", "outcomes", f"spec outcome {o} is never assessed")

    # ---- final project (R13)
    for cid, le in all_lessons:
        if le.get("kind") == "project":
            checkable = sum(1 for se in _list(le.get("sections")) if isinstance(se, dict)
                            for st in _list(se.get("steps"))
                            if isinstance(st, dict) and isinstance(st.get("component"), dict))
            if checkable < 3:
                ctx.add("BP-016", "warning", f"{cid}/{le.get('id')}",
                        f"project has {checkable} checkable steps; split into 3-5 (R13)")

    # ---- a goal that promises building needs a step where the learner builds (trial 2026-12-10)
    for cid, le in all_lessons:
        if "می‌سازی" not in str(le.get("goal") or ""):
            continue
        types = {st["component"].get("type") for se in _list(le.get("sections")) if isinstance(se, dict)
                 for st in _list(se.get("steps"))
                 if isinstance(st, dict) and isinstance(st.get("component"), dict)}
        if not types & HANDS_ON:
            ctx.add("BP-025", "warning", f"{cid}/{le.get('id')}",
                    "goal says «می‌سازی» but the learner only answers questions here; add a hands-on step "
                    "(web preview, chatbot, code, interactive) or reword the goal («می‌بینی»، «یاد می‌گیری»)")
    return ctx.findings


HANDS_ON = {"web_preview", "chatbot", "code_completion", "interactive", "problem", "py_editor", "block_py_editor",
            "completion"}


# ---------------------------------------------------------------------------
# churn-risk estimate (retention-playbook § churn-risk score)
STEP_BASE = {"problem": 4.8, "video": 3.9, "external_game": 6.4, "default": 1.0}


def churn_risk(bp: dict) -> list[tuple[float, str, str]]:
    steps = walk(bp)
    safe_n = max(1, math.ceil(len(steps) * 0.10))
    section_len: dict[tuple, int] = {}
    for s in steps:
        section_len[(s.chapter, s.lesson, s.section)] = section_len.get((s.chapter, s.lesson, s.section), 0) + 1
    out = []
    for i, s in enumerate(steps):
        media = s.data.get("media") if isinstance(s.data.get("media"), dict) else {}
        kind = (s.component or {}).get("type") if (s.component or {}).get("type") == "problem" else media.get("type")
        score = STEP_BASE.get(kind or "default", STEP_BASE["default"])
        why = [kind] if kind in STEP_BASE else []
        if s.index_in_section == 0:
            score *= 2.2
            why.append("section start")
        if i < safe_n:
            score *= 2
            why.append("first 10%")
        if section_len[(s.chapter, s.lesson, s.section)] < 4:
            score *= 1.5
            why.append("short section")
        out.append((round(score, 2), s.path, ", ".join(why) or "-"))
    return sorted(out, key=lambda x: -x[0])


# ---------------------------------------------------------------------------
def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def lint_file(bp_path: Path, spec_path: Path | None) -> list[Finding]:
    try:
        bp = load(bp_path)
    except FileNotFoundError:
        return [Finding("BP-001", "error", str(bp_path), "blueprint file not found")]
    except yaml.YAMLError as e:
        return [Finding("BP-001", "error", str(bp_path), f"invalid YAML: {e}")]
    spec = None
    if spec_path and spec_path.exists():
        spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    return check(bp, spec)


def _known_course(slug: str) -> bool:
    from .snapshots import load_catalog
    courses = {c.get("slug") for c in load_catalog().get("courses", [])}
    return not courses or slug in courses


def next_hook(lesson: dict):
    """The lesson's closing teaser of the next lesson (`tomorrow_hook` is the old name)."""
    return lesson.get("next_hook") or lesson.get("tomorrow_hook")


def pilot_lessons(bp: dict) -> list[str]:
    """Lessons built first and reviewed at gate 2: blueprint `pilot`, else the first lesson."""
    if isinstance(bp.get("pilot"), list) and bp["pilot"]:
        return [str(k) for k in bp["pilot"]]
    for ch in _list(bp.get("chapters")):
        for le in _list(ch.get("lessons") if isinstance(ch, dict) else None):
            if isinstance(le, dict):
                return [f"{ch.get('id')}/{le.get('id')}"]
    return []


def _course_label(slug) -> str:
    from .snapshots import course_label
    return course_label(slug)


RISK_FA = {"section start": "اول بخش", "first 10%": "اول دوره", "short section": "بخش کوتاه",
           "problem": "تمرین کدی", "video": "ویدیو", "external_game": "بازی بیرونی"}


def _strip(text, prefix: str) -> str:
    text = str(text or "").strip()
    return text[len(prefix):] if text.startswith(prefix) else text


def render_plan(bp: dict, spec: dict | None, findings: list[Finding], ws: Path | None = None) -> str:
    """The plan gate page (blueprint.md): what the human decides, then the course on one screen.
    Plain Persian, no ids or rule codes; the full tables are in reports/plan-details.md."""
    from . import gatepage as gp
    spec = spec or {}
    meta, aud = spec.get("meta") or {}, spec.get("audience") or {}
    outs = spec.get("outcomes") or {}
    course, fit, nar = bp.get("course") or {}, bp.get("fit") or {}, bp.get("narrative") or {}
    steps = walk(bp)
    chapters = [c for c in _list(bp.get("chapters")) if isinstance(c, dict)]
    lessons = [le for c in chapters for le in _list(c.get("lessons")) if isinstance(le, dict)]
    minutes = [le.get("minutes") for le in lessons if isinstance(le.get("minutes"), (int, float))]
    lines = [f"# طرح دوره: {course.get('title') or meta.get('title', '')}", ""]
    lines += gp.questions_block(ws, "plan") if ws else []
    level = meta.get("level")
    where = gp.track_label(course.get("track_slug") or meta.get("track_slug"))
    if level is not None:
        where += f"، سطح {gp.fa(level)}"
    if meta.get("role"):
        where += f"، {gp.ROLE_FA.get(meta['role'], meta['role'])}"
    prior = "، ".join(str(x) for x in _list(aud.get("prior_knowledge"))) or "چیزی لازم نیست"
    lines += ["## دوره در یه نگاه", "",
              f"- **برای کی:** {gp.fa(aud.get('age_min', '?'))} تا {gp.fa(aud.get('age_max', '?'))} ساله؛ "
              f"از قبل: {prior}",
              f"- **کجای سایت:** {where}",
              f"- **اندازه:** {gp.fa(len(chapters))} فصل، {gp.fa(len(lessons))} درس، هر درس حدود "
              f"{gp.fa(round(sum(minutes) / len(minutes))) if minutes else '?'} دقیقه "
              f"(روی هم {gp.fa(len(steps))} زیربخش؛ هر زیربخش یه صفحه‌ست)",
              f"- **چرا یادگیرنده شروعش می‌کنه:** {aud.get('motivation', '-')}",
              f"- **داستان دوره:** {nar.get('arc') or (spec.get('narrative_engagement') or {}).get('theme', '-')}",
              f"- **پروژهٔ آخر:** {nar.get('final_project') or outs.get('final_project', '-')}",
              "- **دورهٔ بعدی:** " + (_course_label(fit.get("leads_to")) if fit.get("leads_to")
                                       else "پیشنهاد نمی‌شه"),
              "", "**بعد از این دوره می‌تونه:**", ""]
    lines += [f"- {_strip(o.get('text'), 'می‌تونه ')}" for o in _list(outs.get("abilities"))
              if isinstance(o, dict)] or ["- -"]
    files = [e for e in _list(spec.get("inputs")) if isinstance(e, dict) and e.get("file")]
    if files:
        use_fa = {"embed": "توی دوره میاد", "reference": "فقط منبع نوشتن", "ignore": "استفاده نمی‌شه"}
        lines += ["", "**فایل‌هایی که دادی:**", ""]
        lines += [f"- {Path(str(e['file'])).name}: {use_fa.get(e.get('use'), e.get('use') or '-')}"
                  + (f" ({e['about']})" if e.get("about") else "") for e in files]
    oos = _list(outs.get("out_of_scope"))
    if oos:
        lines += ["", "**عمداً توی دوره نیست:** " + "، ".join(str(x) for x in oos)]
    pilot = pilot_lessons(bp)
    lines += ["", "## درس‌ها", ""]
    for ci, ch in enumerate(chapters, 1):
        lines += [f"**فصل {gp.fa(ci)}: {ch.get('title', '')}**", ""]
        for li, le in enumerate([x for x in _list(ch.get("lessons")) if isinstance(x, dict)], 1):
            lsteps = [x for x in steps if x.chapter == ch.get("id") and x.lesson == le.get("id")]
            comps = [x.component.get("type") for x in lsteps if x.component]
            mark = " ⭐ درس نمونه" if f"{ch.get('id')}/{le.get('id')}" in pilot else ""
            kind = " (پروژه)" if le.get("kind") == "project" else ""
            lines.append(f"{gp.fa(li)}. **{le.get('title', '')}**{kind}{mark}: {_strip(le.get('goal'), 'تو این درس می‌سازی: ')}  \n"
                         f"   {gp.fa(le.get('minutes', '?'))} دقیقه · {gp.count_types(comps)}")
        lines.append("")
    lines += ["## درس نمونه", "",
              "اول فقط " + "، ".join(gp.lesson_label(bp, k) for k in pilot)
              + " ساخته می‌شه تا شکل و لحن درس‌ها رو ببینی؛ بقیه بعد از تأیید اون ساخته می‌شن. "
              + "اگه می‌خوای درس دیگه‌ای نمونه باشه، بگو کدوم درس.", "",
              "## بقیهٔ چیزها", "",
              f"- {gp.findings_line(findings)}",
              "- جدول کامل (هدف‌ها و سؤال‌هایی که می‌سنجنشون، مفهوم‌ها، صفحه‌های پرریسک، پیام‌های یادآوری) و "
              "همهٔ تصمیم‌های ریز: `reports/plan-details.md`. لازم نیست بخونیش.", ""]
    return "\n".join(lines)


def render_markdown(bp: dict, spec: dict | None, findings: list[Finding]) -> str:
    """Details of the plan (reports/plan-details.md): every table, for whoever wants them."""
    steps = walk(bp)
    course = bp.get("course", {})
    fit = bp.get("fit", {})
    nar = bp.get("narrative", {})
    lines = [f"# جزئیات طرح: {course.get('title', '')}", "",
             f"- مسیر: `{course.get('track_slug', '')}` · slug: `{course.get('slug', '')}`",
             f"- جایگاه: {fit.get('position', '')}",
             "- دورهٔ بعدی: " + (_course_label(fit.get("leads_to")) if fit.get("leads_to")
                                   else "پیشنهاد نمی‌شه (پیش‌فرض)"),
             f"- نقش یادگیرنده: {nar.get('learner_role', '')}",
             f"- قوس روایی: {nar.get('arc', '')}",
             f"- پروژهٔ نهایی: {nar.get('final_project', '')}",
             f"- تعداد زیربخش‌ها: **{len(steps)}**",
             f"- درس‌های نمونه (اول ساخته می‌شن): **{'، '.join(pilot_lessons(bp)) or '-'}**"
             + ("" if bp.get("pilot") else " (پیش‌فرض: درس اول)"), ""]
    errors = [f for f in findings if f.severity == "error"]
    warns = [f for f in findings if f.severity == "warning"]
    lines += [f"## وضعیت lint: {len(errors)} خطا، {len(warns)} هشدار", ""]
    for f in errors + warns:
        lines.append(f"- `{f.rule}` {f.severity} `{f.path}`: {f.message}")
    lines.append("")
    for ch in _list(bp.get("chapters")):
        lines += [f"## {ch.get('id')}: {ch.get('title', '')}", "",
                  "| درس | نوع | دقیقه | زیربخش | مفهوم جدید | کامپوننت‌ها | هدف | قلاب درس بعد |",
                  "|---|---|---|---|---|---|---|---|"]
        for le in _list(ch.get("lessons")):
            lsteps = [s for s in steps if s.chapter == ch.get("id") and s.lesson == le.get("id")]
            comps = [s.component.get("type") for s in lsteps if s.component]
            summary = ", ".join(f"{t}×{comps.count(t)}" for t in sorted(set(comps))) or "-"
            concepts = sorted({c for s in lsteps for c in _list(s.data.get("teaches"))})
            lines.append(f"| {le.get('id')} {le.get('title', '')} | {le.get('kind', '')} | {le.get('minutes', '')} | "
                         f"{len(lsteps)} | {', '.join(concepts) or '-'} | {summary} | {le.get('goal', '')} | "
                         f"{next_hook(le) or '-'} |")
        lines.append("")
    # traceability
    lines += ["## ماتریس هدف → سنجش", "", "| هدف | سنجیده در |", "|---|---|"]
    by_outcome: dict[str, list[str]] = {}
    for s in steps:
        if s.component and s.component.get("outcome"):
            by_outcome.setdefault(s.component["outcome"], []).append(f"`{s.component.get('slug')}`")
    outcomes = [o for o in _list((spec or {}).get("outcomes", {}).get("abilities")) if isinstance(o, dict)]
    for o in outcomes or [{"id": k, "text": ""} for k in sorted(by_outcome)]:
        where = ", ".join(by_outcome.get(o.get("id"), [])) or "**هیچ‌جا**"
        lines.append(f"| {o.get('id')} {o.get('text', '')} | {where} |")
    # «section start» alone is true of every section; list only steps with a further reason
    risky = [r for r in churn_risk(bp) if set(r[2].split(", ")) - {"section start", "first 10%", "-"}][:10]
    lines += ["", "## زیربخش‌های پرریسک (تخمین از روی آمار ریزش)", ""]
    if risky:
        lines += ["| ریسک | زیربخش | دلیل |", "|---|---|---|"]
        for score, path, why in risky:
            lines.append(f"| {score} | `{path}` | {'، '.join(RISK_FA.get(w, w) for w in why.split(', '))} |")
    else:
        lines.append("- ریسک خاصی نیست؛ فقط شروع هر بخش و اول دوره که همیشه حساس‌ترن.")
    nudges = _list(fit.get("nudges"))
    if nudges:
        lines += ["", "## پیام‌های یادآوری", ""]
        lines += [f"- روز {n.get('day')} ({n.get('channel')}): {n.get('text')}" for n in nudges if isinstance(n, dict)]
    return "\n".join(lines) + "\n"
