"""Plugin problems: a local log of times the plugin itself got in the way (a guard blocked a
valid write, a lint rule is wrong, a skill lacks something), so the next course does not hit
it again and the problem can become a GitHub issue after the human agrees.

  problem add      record one entry at once (never touches GitHub)
  problem list     entries, optionally only the ones without an issue
  problem issue    draft of the GitHub issue + prefilled `issues/new` link (nothing is sent)
  problem link     mark an entry as filed (issue number or url) or as resolved

The log is `.jcs/plugin-problems.yaml` in the course workspace, or in the current folder when
there is no workspace. Entries must not hold personal data, learner data or tokens: text is
scrubbed (emails, long token-like strings) before it is stored.
"""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path
from urllib.parse import quote

import yaml

from . import __version__

REPO = "tisnima/Juniora-Course-Design-Pipeline"
FILE = Path(".jcs") / "plugin-problems.yaml"
COMPONENTS = ("hook", "lint-rule", "skill", "agent", "command", "cli", "other")
STATUSES = ("open", "filed", "resolved")
FIELDS = ("what", "expected", "steps", "workaround")
URL_LIMIT = 6000   # keep the prefilled link below what browsers and GitHub accept

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_TOKEN = re.compile(r"\b(?:[A-Za-z0-9_\-]{32,}|(?:ghp|gho|ghs|github_pat|sk|xox[bp])[_\-][A-Za-z0-9_\-]{10,})\b")


def scrub(text: str) -> str:
    return _TOKEN.sub("[token removed]", _EMAIL.sub("[email removed]", text or "")).strip()


def log_path(start: Path) -> Path:
    from . import paths
    ws = paths.find_workspace(start)
    return (ws or start.resolve()) / FILE


def _load(p: Path) -> list[dict]:
    if not p.is_file():
        return []
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return list(data.get("problems") or [])


def _save(p: Path, items: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump({"problems": items}, allow_unicode=True, sort_keys=False), encoding="utf-8")


def add(start: Path, *, component: str, what: str, expected: str = "", steps: str = "",
        workaround: str = "", today: dt.date | None = None) -> dict:
    if component not in COMPONENTS:
        raise ValueError(f"component must be one of: {', '.join(COMPONENTS)}")
    if not what.strip():
        raise ValueError("what happened is required")
    p = log_path(start)
    items = _load(p)
    entry = {
        "id": max([i.get("id", 0) for i in items] + [0]) + 1,
        "date": (today or dt.date.today()).isoformat(),
        "version": __version__,
        "component": component,
        "what": scrub(what),
        "expected": scrub(expected),
        "steps": scrub(steps),
        "workaround": scrub(workaround),
        "status": "open",
        "issue": None,
    }
    _save(p, items + [entry])
    return entry


def entries(start: Path, only_unfiled: bool = False) -> list[dict]:
    items = _load(log_path(start))
    return [i for i in items if i.get("status", "open") == "open" and not i.get("issue")] if only_unfiled else items


def _get(start: Path, pid: int) -> dict:
    for i in _load(log_path(start)):
        if i.get("id") == pid:
            return i
    raise ValueError(f"no entry {pid} in {log_path(start)}")


def title_of(e: dict) -> str:
    first = e["what"].splitlines()[0].strip()
    first = first if len(first) <= 80 else first[:77].rstrip() + "..."
    return f"{e['component']}: {first}"


def body_of(e: dict) -> str:
    parts = [f"## What happened\n\n{e['what']}"]
    for key, head in (("expected", "Expected"), ("steps", "Steps to reproduce"), ("workaround", "Workaround used")):
        if e.get(key):
            parts.append(f"## {head}\n\n{e[key]}")
    parts.append(f"Plugin version: {e['version']} · component: {e['component']} · recorded {e['date']}")
    return "\n\n".join(parts) + "\n"


def prefilled_url(e: dict, repo: str = REPO) -> str:
    title, body = title_of(e), body_of(e)
    while True:
        url = f"https://github.com/{repo}/issues/new?title={quote(title)}&body={quote(body)}"
        if len(url) <= URL_LIMIT or len(body) < 200:
            return url
        body = body[: int(len(body) * 0.8)].rstrip() + "\n\n(cut: full text in .jcs/plugin-problems.yaml)\n"


def draft(start: Path, pid: int) -> dict:
    e = _get(start, pid)
    return {"id": pid, "title": title_of(e), "body": body_of(e), "url": prefilled_url(e), "repo": REPO,
            "search": f"gh issue list --repo {REPO} --state all --search {quote(e['component'])!r}"}


def link(start: Path, pid: int, issue: str | None = None, status: str | None = None) -> dict:
    p = log_path(start)
    items = _load(p)
    for i in items:
        if i.get("id") == pid:
            if issue:
                i["issue"] = issue
                i["status"] = "filed" if status is None else status
            if status:
                if status not in STATUSES:
                    raise ValueError(f"status must be one of: {', '.join(STATUSES)}")
                i["status"] = status
            _save(p, items)
            return i
    raise ValueError(f"no entry {pid} in {p}")


def format_list(items: list[dict]) -> str:
    if not items:
        return "no plugin problems recorded"
    return "\n".join(f"#{i['id']} [{i.get('status', 'open')}] {i['date']} {i['component']}: "
                     f"{i['what'].splitlines()[0]}" + (f"  → {i['issue']}" if i.get("issue") else "")
                     for i in items)
