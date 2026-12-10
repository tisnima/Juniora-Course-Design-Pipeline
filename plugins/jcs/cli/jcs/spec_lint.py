"""`jcs spec lint`: deterministic checks for spec.yaml.

Each rule has a stable ID so findings can be cited in reviews, ignored per
course (spec.lint_ignore: [SPEC-…]) and covered by a good/bad fixture in tests.
Rule -> retention-playbook reference (R#) is given where one applies.
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, asdict
from pathlib import Path

import yaml

from . import paths

SEVERITIES = ("error", "warning")

RULES = {
    "SPEC-001": "required field missing",
    "SPEC-002": "wrong type or value not allowed",
    "SPEC-003": "slug format",
    "SPEC-004": "unknown track_slug",
    "SPEC-005": "outcomes count must be 3..8",
    "SPEC-006": "outcome is not measurable",
    "SPEC-007": "vague word without a number or criterion",
    "SPEC-008": "step budget (R17)",
    "SPEC-009": "session length outside 10-15 min (R15)",
    "SPEC-010": "section length outside 4-8 subsections (R2)",
    "SPEC-011": "first-try target outside 70-90% (R7)",
    "SPEC-012": "no judge/problem in a starter (R18)",
    "SPEC-013": "revise block inconsistent with mode",
    "SPEC-014": "placeholder value left (TODO)",
    "SPEC-015": "character does not belong to the track",
    "SPEC-016": "component cap above playbook limit",
    "SPEC-017": "date format",
    "SPEC-018": "audience age range",
    "SPEC-019": "outcome evidence uses a disallowed component",
    "SPEC-020": "next course (conversion target) is not in the catalog",
    "SPEC-021": "structure lists do not match chapter count",
    "SPEC-022": "microlearning must be on (R3)",
    "SPEC-023": "range must be [min, max] with min <= max",
    "SPEC-024": "inputs entry malformed",
    "SPEC-025": "inputs file not found",
    "SPEC-026": "file in inputs/ not listed in spec inputs",
    "SPEC-027": "media.existing_videos is replaced by inputs",
    "SPEC-028": "embedded video longer than 180 s (R5)",
}

VAGUE_FA = ["جذاب", "مناسب", "چند تا", "چندتا", "تا حدی", "کمی", "خیلی", "زیاد", "به اندازه کافی",
            "به‌اندازهٔ کافی", "خوب", "بهتر", "عالی", "سرگرم‌کننده", "حرفه‌ای", "متوسط", "معقول"]
VAGUE_EN = ["engaging", "appropriate", "some", "a few", "several", "nice", "good", "fun", "reasonable"]
NON_MEASURABLE = ["آشنا", "بفهمد", "بفهمه", "بداند", "بدونه", "درک کند", "درک کنه", "یاد بگیرد",
                  "یاد بگیره", "understand", "know", "learn about", "be familiar"]
EVIDENCE_TO_COMPONENT = {
    "mcq": "multi_choice", "code_completion": "code_completion", "completion": "completion",
    "interactive": "interactive", "problem": "problem", "web_preview": "web_preview",
    "chatbot": "chatbot", "project": None,
}
PLAYBOOK_CAPS = {"chatbot": ("per_chapter", 1), "interactive": ("per_chapter", 1)}
DIGIT_RE = re.compile(r"[0-9۰-۹٠-٩]")
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FREE_TEXT_FIELDS = [
    ("audience", "motivation"), ("outcomes", "final_project"),
    ("narrative_engagement", "theme"), ("narrative_engagement", "learner_role"),
    ("narrative_engagement", "first_lesson_hook"), ("accuracy_safety", "age_appropriateness"),
]


@dataclass
class Finding:
    rule: str
    severity: str
    path: str
    message: str

    def as_dict(self) -> dict:
        return asdict(self)


class _Ctx:
    def __init__(self, spec: dict, catalog: dict, characters: dict):
        self.spec = spec
        self.catalog = catalog
        self.characters = characters
        self.findings: list[Finding] = []
        self.ignored = set(spec.get("lint_ignore") or []) if isinstance(spec, dict) else set()

    def add(self, rule: str, severity: str, path: str, message: str) -> None:
        if rule not in self.ignored:
            self.findings.append(Finding(rule, severity, path, message))

    def get(self, *keys, default=None):
        node = self.spec
        for k in keys:
            if not isinstance(node, dict) or k not in node:
                return default
            node = node[k]
        return node


def _is_placeholder(v) -> bool:
    return isinstance(v, str) and v.strip().upper() in ("TODO", "", "...", "TBD")


def _req(ctx: _Ctx, *keys, typ=None, choices=None, allow_placeholder=False):
    path = ".".join(keys)
    v = ctx.get(*keys, default=KeyError)
    if v is KeyError or v is None:
        ctx.add("SPEC-001", "error", path, "missing")
        return None
    if not allow_placeholder and _is_placeholder(v):
        ctx.add("SPEC-014", "error", path, f"still a placeholder: {v!r}")
        return None
    if typ and not isinstance(v, typ) or (typ in (int, float) and isinstance(v, bool)):
        ctx.add("SPEC-002", "error", path, f"expected {getattr(typ, '__name__', typ)}, got {type(v).__name__}")
        return None
    if choices and v not in choices:
        ctx.add("SPEC-002", "error", path, f"{v!r} not in {list(choices)}")
        return None
    return v


def _range(ctx: _Ctx, *keys):
    path = ".".join(keys)
    v = ctx.get(*keys)
    if v is None:
        ctx.add("SPEC-001", "error", path, "missing")
        return None
    ok = (isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                                       for x in v) and v[0] <= v[1])
    if not ok:
        ctx.add("SPEC-023", "error", path, f"expected [min, max], got {v!r}")
        return None
    return v


def _vague(text: str) -> list[str]:
    if not isinstance(text, str) or DIGIT_RE.search(text):
        return []
    found = [w for w in VAGUE_FA if w in text]
    low = text.lower()
    found += [w for w in VAGUE_EN if re.search(rf"\b{re.escape(w)}\b", low)]
    return found


def _track_slugs(catalog: dict) -> set[str]:
    return {t.get("slug") for t in catalog.get("tracks", []) if t.get("slug")}


def _check_inputs(ctx: _Ctx, ws: Path | None) -> None:
    from . import inputs as inp
    entries = ctx.get("inputs", default=[])
    if entries in (None, ""):
        entries = []
    if not isinstance(entries, list):
        ctx.add("SPEC-024", "error", "inputs", "must be a list")
        return
    listed = set()
    for i, e in enumerate(entries):
        p = f"inputs[{i}]"
        if not isinstance(e, dict):
            ctx.add("SPEC-024", "error", p, "each entry needs file, kind, use, about")
            continue
        f = e.get("file")
        for key in ("file", "kind", "use", "about"):
            if not e.get(key) or _is_placeholder(e.get(key)):
                ctx.add("SPEC-024", "error", f"{p}.{key}", "missing")
        kinds = set(inp.KINDS) | {"other"}
        if e.get("kind") and e["kind"] not in kinds:
            ctx.add("SPEC-024", "error", f"{p}.kind", f"{e['kind']!r} not in {sorted(kinds)}")
        if e.get("use") and e["use"] not in inp.USES:
            ctx.add("SPEC-024", "error", f"{p}.use", f"{e['use']!r} not in {list(inp.USES)}")
        if e.get("use") == "embed" and e.get("kind") in inp.TIMED:
            dur = e.get("duration_sec")
            if not isinstance(dur, int) or isinstance(dur, bool):
                ctx.add("SPEC-024", "error", f"{p}.duration_sec", "embedded video/audio needs duration_sec")
            elif e["kind"] == "video" and dur > 180:
                ctx.add("SPEC-028", "warning", p, f"{dur} s; R5 says ≤ 180 s (≤ 90 s in the first 10%)")
        if isinstance(f, str) and f:
            listed.add(f.replace("\\", "/"))
            if ws is not None and not (ws / f).exists() and not e.get("url"):
                ctx.add("SPEC-025", "error", f"{p}.file", f"{f} does not exist (and no url)")
    if ws is not None:
        for item in inp.scan(ws / "inputs", rel_to=ws, probe=False):
            if item["file"] not in listed:
                ctx.add("SPEC-026", "warning", "inputs",
                        f"{item['file']} ({item['kind']}) is in inputs/ but not listed; say how it is used")
    if ctx.get("media", "existing_videos"):
        ctx.add("SPEC-027", "warning", "media.existing_videos", "list videos under inputs (with url)")


def check(spec: dict, catalog: dict | None = None, characters: dict | None = None,
          ws: Path | None = None) -> list[Finding]:
    if not isinstance(spec, dict):
        return [Finding("SPEC-002", "error", "", "spec must be a YAML mapping")]
    ctx = _Ctx(spec, catalog or {}, characters or {})

    # ---- meta
    mode = _req(ctx, "meta", "mode", choices=("new", "revise"))
    _req(ctx, "meta", "title", typ=str)
    slug = _req(ctx, "meta", "slug", typ=str)
    if slug and not SLUG_RE.match(slug):
        ctx.add("SPEC-003", "error", "meta.slug", f"{slug!r}: use lowercase a-z, 0-9 and single hyphens")
    track = _req(ctx, "meta", "track_slug", typ=str)
    known = _track_slugs(ctx.catalog)
    if track and known and track not in known:
        ctx.add("SPEC-004", "error", "meta.track_slug", f"{track!r} is not in the catalog snapshot "
                f"({', '.join(sorted(known))})")
    level = _req(ctx, "meta", "level", typ=int)
    role = _req(ctx, "meta", "role", choices=("starter", "main", "side"))
    langs = _req(ctx, "meta", "languages", typ=list)
    if langs is not None and "fa" not in langs:
        ctx.add("SPEC-002", "error", "meta.languages", "fa is required")
    _req(ctx, "meta", "owner", typ=str)
    deadline = _req(ctx, "meta", "deadline")
    if deadline is not None:
        try:
            dt.date.fromisoformat(str(deadline))
        except ValueError:
            ctx.add("SPEC-017", "error", "meta.deadline", f"{deadline!r} is not YYYY-MM-DD")
    is_starter = role == "starter" or level == 0

    # ---- audience
    amin = _req(ctx, "audience", "age_min", typ=int)
    amax = _req(ctx, "audience", "age_max", typ=int)
    if amin is not None and amax is not None and not (6 <= amin <= amax <= 18):
        ctx.add("SPEC-018", "error", "audience", f"age range {amin}-{amax} must satisfy 6 <= min <= max <= 18")
    _req(ctx, "audience", "channel", choices=("b2c", "school", "iran-digital"))
    _req(ctx, "audience", "device", choices=("mobile-first", "desktop-first"))
    _req(ctx, "audience", "motivation", typ=str)

    # ---- outcomes
    abilities = _req(ctx, "outcomes", "abilities", typ=list)
    caps = ctx.get("components", "max", default={}) or {}
    if abilities is not None:
        if not 3 <= len(abilities) <= 8:
            ctx.add("SPEC-005", "error", "outcomes.abilities", f"{len(abilities)} outcomes; need 3..8")
        for i, ab in enumerate(abilities):
            p = f"outcomes.abilities[{i}]"
            if not isinstance(ab, dict):
                ctx.add("SPEC-002", "error", p, "each outcome needs id, text, evidence")
                continue
            text = ab.get("text")
            if _is_placeholder(text):
                ctx.add("SPEC-014", "error", p + ".text", "still a placeholder")
            elif isinstance(text, str):
                bad = [w for w in NON_MEASURABLE if w in text.lower()]
                if bad:
                    ctx.add("SPEC-006", "error", p + ".text",
                            f"'{text}' uses {bad}; write an observable action (می‌تونه … بسازه/بنویسه/تشخیص بده)")
            ev = ab.get("evidence")
            if not isinstance(ev, list) or not ev:
                ctx.add("SPEC-001", "error", p + ".evidence", "list how this outcome is measured")
                continue
            for e in ev:
                if e not in EVIDENCE_TO_COMPONENT:
                    ctx.add("SPEC-002", "error", p + ".evidence", f"unknown evidence {e!r}")
                    continue
                comp = EVIDENCE_TO_COMPONENT[e]
                if comp and caps and caps.get(comp, 0) == 0:
                    ctx.add("SPEC-019", "error", p + ".evidence",
                            f"evidence {e!r} needs component {comp!r}, but components.max.{comp} is 0")
    _req(ctx, "outcomes", "final_project", typ=str)

    # ---- structure
    chapters = _req(ctx, "structure", "chapters", typ=int)
    lpc = _req(ctx, "structure", "lessons_per_chapter", typ=list)
    if chapters is not None and lpc is not None and len(lpc) != chapters:
        ctx.add("SPEC-021", "error", "structure.lessons_per_chapter",
                f"{len(lpc)} entries for {chapters} chapters")
    mins = _req(ctx, "structure", "minutes_per_lesson", typ=int)
    if mins is not None and not 10 <= mins <= 15:
        ctx.add("SPEC-009", "warning", "structure.minutes_per_lesson", f"{mins} min; playbook R15 says 10-15")
    pilot = ctx.get("structure", "pilot", default=[])
    if pilot not in (None, []) and not (isinstance(pilot, list) and all(isinstance(x, str) and x.strip()
                                                                        for x in pilot)):
        ctx.add("SPEC-002", "error", "structure.pilot", "a list of lessons (text or c01/l02), or []")
    if ctx.get("structure", "microlearning") is not True:
        ctx.add("SPEC-022", "error", "structure.microlearning", "classic lesson pages lose 10.6% (R3)")

    # ---- narrative
    for key in ("theme", "learner_role", "first_lesson_hook"):
        _req(ctx, "narrative_engagement", key, typ=str)
    char = ctx.get("narrative_engagement", "character", default="auto")
    if char not in (None, "auto") and ctx.characters and track:
        owner = {c.get("id"): c.get("track_slug") for c in ctx.characters.get("characters", [])}
        if char not in owner:
            ctx.add("SPEC-015", "error", "narrative_engagement.character", f"unknown character {char!r}")
        elif owner[char] not in (None, track):
            ctx.add("SPEC-015", "warning", "narrative_engagement.character",
                    f"{char!r} belongs to track {owner[char]!r}, not {track!r}")
    # optional (house rule 2026-11-30): only checked when the human asked for one
    target = ctx.get("narrative_engagement", "conversion", "target_course_slug")
    known_courses = {c.get("slug") for c in ctx.catalog.get("courses", [])}
    if target and known_courses and target not in known_courses:
        ctx.add("SPEC-020", "warning", "narrative_engagement.conversion.target_course_slug",
                f"{target!r} is not a course in the catalog snapshot")

    # ---- pedagogy
    _req(ctx, "pedagogy", "difficulty_curve", choices=("gentle", "linear", "steep"))
    _range(ctx, "pedagogy", "assessment_policy", "mcq_per_lesson")
    _range(ctx, "pedagogy", "assessment_policy", "cc_per_lesson")

    # ---- components
    if not isinstance(caps, dict) or not caps:
        ctx.add("SPEC-001", "error", "components.max", "missing component caps")
        caps = {}
    for comp, (kind, limit) in PLAYBOOK_CAPS.items():
        n = caps.get(comp, 0)
        if chapters and isinstance(n, int) and n > limit * chapters:
            ctx.add("SPEC-016", "warning", f"components.max.{comp}",
                    f"{n} > {limit} per chapter x {chapters} chapters")
    judge = _req(ctx, "components", "judge", choices=("none", "python_judge", "quera"))
    _req(ctx, "components", "editor_language", choices=("python", "cpp", "web", "blockpy", "none"))
    if is_starter and (judge not in (None, "none") or caps.get("problem", 0) > 0):
        ctx.add("SPEC-012", "error", "components", "starters have no judged exercises or problems (R18)")

    # ---- revise
    rev = ctx.get("revise")
    if mode == "revise":
        if not isinstance(rev, dict) or not rev.get("course_id"):
            ctx.add("SPEC-013", "error", "revise.course_id", "mode is revise: course_id is required")
        else:
            _req(ctx, "revise", "subtype", choices=("fix", "restructure", "extend", "microlearning-ize"))
            for k in ("scope", "evidence"):
                if not rev.get(k):
                    ctx.add("SPEC-013", "error", f"revise.{k}", "required in revise mode")
            if not rev.get("hypothesis"):
                ctx.add("SPEC-013", "error", "revise.hypothesis", "state what should improve and why")
    elif isinstance(rev, dict) and rev.get("course_id"):
        ctx.add("SPEC-013", "warning", "revise", "revise.course_id is set but meta.mode is new")

    # ---- targets
    steps = _req(ctx, "targets", "steps_total", typ=int)
    if steps is not None:
        if is_starter and steps > 40:
            ctx.add("SPEC-008", "error", "targets.steps_total", f"{steps} steps; starters must be <= 40 (R17)")
        elif not is_starter and steps > 200:
            ctx.add("SPEC-008", "warning", "targets.steps_total", f"{steps} steps; split into two levels (R17)")
    mps = _range(ctx, "targets", "minutes_per_session")
    if mps and (mps[0] < 10 or mps[1] > 15):
        ctx.add("SPEC-009", "warning", "targets.minutes_per_session", f"{mps}; R15 says 10-15")
    sps = _range(ctx, "targets", "subsections_per_section")
    if sps and (sps[0] < 4 or sps[1] > 8):
        ctx.add("SPEC-010", "warning", "targets.subsections_per_section", f"{sps}; R2 says 4-8")
    ftt = _range(ctx, "targets", "first_try_target")
    if ftt and (ftt[0] < 0.70 or ftt[1] > 0.90):
        ctx.add("SPEC-011", "warning", "targets.first_try_target", f"{ftt}; R7 says 0.70-0.90")
    _req(ctx, "targets", "problem_avg_attempts_max", typ=(int, float))
    _req(ctx, "targets", "tolerance", typ=(int, float))

    # ---- acceptance
    _req(ctx, "acceptance", "cc_first_try_min", typ=(int, float))
    _req(ctx, "acceptance", "completion_rate_target", typ=(int, float))

    # ---- vague language anywhere in free text
    for keys in FREE_TEXT_FIELDS:
        words = _vague(ctx.get(*keys))
        if words:
            ctx.add("SPEC-007", "warning", ".".join(keys),
                    f"vague {words} without a number or criterion; say how it is measured")
    for i, ab in enumerate(abilities or []):
        if isinstance(ab, dict):
            words = _vague(ab.get("text"))
            if words:
                ctx.add("SPEC-007", "error", f"outcomes.abilities[{i}].text",
                        f"vague {words}; outcomes must be measurable")
    _check_inputs(ctx, ws)
    return ctx.findings


def load_context() -> tuple[dict, dict]:
    from .snapshots import load_catalog
    catalog = load_catalog()
    characters = yaml.safe_load(paths.CHARACTERS.read_text(encoding="utf-8")) \
        if paths.CHARACTERS.exists() else {}
    return catalog, characters


def lint_file(path: Path) -> list[Finding]:
    try:
        spec = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [Finding("SPEC-001", "error", str(path), "spec file not found")]
    except yaml.YAMLError as e:
        return [Finding("SPEC-002", "error", str(path), f"invalid YAML: {e}")]
    catalog, characters = load_context()
    return check(spec, catalog, characters, ws=path.resolve().parent)


def format_report(findings: list[Finding], path: Path) -> str:
    if not findings:
        return f"{path}: OK (0 findings)"
    errors = sum(f.severity == "error" for f in findings)
    lines = [f"{path}: {errors} error(s), {len(findings) - errors} warning(s)"]
    for f in sorted(findings, key=lambda f: (f.severity != "error", f.rule, f.path)):
        lines.append(f"  {f.severity:7} {f.rule} {f.path}: {f.message}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
def _join(v) -> str:
    if isinstance(v, list):
        return "، ".join(str(x) for x in v) or "-"
    return "-" if v in (None, "") else str(v)


def _rng(v) -> str:
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
        return f"{v[0]} تا {v[1]}"
    return _join(v)


def _course_label(slug) -> str:
    from .snapshots import course_label
    return course_label(slug)


def render_markdown(spec: dict, findings: list[Finding], decisions: str = "") -> str:
    """Details of spec.yaml (spec.md). The human approves the plan page (blueprint.md); this is
    the reference behind it."""
    g = lambda *k: _Ctx(spec, {}, {}).get(*k)  # noqa: E731
    lines = [f"# جزئیات اسپک: {g('meta', 'title')}", "",
             "صفحهٔ تأیید، `blueprint.md` (طرح دوره) است؛ این فایل فقط مرجع جزئیاته.", "",
             f"- مسیر: `{g('meta', 'track_slug')}` · سطح: {g('meta', 'level')} · نقش: {g('meta', 'role')} · "
             f"slug: `{g('meta', 'slug')}`",
             f"- مخاطب: {g('audience', 'age_min')} تا {g('audience', 'age_max')} سال · کانال: "
             f"{g('audience', 'channel')} · {g('audience', 'device')}",
             f"- دانش قبلی: {_join(g('audience', 'prior_knowledge'))} · پیش‌نیاز: "
             f"{_join(g('audience', 'prerequisite_courses'))}",
             f"- انگیزه: {g('audience', 'motivation')}",
             f"- مسئول: {g('meta', 'owner')} · ددلاین: {g('meta', 'deadline')}", ""]
    errors = [f for f in findings if f.severity == "error"]
    warns = [f for f in findings if f.severity == "warning"]
    lines += [f"## وضعیت lint: {len(errors)} خطا، {len(warns)} هشدار", ""]
    lines += [f"- `{f.rule}` {f.severity} `{f.path}`: {f.message}" for f in errors + warns]
    lines += ["", "## اهداف (بعد از دوره می‌تونه…)", "", "| id | هدف | سنجش با |", "|---|---|---|"]
    for o in g("outcomes", "abilities") or []:
        if isinstance(o, dict):
            lines.append(f"| {o.get('id')} | {o.get('text')} | {_join(o.get('evidence'))} |")
    lines += ["", f"- پروژهٔ نهایی: {g('outcomes', 'final_project')}",
              f"- خارج از دامنه: {_join(g('outcomes', 'out_of_scope'))}", "",
              "## ساختار و اهداف عددی", "",
              f"- {g('structure', 'chapters')} فصل، درس در هر فصل: {_join(g('structure', 'lessons_per_chapter'))}، "
              f"هر درس {g('structure', 'minutes_per_lesson')} دقیقه",
              f"- درس نمونه: {_join(g('structure', 'pilot')) if g('structure', 'pilot') else 'ایجنت انتخاب می‌کنه'}",
              f"- کل زیربخش‌ها: {g('targets', 'steps_total')} · زیربخش در هر بخش: {_rng(g('targets', 'subsections_per_section'))} · "
              f"مفهوم جدید در هر درس ≤ {g('targets', 'new_concepts_per_lesson_max')}",
              f"- first-try هدف: {_rng(g('targets', 'first_try_target'))} · تحمل: ±{g('targets', 'tolerance')}",
              f"- پذیرش: first-try CC ≥ {g('acceptance', 'cc_first_try_min')} · اتمام دوره ≥ "
              f"{g('acceptance', 'completion_rate_target')}", "",
              "## روایت", "",
              f"- تم: {g('narrative_engagement', 'theme')}",
              f"- نقش یادگیرنده: {g('narrative_engagement', 'learner_role')}",
              f"- قلاب درس اول: {g('narrative_engagement', 'first_lesson_hook')}",
              f"- کاراکتر: {g('narrative_engagement', 'character')} · راوی: {g('narrative_engagement', 'narrator')}",
              "- دورهٔ بعدی: " + (
                  f"{_course_label(g('narrative_engagement', 'conversion', 'target_course_slug'))} · "
                  f"CTA: {g('narrative_engagement', 'conversion', 'cta') or '-'}"
                  if g('narrative_engagement', 'conversion', 'target_course_slug')
                  else "پیشنهاد نمی‌شه (پیش‌فرض)"), "",
              "## آموزش", "",
              f"- مفهوم‌های اجباری: {_join(g('pedagogy', 'required_concepts'))}",
              f"- بدفهمی‌ها: {_join(g('pedagogy', 'misconceptions'))}",
              f"- دامنهٔ مثال‌ها: {_join(g('pedagogy', 'example_domains'))}",
              f"- شیب دشواری: {g('pedagogy', 'difficulty_curve')}", "",
              "## کامپوننت‌ها (سقف در کل دوره)", "", "| نوع | سقف |", "|---|---|"]
    for k, v in (g("components", "max") or {}).items():
        lines.append(f"| {k} | {v} |")
    lines += ["", f"- ادیتور: {g('components', 'editor_language')} · جاج: {g('components', 'judge')}"]
    if g("meta", "mode") == "revise":
        lines += ["", "## تغییر (revise)", "",
                  f"- دوره: {g('revise', 'course_id')} · نوع: {g('revise', 'subtype')}",
                  f"- محدوده: {_join(g('revise', 'scope'))} · دست‌نخورده: {_join(g('revise', 'frozen'))}",
                  f"- شواهد: {_join(g('revise', 'evidence'))}",
                  f"- فرضیه: {g('revise', 'hypothesis')}"]
    files = [e for e in (g("inputs") or []) if isinstance(e, dict)]
    use_fa = {"embed": "در دوره", "reference": "فقط منبع", "ignore": "استفاده نمی‌شه"}
    lines += ["", f"## فایل‌های ورودی ({len(files)})", ""]
    if files:
        lines += ["| فایل | نوع | استفاده | درباره | جا |", "|---|---|---|---|---|"]
        for e in files:
            dur = f" ({e['duration_sec']} ث)" if e.get("duration_sec") else ""
            lines.append(f"| `{e.get('file')}` | {e.get('kind')}{dur} | {use_fa.get(e.get('use'), e.get('use'))} | "
                         f"{e.get('about') or '-'} | {e.get('placement') or 'بلوپرینت'} |")
    else:
        lines.append("- (هیچ فایلی نیست)")
    picked = [ln for ln in decisions.splitlines() if re.match(r"^- \d{4}-\d{2}-\d{2} spec:", ln)]
    lines += ["", "## تصمیم‌های ثبت‌شده هنگام نوشتن اسپک", ""]
    lines += picked or ["- (هیچ)"]
    return "\n".join(lines) + "\n"


def render_file(spec_path: Path) -> Path:
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    decisions_path = spec_path.parent / ".jcs" / "decisions.md"
    decisions = decisions_path.read_text(encoding="utf-8") if decisions_path.exists() else ""
    out = spec_path.with_suffix(".md")
    out.write_text(render_markdown(spec, lint_file(spec_path), decisions), encoding="utf-8")
    return out
