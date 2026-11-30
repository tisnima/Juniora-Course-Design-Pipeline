"""The generator/critic review loop: file formats, validation and the stop rule.

Layout (one folder per lesson and round):
  reviews/c01-l02/r1/<critic>.yaml     a critic's verdict (scores + issues)
  reviews/c01-l02/r1/responses.yaml    the generator's answer to every issue (fixed | rejected)
  reviews/c01-l02/r1/arbiter.yaml      the arbiter's ruling on every rejected issue
A lesson PASSES when the latest round has every required critic, no open blocker/major,
every rubric score >= rubric_min, and `jcs lint` + `jcs test` have no errors. After
`max_rounds` rounds without passing it is ESCALATED to the human at the next gate.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from . import paths
from .spec_lint import Finding

REVIEWERS = ("pedagogy", "language", "accuracy", "engagement", "learner")
BREAKERS = {"cc-breaker": {"code_completion"}, "question-breaker": {"multi_choice", "completion"}}
SEVERITIES = ("blocker", "major", "minor")
MAX_ROUNDS = 3
RUBRIC_MIN = 4


def checklists() -> dict:
    return yaml.safe_load((paths.KNOWLEDGE / "qa-checklists.yaml").read_text(encoding="utf-8"))


def lesson_dir(ws: Path, lesson_key: str) -> Path:
    return ws / "reviews" / lesson_key.replace("/", "-")


def rounds(ws: Path, lesson_key: str) -> list[int]:
    d = lesson_dir(ws, lesson_key)
    if not d.is_dir():
        return []
    return sorted(int(p.name[1:]) for p in d.iterdir() if p.is_dir() and p.name[1:].isdigit()
                  and p.name.startswith("r"))


def required_critics(component_types: set[str]) -> list[str]:
    need = list(REVIEWERS)
    for critic, types in BREAKERS.items():
        if component_types & types:
            need.append(critic)
    return need


def new_round(ws: Path, lesson_key: str, component_types: set[str]) -> tuple[int, Path, list[str]]:
    n = (rounds(ws, lesson_key) or [0])[-1] + 1
    d = lesson_dir(ws, lesson_key) / f"r{n}"
    d.mkdir(parents=True, exist_ok=True)
    return n, d, required_critics(component_types)


def _load(path: Path):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as e:
        return {"_error": str(e)}


def validate_round(ws: Path, lesson_key: str, n: int) -> list[Finding]:
    """Schema check of one round's files (RV-001: critic file, RV-002: responses, RV-003: arbiter)."""
    cl = checklists()
    out: list[Finding] = []
    d = lesson_dir(ws, lesson_key) / f"r{n}"
    known = {c: {i["id"] for i in v["items"]} for c, v in cl["critics"].items()}
    issue_ids: set[str] = set()
    for f in sorted(d.glob("*.yaml")):
        if f.stem in ("responses", "arbiter"):
            continue
        loc = f.relative_to(ws).as_posix()
        data = _load(f)
        if "_error" in data:
            out.append(Finding("RV-001", "error", loc, f"invalid YAML: {data['_error']}"))
            continue
        critic = data.get("critic") or f.stem
        if critic not in known:
            out.append(Finding("RV-001", "error", loc, f"unknown critic {critic!r}"))
            continue
        dims = cl["critics"][critic]["rubric"]
        scores = data.get("scores") or {}
        for dim in dims:
            s = scores.get(dim)
            if not isinstance(s, int) or not 1 <= s <= 5:
                out.append(Finding("RV-001", "error", loc, f"scores.{dim} must be an integer 1-5"))
        issues = data.get("issues")
        if not isinstance(issues, list):
            out.append(Finding("RV-001", "error", loc, "issues must be a list (may be empty, then say why in note)"))
            continue
        if not issues and not data.get("note"):
            out.append(Finding("RV-001", "error", loc, "no issues: write `note` with the evidence that nothing is wrong"))
        for i, it in enumerate(issues):
            p = f"{loc}:issues[{i}]"
            if not isinstance(it, dict):
                out.append(Finding("RV-001", "error", p, "issue must be a mapping"))
                continue
            for k in ("id", "checklist", "severity", "where", "evidence", "suggestion"):
                if not it.get(k):
                    out.append(Finding("RV-001", "error", p, f"missing {k}"))
            if it.get("checklist") and it["checklist"] not in known[critic]:
                out.append(Finding("RV-001", "error", p, f"checklist {it['checklist']!r} is not a {critic} item"))
            if it.get("severity") and it["severity"] not in SEVERITIES:
                out.append(Finding("RV-001", "error", p, f"severity one of {SEVERITIES}"))
            issue_ids.add(f"{critic}/{it.get('id')}")
    resp = _load(d / "responses.yaml") if (d / "responses.yaml").exists() else None
    if resp is not None:
        for i, r in enumerate(resp.get("responses") or []):
            p = f"{(d / 'responses.yaml').relative_to(ws).as_posix()}:responses[{i}]"
            if r.get("issue") not in issue_ids:
                out.append(Finding("RV-002", "error", p, f"unknown issue {r.get('issue')!r}"))
            if r.get("action") not in ("fixed", "rejected"):
                out.append(Finding("RV-002", "error", p, "action is fixed or rejected"))
            if r.get("action") == "rejected" and not r.get("note"):
                out.append(Finding("RV-002", "error", p, "a rejection needs a reason in note"))
    arb = _load(d / "arbiter.yaml") if (d / "arbiter.yaml").exists() else None
    if arb is not None:
        for i, r in enumerate(arb.get("rulings") or []):
            p = f"{(d / 'arbiter.yaml').relative_to(ws).as_posix()}:rulings[{i}]"
            if r.get("issue") not in issue_ids:
                out.append(Finding("RV-003", "error", p, f"unknown issue {r.get('issue')!r}"))
            if r.get("ruling") not in ("uphold", "dismiss"):
                out.append(Finding("RV-003", "error", p, "ruling is uphold or dismiss"))
    return out


