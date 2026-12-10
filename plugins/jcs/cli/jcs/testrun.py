"""`jcs test`: execute what can be executed.

T-001  every ```python-editor / ```python block runs (python -I -W error, 10 s timeout)
T-002  code-completion (python): the solved code runs and prints expected_output
T-003  code-completion: no other arrangement of the buttons (answers + traps) gives the
       same result, and every trap changes the result (port of Code-up-starter cc_fixes.py)
T-004  judges/<slug>/: solution passes its tests, the starter (main.py) fails them
T-005  web previews: single self-contained file, viewport meta, size budget
"""
from __future__ import annotations

import itertools
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .content import code_blocks, load_lessons
from .lint import BLANK_RE
from .spec_lint import Finding

RULES = {
    "T-001": "code block does not run",
    "T-002": "code-completion solution does not run or prints something else",
    "T-003": "code-completion has a second valid arrangement or a harmless trap",
    "T-004": "judge two-test rule failed",
    "T-005": "web preview not self-contained / too big / no viewport",
}
PY_LANGS = {"python-editor", "python"}
TIMEOUT = 10
MAX_PERMUTATIONS = 400


def run_python(src: str, stdin: str = "") -> tuple[bool, str, str]:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    try:
        p = subprocess.run([sys.executable, "-I", "-X", "utf8", "-W", "error", "-c", src], input=stdin,
                           capture_output=True, text=True, encoding="utf-8", timeout=TIMEOUT, env=env)
    except subprocess.TimeoutExpired:
        return False, "", "timeout"
    return p.returncode == 0, p.stdout, p.stderr


def fill(code: str, values) -> str:
    it = iter(values)
    return BLANK_RE.sub(lambda m: next(it), code)


def _stdin_for(body: str, start_line: int) -> str | None:
    """Optional `<!-- stdin: a | b -->` comment on the line before a block."""
    lines = body.splitlines()
    if start_line >= 2:
        m = re.match(r"\s*<!--\s*stdin:\s*(.*?)\s*-->", lines[start_line - 2])
        if m:
            return "\n".join(x.strip() for x in m.group(1).split("|")) + "\n"
    return None


def test_code_blocks(lessons, findings):
    for lesson in lessons:
        for sid, sf in lesson.steps.items():
            for lang, code, start in code_blocks(sf.body):
                if lang not in PY_LANGS or not code.strip():
                    continue
                stdin = _stdin_for(sf.body, start)
                if "input(" in code and stdin is None:
                    findings.append(Finding("T-001", "warning", f"{sf.path.as_posix()}:{start}",
                                            "uses input(); add <!-- stdin: … --> above the block to test it"))
                    continue
                ok, _, err = run_python(code, stdin or "")
                if not ok:
                    findings.append(Finding("T-001", "error", f"{sf.path.as_posix()}:{start}",
                                            (err.strip().splitlines() or ["failed"])[-1][:200]))


def check_cc(c: dict) -> list[str]:
    """Problems of one code-completion component (empty list = OK)."""
    codes = c.get("codes") or {}
    code = "\n".join(str(v) for v in codes.values())
    blanks = BLANK_RE.findall(code)
    traps = [str(t) for t in (c.get("extra_buttons") or [])]
    if not blanks:
        return []
    problems = []
    if c.get("cc_type") == "python":
        ok, ref, err = run_python(fill(code, blanks))
        if not ok:
            return [f"solution does not run: {(err.strip().splitlines() or ['?'])[-1][:160]}"]
        exp = c.get("expected_output")
        if isinstance(exp, str) and exp.strip() and exp.strip() != "TODO" and ref.rstrip() != exp.rstrip():
            problems.append(f"solution prints {ref.rstrip()!r}, expected_output is {exp.rstrip()!r}")
        same = lambda alt: (lambda r: r[0] and r[1] == ref)(run_python(fill(code, alt)))  # noqa: E731
    else:  # web: compare the produced source text
        ref = fill(code, blanks)
        same = lambda alt: fill(code, alt) == ref  # noqa: E731
    pool = blanks + traps
    seen, tried = set(), 0
    for combo in itertools.permutations(pool, len(blanks)):
        if combo in seen or list(combo) == blanks:
            continue
        seen.add(combo)
        tried += 1
        if tried > MAX_PERMUTATIONS:
            problems.append(f"stopped after {MAX_PERMUTATIONS} arrangements; too many blanks/buttons")
            break
        if same(list(combo)):
            problems.append(f"another arrangement gives the same result: {list(combo)}")
            break
    for t in traps:  # every trap must matter in at least one position
        if all(same(blanks[:i] + [t] + blanks[i + 1:]) for i in range(len(blanks))):
            problems.append(f"trap {t!r} changes nothing")
    return problems


