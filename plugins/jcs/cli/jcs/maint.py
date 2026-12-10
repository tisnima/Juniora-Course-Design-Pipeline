"""Plugin maintenance without a token: MCP change detection, retro statistics, critic
calibration with planted errors.

  mcp diff --from tools.json      tools.json = {name: {description, inputSchema}} written by the
                                  agent from its live tool list; → added/removed/changed + impact
  mcp accept --from tools.json    store it as knowledge/mcp-tools.snapshot.json (after the human OK)
  mcp resources --dir DIR         compare saved resource files with knowledge/mcp-resources/
  retro stats                     review/gate statistics of a course → reports/retro-stats.md
  calibrate plant <lesson>        copy the workspace and plant known errors in one lesson
  calibrate score <run>           recall of the critics on the planted errors
"""
from __future__ import annotations

import datetime as dt
import json
import random
import re
import shutil
from collections import Counter
from pathlib import Path

import yaml

from . import paths
from .snapshots import diff_tools

SEARCH_DIRS = ("skills", "agents", "commands", "hooks", "cli/jcs", "knowledge")


# ------------------------------------------------------------------------------- MCP
def _tools_from(file: Path) -> dict:
    data = json.loads(file.read_text(encoding="utf-8"))
    tools = data.get("tools", data)
    if isinstance(tools, list):                                    # [{name, description, inputSchema}]
        tools = {t["name"]: t for t in tools}
    norm = {}
    for name, t in tools.items():
        short = name.split("__")[-1]
        norm[short] = {"description": (t or {}).get("description"),
                       "inputSchema": (t or {}).get("inputSchema") or (t or {}).get("parameters")}
    return norm


def impact(names: list[str]) -> dict[str, list[str]]:
    """Plugin files that mention each tool name."""
    out: dict[str, list[str]] = {}
    for d in SEARCH_DIRS:
        for f in (paths.PLUGIN_ROOT / d).rglob("*"):
            if not f.is_file() or f.suffix not in (".md", ".py", ".yaml", ".json") or "mcp-resources" in f.parts \
                    or f.name == "mcp-tools.snapshot.json":
                continue
            text = f.read_text(encoding="utf-8", errors="replace")
            for n in names:
                if n in text:
                    out.setdefault(n, []).append(f.relative_to(paths.PLUGIN_ROOT).as_posix())
    return out


def mcp_diff_file(file: Path) -> dict:
    snap = json.loads(paths.MCP_TOOLS_SNAPSHOT.read_text(encoding="utf-8"))
    old, new = snap["tools"], _tools_from(file)
    # tools whose schema was never captured compare by name only
    old_cmp = {k: v for k, v in old.items()}
    for k, v in new.items():
        if k in old_cmp and not (old_cmp[k] or {}).get("inputSchema"):
            old_cmp[k] = v
    diff = diff_tools(old_cmp, new)
    diff["impact"] = impact(diff["removed"] + [c["tool"] for c in diff["changed"]])
    diff["snapshot_taken_at"] = snap.get("taken_at")
    return diff