@dataclass
class LessonStatus:
    lesson: str
    round: int
    verdict: str                     # NOT_STARTED | NEEDS_CRITICS | NEEDS_RESPONSES | NEEDS_ARBITER | NEXT_ROUND | PASS | ESCALATE
    missing_critics: list[str] = field(default_factory=list)
    open_issues: list[dict] = field(default_factory=list)
    min_score: int | None = None
    machine_errors: int = 0
    schema_errors: int = 0
    personas: list[dict] = field(default_factory=list)

    def as_dict(self) -> dict:
        return self.__dict__.copy()


def status(ws: Path, lesson_key: str, component_types: set[str], machine_errors: int,
           rubric_min: int = RUBRIC_MIN, max_rounds: int = MAX_ROUNDS) -> LessonStatus:
    rs = rounds(ws, lesson_key)
    if not rs:
        return LessonStatus(lesson_key, 0, "NOT_STARTED", required_critics(component_types),
                            machine_errors=machine_errors)
    n = rs[-1]
    d = lesson_dir(ws, lesson_key) / f"r{n}"
    st = LessonStatus(lesson_key, n, "", machine_errors=machine_errors)
    st.schema_errors = sum(f.severity == "error" for f in validate_round(ws, lesson_key, n))
    issues, scores = [], []
    present = set()
    for f in sorted(d.glob("*.yaml")):
        if f.stem in ("responses", "arbiter"):
            continue
        data = _load(f)
        critic = data.get("critic") or f.stem
        present.add(critic)
        scores += [s for s in (data.get("scores") or {}).values() if isinstance(s, int)]
        for it in data.get("issues") or []:
            if isinstance(it, dict):
                issues.append({**it, "key": f"{critic}/{it.get('id')}", "critic": critic})
        st.personas += data.get("personas") or []
    st.missing_critics = [c for c in required_critics(component_types) if c not in present]
    st.min_score = min(scores) if scores else None
    resp = {r.get("issue"): r for r in (_load(d / "responses.yaml").get("responses") or [])} \
        if (d / "responses.yaml").exists() else {}
    arb = {r.get("issue"): r for r in (_load(d / "arbiter.yaml").get("rulings") or [])} \
        if (d / "arbiter.yaml").exists() else {}
    needs_response, needs_arbiter = False, False
    for it in issues:
        r, a = resp.get(it["key"]), arb.get(it["key"])
        if a and a.get("ruling") == "dismiss":
            continue
        if r and r.get("action") == "fixed":
            continue
        if r and r.get("action") == "rejected" and not a:
            needs_arbiter = True
        if not r and it.get("severity") in ("blocker", "major"):
            needs_response = True
        st.open_issues.append({k: it.get(k) for k in ("key", "severity", "checklist", "where", "evidence")}
                              | {"state": "upheld" if a else ("rejected" if r else "open")})
    # A hard issue raised in this round (and not dismissed) means the lesson changed or must
    # change, so critics have to look again: only a clean round passes.
    hard_raised = [i for i in issues if i.get("severity") in ("blocker", "major")
                   and arb.get(i["key"], {}).get("ruling") != "dismiss"]
    scores_ok = st.min_score is None or st.min_score >= rubric_min
    if st.missing_critics or st.schema_errors:
        st.verdict = "NEEDS_CRITICS"
    elif needs_response:
        st.verdict = "NEEDS_RESPONSES"
    elif needs_arbiter:
        st.verdict = "NEEDS_ARBITER"
    elif not hard_raised and scores_ok and machine_errors == 0:
        st.verdict = "PASS"
    else:
        st.verdict = "ESCALATE" if n >= max_rounds else "NEXT_ROUND"
    return st


def format_status(sts: list[LessonStatus]) -> str:
    lines = [f"{'lesson':10} {'round':5} {'verdict':16} {'open b/m':8} {'min':4} {'lint/test err':13} missing"]
    for s in sts:
        hard = sum(i["severity"] in ("blocker", "major") for i in s.open_issues)
        lines.append(f"{s.lesson:10} {s.round:<5} {s.verdict:16} {hard:<8} {s.min_score if s.min_score is not None else '-':<4} "
                     f"{s.machine_errors:<13} {', '.join(s.missing_critics) or '-'}")
    return "\n".join(lines)