def test_cc(lessons, findings):
    for lesson in lessons:
        for slug, c in lesson.components.items():
            if c.get("type") != "code_completion" or c.get("_error"):
                continue
            where = Path(c["_path"]).as_posix()
            for p in check_cc(c):
                rule = "T-002" if p.startswith(("solution", "stopped")) else "T-003"
                findings.append(Finding(rule, "error", where, p))


def _run_tests(folder: Path) -> bool:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    p = subprocess.run([sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "test", "-t", "."],
                       cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=120, env=env)
    return p.returncode == 0


def test_judges(ws: Path, findings):
    root = ws / "judges"
    for j in sorted(p for p in root.iterdir() if p.is_dir()) if root.is_dir() else []:
        need = [j / "solution.py", j / "main.py", j / "test"]
        if not all(x.exists() for x in need):
            findings.append(Finding("T-004", "warning", j.as_posix(), "needs solution.py, main.py (starter) and test/"))
            continue
        with tempfile.TemporaryDirectory() as tmp:
            sol = Path(tmp) / "sol"
            shutil.copytree(j, sol)
            shutil.copy(j / "solution.py", sol / "main.py")
            if not _run_tests(sol):
                findings.append(Finding("T-004", "error", j.as_posix(), "reference solution fails its own tests"))
            start = Path(tmp) / "start"
            shutil.copytree(j, start)
            if _run_tests(start):
                findings.append(Finding("T-004", "error", j.as_posix(), "the unsolved starter already passes"))


def test_web_previews(ws: Path, findings, budget_kb: int = 300):
    root = ws / "web-previews"
    # folders starting with "_" (e.g. _specs, the JSON specs of `jcs wp build`) are not previews
    for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("_")) if root.is_dir() else []:
        f = d / "index.html"
        if not f.is_file():
            findings.append(Finding("T-005", "error", d.as_posix(), "index.html missing"))
            continue
        html = f.read_text(encoding="utf-8", errors="replace")
        where = f.as_posix()
        if re.search(r"""(src|href)\s*=\s*["']https?://""", html, re.I) or "@import url(http" in html:
            findings.append(Finding("T-005", "error", where, "loads an external resource; inline it (offline, downloadable)"))
        if 'name="viewport"' not in html:
            findings.append(Finding("T-005", "error", where, 'add <meta name="viewport" content="width=device-width, initial-scale=1">'))
        size = f.stat().st_size // 1024
        if size > budget_kb:
            findings.append(Finding("T-005", "warning", where, f"{size} KB > {budget_kb} KB"))
        if re.search(r"<audio[^>]*autoplay|\.play\(\)\s*;?\s*(//.*)?$", html, re.M) and "click" not in html:
            findings.append(Finding("T-005", "warning", where, "audio must start only from a button (R23)"))


def test_workspace(ws: Path, only: str | None = None) -> list[Finding]:
    findings: list[Finding] = []
    lessons = load_lessons(ws, only)
    test_code_blocks(lessons, findings)
    test_cc(lessons, findings)
    if only is None:
        test_judges(ws, findings)
        test_web_previews(ws, findings)
    return findings