def mcp_accept(file: Path) -> int:
    snap = json.loads(paths.MCP_TOOLS_SNAPSHOT.read_text(encoding="utf-8"))
    snap["tools"] = _tools_from(file)
    snap["taken_at"] = dt.date.today().isoformat()
    snap["schemas_captured"] = all(v.get("inputSchema") for v in snap["tools"].values())
    paths.MCP_TOOLS_SNAPSHOT.write_text(json.dumps(snap, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(snap["tools"])


def resources_diff(folder: Path) -> dict:
    old = {p.name: p.read_text(encoding="utf-8") for p in paths.MCP_RESOURCES_DIR.glob("*.md")}
    new = {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.md")}
    changed = []
    for n in sorted(set(old) & set(new)):
        if old[n].strip() != new[n].strip():
            o, w = set(old[n].splitlines()), set(new[n].splitlines())
            changed.append({"file": n, "lines_added": len(w - o), "lines_removed": len(o - w)})
    return {"added": sorted(set(new) - set(old)), "removed": sorted(set(old) - set(new)), "changed": changed}


# ------------------------------------------------------------------------------- retro
def retro_stats(ws: Path) -> Path:
    checklist, severity, critics, verdict_rounds = Counter(), Counter(), Counter(), []
    rejected, dismissed = 0, 0
    reviews = ws / "reviews"
    for lesson_dir in sorted(reviews.iterdir()) if reviews.exists() else []:
        rounds = sorted(int(p.name[1:]) for p in lesson_dir.iterdir() if p.is_dir() and p.name[1:].isdigit())
        if rounds:
            verdict_rounds.append(rounds[-1])
        for r in rounds:
            d = lesson_dir / f"r{r}"
            for f in d.glob("*.yaml"):
                data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
                if f.stem == "responses":
                    rejected += sum(x.get("action") == "rejected" for x in data.get("responses") or [])
                elif f.stem == "arbiter":
                    dismissed += sum(x.get("ruling") == "dismiss" for x in data.get("rulings") or [])
                else:
                    for it in data.get("issues") or []:
                        checklist[it.get("checklist")] += 1
                        severity[it.get("severity")] += 1
                        critics[data.get("critic") or f.stem] += 1
    st = json.loads((ws / ".jcs" / "state.json").read_text(encoding="utf-8"))
    reopens = [h for h in st.get("history", []) if h.get("event") == "reopen"]
    notes = [h for h in st.get("history", []) if h.get("event") == "approve" and h.get("note")]
    dec = (ws / ".jcs" / "decisions.md")
    course_rules = [ln for ln in dec.read_text(encoding="utf-8").splitlines() if re.match(r"^- \d{4}-\d{2}-\d{2} ", ln)] \
        if dec.exists() else []
    out = ["# آمار retro", "",
           f"- درس‌نامه‌های ریویوشده: {len(verdict_rounds)} · میانگین دور: "
           f"{(sum(verdict_rounds) / len(verdict_rounds)):.1f}" if verdict_rounds else "- هنوز ریویویی نیست",
           f"- issueها: {sum(checklist.values())} ({', '.join(f'{k}: {v}' for k, v in severity.most_common())})",
           f"- ردشده توسط نویسنده: {rejected} · ردشده توسط داور (dismiss): {dismissed}",
           f"- بازکردن گیت: {len(reopens)} · یادداشت در تأیید گیت: {len(notes)} · قاعده‌های این دوره در decisions.md: {len(course_rules)}",
           "", "## پرتکرارترین آیتم‌های چک‌لیست", ""]
    out += [f"- `{k}`: {v}" for k, v in checklist.most_common(10)] or ["- -"]
    out += ["", "## issue به تفکیک منتقد", ""] + ([f"- {k}: {v}" for k, v in critics.most_common()] or ["- -"])
    out += ["", "## دلیل بازکردن گیت‌ها", ""] + ([f"- {h.get('gate')}: {h.get('reason')}" for h in reopens] or ["- -"])
    from . import problems
    unfiled = problems.entries(ws, only_unfiled=True)
    out += ["", "## مشکل‌های پلاگین که هنوز issue ندارن", ""]
    out += [f"- #{i['id']} ({i['component']}): {i['what'].splitlines()[0]}" for i in unfiled] or ["- -"]
    if unfiled:
        out += ["", "برای هرکدوم `/jcs:report-problem` رو بزن تا پیش‌نویس issue رو ببینی."]
    out += ["", "آیتمی که در چند درس‌نامه تکرار شده، نامزد یه قاعدهٔ lint یا house rule است."]
    p = ws / "reports" / "retro-stats.md"
    p.parent.mkdir(exist_ok=True)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return p


# ------------------------------------------------------------------------------- calibration
ADMIN = "در این بخش اهداف آموزشی زیر را دنبال خواهیم کرد: آشنایی با مفاهیم، یادگیری اصول و انجام تمرین."
FORMAL = "شایسته است که اکنون با دقت فراوان به بررسی این موضوع بپردازیم."
FALSE_FACT = "زبان پایتون اولین بار در سال ۲۰۱۵ منتشر شد و فقط روی ویندوز اجرا می‌شه."
LONG = ("این بخش خیلی مهمه و باید همهٔ جزئیاتش رو با دقت بخونی چون بعداً لازمت می‌شه و اگه الان خوب "
        "یاد نگیری بعداً گیر می‌کنی و مجبوری برگردی و دوباره همهٔ این توضیح‌ها رو از اول بخونی تا بفهمی "
        "چی به چیه و چرا این‌طوری کار می‌کنه و چه فرقی با روش‌های دیگه داره که شاید قبلاً دیده باشی یا نه.")
UNTAUGHT_Q = "خروجی `zip([1, 2], [3, 4])` بعد از تبدیل به لیست چیه؟"


def _steps(lesson_dir: Path) -> list[Path]:
    return sorted(lesson_dir.glob("s*-*.md"))


def _insert_after_front(path: Path, text: str) -> int:
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    if lines and lines[0] == "---":
        i = lines.index("---", 1) + 1
    while i < len(lines) and lines[i].startswith("#"):
        i += 1
    lines[i:i] = ["", text, ""]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return i + 2


def plant(ws: Path, lesson_key: str, seed: int = 1) -> Path:
    rng = random.Random(seed)
    run = ws / ".jcs" / "calibration" / f"{lesson_key.replace('/', '-')}-{seed}"
    if run.exists():
        shutil.rmtree(run)
    ignore = shutil.ignore_patterns(".git", "reviews", "calibration", "raw", "remote")
    shutil.copytree(ws, run, ignore=ignore)
    d = run / "content" / lesson_key
    if not d.is_dir():
        raise ValueError(f"{lesson_key}: no such lesson")
    steps = _steps(d)
    text_steps = [s for s in steps if "%" not in s.read_text(encoding="utf-8")] or steps
    key = []

    def add(critic, checklist, path: Path, line, desc):
        key.append({"id": f"P{len(key) + 1}", "critic": critic, "checklist": checklist,
                    "file": path.relative_to(run).as_posix(), "line": line, "desc": desc})

    s = rng.choice(text_steps)
    add("engagement", "ENG-04", s, _insert_after_front(s, ADMIN), "admin/goal text at a step start")
    s = rng.choice(text_steps)
    add("language", "LANG-01", s, _insert_after_front(s, FORMAL), "written, formal register")
    s = rng.choice(text_steps)
    add("accuracy", "ACC-01", s, _insert_after_front(s, FALSE_FACT), "false fact")
    s = rng.choice(text_steps)
    add("learner", "SIM-01", s, _insert_after_front(s, LONG), "wall of text a child would skip")
    comps = {p.stem: (p, yaml.safe_load(p.read_text(encoding="utf-8"))) for p in sorted((d / "components").glob("*.yaml"))}
    mcqs = [(p, c) for p, c in comps.values() if c.get("type") == "multi_choice"]
    if mcqs:
        p, c = mcqs[0]
        c["title"] = UNTAUGHT_Q
        p.write_text(yaml.safe_dump(c, allow_unicode=True, sort_keys=False), encoding="utf-8")
        add("pedagogy", "PED-01", p, None, "question about something never taught")
    if len(mcqs) > 1 or (mcqs and len(mcqs[0][1].get("choices") or []) < 4):
        p, c = mcqs[-1]
        right = (c.get("correct") or [0])[0]
        c["choices"] = list(c["choices"]) + [str(c["choices"][right]).replace("«", "").replace("»", "") + " "]
        p.write_text(yaml.safe_dump(c, allow_unicode=True, sort_keys=False), encoding="utf-8")
        add("question-breaker", "QB-01", p, None, "a second choice that is also correct")
    for p, c in comps.values():
        if c.get("type") == "completion" and c.get("answers"):
            c["answers"][0]["regex"] = r"^2$"
            p.write_text(yaml.safe_dump(c, allow_unicode=True, sort_keys=False), encoding="utf-8")
            add("question-breaker", "QB-04", p, None, "regex rejects Persian digits and spaces")
            break
    for p, c in comps.values():
        if c.get("type") == "code_completion":
            blanks = re.findall(r"\[\[(.*?)\]\]", json.dumps(c.get("codes"), ensure_ascii=False))
            if blanks:
                c["extra_buttons"] = [blanks[0] + " "]
                p.write_text(yaml.safe_dump(c, allow_unicode=True, sort_keys=False), encoding="utf-8")
                add("cc-breaker", "CCB-03", p, None, "trap button that is also a correct answer")
            break
    (run / "calibration-key.json").write_text(json.dumps({"lesson": lesson_key, "seed": seed, "planted": key},
                                                         ensure_ascii=False, indent=1), encoding="utf-8")
    return run


def score(run: Path) -> tuple[dict, Path]:
    key = json.loads((run / "calibration-key.json").read_text(encoding="utf-8"))
    lesson = key["lesson"]
    issues = []
    for f in (run / "reviews" / lesson.replace("/", "-")).glob("r1/*.yaml"):
        if f.stem in ("responses", "arbiter"):
            continue
        data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        for it in data.get("issues") or []:
            issues.append({**it, "critic": data.get("critic") or f.stem})

    def hit(plant, it):
        # the critic that owns the planted error must find it (same critic or same checklist family)
        family = str(plant["checklist"]).split("-")[0]
        if it["critic"] != plant["critic"] and not str(it.get("checklist", "")).startswith(family + "-"):
            return False
        where = str(it.get("where", ""))
        fname = plant["file"].split("/")[-1]
        if fname not in where and Path(fname).stem not in where:
            return False
        if plant["line"] is None:
            return True
        m = re.search(r":(\d+)", where)
        return not m or abs(int(m.group(1)) - plant["line"]) <= 3

    per_critic: dict[str, list[int]] = {}
    found = []
    for p in key["planted"]:
        ok = any(hit(p, it) for it in issues)
        per_critic.setdefault(p["critic"], []).append(int(ok))
        found.append({**p, "found": ok})
    recall = {c: round(sum(v) / len(v), 2) for c, v in per_critic.items()}
    total = round(sum(f["found"] for f in found) / len(found), 2) if found else None
    out = ["# کالیبره کردن منتقدها", "", f"- درس‌نامه: `{lesson}` · خطای کاشته‌شده: {len(found)} · recall کل: {total}", "",
           "| منتقد | recall | وضعیت |", "|---|---|---|"]
    out += [f"| {c} | {r} | {'✅' if r >= 0.8 else '⚠️ دستور یا چک‌لیستش رو تیزتر کن'} |" for c, r in sorted(recall.items())]
    out += ["", "## جزئیات", ""] + [f"- {'✅' if f['found'] else '❌'} {f['id']} `{f['checklist']}` {f['file']}"
                                     f"{':' + str(f['line']) if f['line'] else ''}: {f['desc']}" for f in found]
    p = run / "calibration-report.md"
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return {"recall": recall, "total": total, "planted": found}, p
