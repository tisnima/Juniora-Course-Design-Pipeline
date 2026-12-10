"""Course workspace: layout, .jcs/state.json state machine, and the 3 human gates."""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import time
from pathlib import Path

from . import paths

STAGES_NEW = ["intake", "spec", "product-fit", "blueprint", "pilot", "production",
              "review", "course-qa", "sync-plan", "apply-verify", "retro"]
STAGES_REVISE = ["intake", "export", "audit", "change-spec", "spec", "product-fit", "blueprint",
                 "pilot", "production", "review", "course-qa", "sync-plan", "apply-verify", "retro"]

# gate name -> stage where it is decided. Three gates (0.12): the course plan (spec + blueprint
# on one page), the sample (pilot) lessons, and publishing.
GATES = {"plan": "blueprint", "pilot": "pilot", "publish": "sync-plan"}
# other names the human may use for a gate (old gate names and Persian words)
GATE_ALIASES = {"spec": "plan", "blueprint": "plan", "طرح": "plan", "plan": "plan",
                "نمونه": "pilot", "pilot": "pilot", "انتشار": "publish", "publish": "publish"}
GATE_FA = {"plan": "طرح دوره", "pilot": "درس نمونه", "publish": "انتشار"}
# gates the human may approve with an ordinary chat reply (they can be reopened later);
# publishing writes to the live site, so it needs the explicit command
CHAT_APPROVABLE = {"plan", "pilot"}
# what the human reviews at each gate
GATE_DELIVERABLE = {"plan": "blueprint.md", "pilot": "reports/qa-pilot.md",
                    "publish": "reports/sync-plan.md"}
# stage -> gate that must be approved before entering it
REQUIRES = {"pilot": "plan", "production": "pilot", "apply-verify": "publish"}
# files a gate's decision feeds into (re-checked after the gate is reopened)
BUILT_AFTER = {"plan": ["spec.md", "blueprint.yaml", "blueprint.md"],
               "pilot": ["content", "reports/qa-pilot.md"], "publish": ["reports/sync-plan.md"]}


def gate_name(name: str) -> str:
    """Canonical gate key for a name the human typed (plan/pilot/publish, old names, Persian)."""
    key = GATE_ALIASES.get((name or "").strip().lower())
    if key is None:
        raise StateError(f"Unknown gate '{name}'. Gates: plan (طرح), pilot (نمونه), publish (انتشار)")
    return key


class StateError(RuntimeError):
    pass


# ---- production order (how pilot/production lessons are built) -------------------------
# A phase is `text`, `media` (SVGs, image briefs, web previews not listed on their own),
# `components` (every component type not listed on its own), or one component type.
COMPONENT_PHASES = ("multi_choice", "code_completion", "completion", "interactive", "chatbot",
                    "web_preview", "dataset", "blockpy", "problem", "form")
PHASES = ("text", "components", "media") + COMPONENT_PHASES
DEFAULT_PRODUCTION = {"by": "lesson", "order": ["text", ["components", "media"]]}
PHASE_FA = {"text": "متن", "components": "کامپوننت‌ها", "media": "رسانه", "web_preview": "web-preview",
            "multi_choice": "چندگزینه‌ای", "code_completion": "تکمیل کد", "completion": "جای خالی",
            "interactive": "تعاملی", "chatbot": "چت‌بات", "dataset": "دیتاست", "blockpy": "بلاک‌پای",
            "problem": "مسئله", "form": "فرم"}


def parse_order(text: str) -> list:
    """«web_preview, text, components+media» → ['web_preview', 'text', ['components', 'media']].
    Comma = then; plus = at the same time. `text` is required; `components` and `media` are
    added at the end when missing, so nothing is left unbuilt."""
    order, seen = [], []
    for part in [p.strip() for p in text.split(",") if p.strip()]:
        group = [g.strip() for g in part.split("+") if g.strip()]
        for g in group:
            if g not in PHASES:
                raise StateError(f"Unknown phase '{g}'. Phases: {', '.join(PHASES)}")
            if g in seen:
                raise StateError(f"Phase '{g}' appears twice.")
            seen.append(g)
        order.append(group[0] if len(group) == 1 else group)
    if "text" not in seen:
        raise StateError("The order must include 'text'.")
    for must in ("components", "media"):
        if must not in seen:
            order.append(must)
    return order


def production_text(prod: dict) -> str:
    by = "درس‌نامه به درس‌نامه" if prod.get("by") == "lesson" else "مرحله به مرحله برای کل دوره"
    steps = [" + ".join(PHASE_FA.get(x, x) for x in p) if isinstance(p, list) else PHASE_FA.get(p, p)
             for p in prod.get("order", [])]
    default = "" if prod == DEFAULT_PRODUCTION else " (غیرپیش‌فرض)"
    return f"{by}: " + " → ".join(steps) + default


def set_production(ws: Path, by: str | None = None, order: str | None = None, reset: bool = False) -> dict:
    state = load_state(ws)
    prod = dict(DEFAULT_PRODUCTION) if reset else dict(state.get("production") or DEFAULT_PRODUCTION)
    if by is not None:
        if by not in ("lesson", "phase"):
            raise StateError("--by is 'lesson' (lesson by lesson) or 'phase' (each phase for the whole course)")
        prod["by"] = by
    if order is not None:
        prod["order"] = parse_order(order)
    state["production"] = prod
    state["history"].append({"at": _now(), "event": "production", "production": prod})
    save_state(ws, state)
    return state


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def _state_path(ws: Path) -> Path:
    return ws / ".jcs" / "state.json"


def stages_for(mode: str) -> list[str]:
    return STAGES_REVISE if mode == "revise" else STAGES_NEW


def new_state(mode: str, title: str, course_id: int | None) -> dict:
    return {
        "schema": 1,
        "mode": mode,
        "title": title,
        "course_id": course_id,
        "stage": "intake",
        "gates": {g: {"approved": False, "at": None, "note": ""} for g in GATES},
        "history": [{"at": _now(), "event": "init", "stage": "intake"}],
    }


def load_state(ws: Path) -> dict:
    state = json.loads(_state_path(ws).read_text(encoding="utf-8"))
    old = dict(state.get("gates", {}))
    # before 0.12 there were four gates: `spec` and `blueprint` are now the one `plan` gate,
    # decided where `blueprint` was
    if "plan" not in old and "blueprint" in old:
        old["plan"] = old["blueprint"]
    state["gates"] = {g: old.get(g, {"approved": False, "at": None, "note": ""}) for g in GATES}
    return state


def save_state(ws: Path, state: dict) -> None:
    _state_path(ws).write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def find_or_die(start: Path) -> Path:
    ws = paths.find_workspace(start)
    if ws is None:
        raise StateError(f"No course workspace (.jcs/state.json) at or above {start.resolve()}")
    return ws


def set_stage(ws: Path, stage: str) -> dict:
    state = load_state(ws)
    order = stages_for(state["mode"])
    if stage not in order:
        raise StateError(f"Unknown stage '{stage}' for mode {state['mode']}. Stages: {', '.join(order)}")
    cur = order.index(state["stage"])
    nxt = order.index(stage)
    # every gate between here and the target must be approved
    for s in order[cur + 1: nxt + 1]:
        gate = REQUIRES.get(s)
        if gate and not state["gates"][gate]["approved"]:
            raise StateError(f"Cannot enter '{s}': gate '{gate}' ({GATE_FA[gate]}) is not approved.")
    state["stage"] = stage
    state["history"].append({"at": _now(), "event": "stage", "stage": stage})
    save_state(ws, state)
    return state


def approve_gate(ws: Path, gate: str, note: str = "", via: str = "command") -> dict:
    """Approve a gate. `via` is how the human said it: `command` (/jcs:approve) or `chat`
    (an ordinary reply, allowed only for CHAT_APPROVABLE gates)."""
    gate = gate_name(gate)
    if via == "chat" and gate not in CHAT_APPROVABLE:
        raise StateError(f"Gate '{gate}' writes to the live site; the human approves it only with "
                         f"/jcs:approve {gate}.")
    state = load_state(ws)
    if state["stage"] != GATES[gate]:
        raise StateError(f"Gate '{gate}' is decided at stage '{GATES[gate]}', but the course is at "
                         f"'{state['stage']}'.")
    if gate in stale_gates(ws, state):
        raise StateError(f"{GATE_DELIVERABLE[gate]} is older than the reopen of gate '{gate}'; "
                         "update it to the new decision before approving.")
    state["gates"][gate] = {"approved": True, "at": _now(), "note": note, "via": via}
    state["history"].append({"at": _now(), "event": "approve", "gate": gate, "note": note, "via": via})
    save_state(ws, state)
    how = "با دستور" if via == "command" else "در گفت‌وگو"
    with (ws / ".jcs" / "decisions.md").open("a", encoding="utf-8") as f:
        f.write(f"\n## {_now()} گیت «{GATE_FA[gate]}» تأیید شد ({how})\n\n{note or '(بدون یادداشت)'}\n")
    return state


def reopen_gate(ws: Path, gate: str, reason: str) -> tuple[dict, list[str]]:
    """Go back to a gate's stage: revoke it and every later gate, mark what was built on it stale.

    Nothing is deleted. A revoked gate's deliverable counts as stale until its file is written
    again after this moment (see stale_gates); approve_gate refuses a stale deliverable.
    Returns (state, existing files that were built on the old decision).
    """
    gate = gate_name(gate)
    if not reason.strip():
        raise StateError("Give a reason for reopening (it goes into decisions.md).")
    state = load_state(ws)
    order = stages_for(state["mode"])
    target = GATES[gate]
    cur, at = order.index(state["stage"]), order.index(target)
    if cur < at:
        raise StateError(f"The course is at '{state['stage']}', before gate '{gate}'; nothing to reopen.")
    if cur == at and not state["gates"][gate]["approved"]:
        raise StateError(f"Gate '{gate}' is already open (the course is waiting at it).")
    names = list(GATES)
    revoked = names[names.index(gate):]
    ts, now = time.time(), _now()
    for g in revoked:
        state["gates"][g] = {"approved": False, "at": None, "note": "",
                             "reopened_at": now, "reopened_ts": ts, "reopen_reason": reason}
    state["stage"] = target
    state["history"].append({"at": now, "event": "reopen", "gate": gate, "reason": reason,
                             "revoked": revoked})
    save_state(ws, state)
    built_on = [p for g in revoked for p in BUILT_AFTER[g] if (ws / p).exists()]
    with (ws / ".jcs" / "decisions.md").open("a", encoding="utf-8") as f:
        f.write(f"\n## {now} گیت «{GATE_FA[gate]}» دوباره باز شد\n\n{reason}\n\n"
                f"لغوشده: {'، '.join(GATE_FA[g] for g in revoked)}. ساخته‌شده روی تصمیم قبلی: "
                f"{'، '.join(built_on) or 'هنوز هیچ'}.\n")
    return state, built_on


def stale_gates(ws: Path, state: dict | None = None) -> list[str]:
    """Reopened gates whose deliverable exists but was last written before the reopen."""
    state = state or load_state(ws)
    out = []
    for g, v in state["gates"].items():
        ts = v.get("reopened_ts")
        f = ws / GATE_DELIVERABLE[g]
        if ts and not v["approved"] and f.exists() and f.stat().st_mtime < ts:
            out.append(g)
    return out


NEXT = {
    "intake": ("agent", "Decide the mode, then fill spec.yaml (stage spec)."),
    "export": ("agent", "Export the live course (subagent exporter: export next → reads → export build)."),
    "audit": ("agent", "Analyst pulls Metabase cards, then `report audit` writes reports/audit.md."),
    "change-spec": ("agent", "Write the revise block of spec.yaml from the audit."),
    "spec": ("agent", "Write spec.yaml until spec lint is clean, then go on to the blueprint."),
    "product-fit": ("agent", "Place the course in its track: overlaps, prerequisites (blueprint.fit)."),
    "blueprint": ("human", "Plan gate: read blueprint.md (spec + plan on one page) and answer its questions."),
    "pilot": ("human", "Sample gate: open reports/preview/index.html and read reports/qa-pilot.md."),
    "production": ("agent", "Write every remaining lesson in parallel."),
    "review": ("agent", "Run critics on every lesson; fix until thresholds pass."),
    "course-qa": ("agent", "Run jcs lint + jcs test on the whole course."),
    "sync-plan": ("human", "Publish gate: review reports/sync-plan.md, then /jcs:approve publish."),
    "apply-verify": ("agent", "Write to the site in order, verify, then list manual panel steps."),
    "retro": ("agent", "After launch: /jcs:analyze, then /jcs:retro."),
}


def status_text(ws: Path) -> str:
    st = load_state(ws)
    order = stages_for(st["mode"])
    who, what = NEXT.get(st["stage"], ("agent", ""))
    gate = next((g for g, s in GATES.items() if s == st["stage"]), None)
    stale = stale_gates(ws, st)
    if gate and st["gates"][gate]["approved"]:
        who, what = "agent", f"Gate {gate} approved; move to the next stage."
    elif gate and not (ws / GATE_DELIVERABLE[gate]).exists():
        who, what = "agent", f"Prepare {GATE_DELIVERABLE[gate]} for gate {gate}."
    elif gate in stale:
        reason = st["gates"][gate].get("reopen_reason", "")
        who, what = "agent", (f"Gate {gate} was reopened ({reason}); update {GATE_DELIVERABLE[gate]} "
                              "with the smallest change, then ask for approval again.")
    lines = [f"Course: {st.get('title') or ws.name}  ({st['mode']})",
             f"Folder: {ws}",
             "Stages: " + " → ".join(f"[{s}]" if s == st["stage"] else s for s in order),
             "Gates:  " + ", ".join(
                 f"{g} ({GATE_FA[g]}) {'✔' if v['approved'] else ('↺' if v.get('reopened_at') else '…')}"
                 for g, v in st["gates"].items())]
    if stale:
        lines.append("Stale:  " + ", ".join(GATE_DELIVERABLE[g] for g in stale)
                     + " (written before the reopen)")
    lines.append("Order:  " + production_text(st.get("production") or DEFAULT_PRODUCTION))
    lines.append(f"Waiting on: {who.upper()}: {what}")
    return "\n".join(lines)


def _render_spec_template(mode: str, title: str, course_id: int | None) -> str:
    text = (paths.TEMPLATES / "spec.yaml").read_text(encoding="utf-8")
    text = re.sub(r"(?m)^(  mode: )\S+", rf"\g<1>{mode}", text, count=1)
    if title:
        safe = title.replace('"', "'")
        text = re.sub(r'(?m)^(  title: )"[^"\n]*"', lambda m: f'{m.group(1)}"{safe}"', text, count=1)
    if course_id is not None:
        text = re.sub(r"(?m)^(  course_id: )\S+", rf"\g<1>{course_id}", text, count=1)
    return text


def init_workspace(path: Path, mode: str = "new", title: str = "",
                   course_id: int | None = None, git: bool = True) -> Path:
    ws = path.resolve()
    if (ws / ".jcs" / "state.json").exists():
        raise StateError(f"{ws} is already a course workspace")
    from . import inputs
    for d in (".jcs", "inputs", "content", "web-previews", "judges", "assets", "reports"):
        (ws / d).mkdir(parents=True, exist_ok=True)
    guide = ws / "inputs" / inputs.GUIDE
    if not guide.exists():
        guide.write_bytes((inputs.TEMPLATE_DIR / inputs.GUIDE).read_bytes())
    save_state(ws, new_state(mode, title, course_id))
    (ws / ".jcs" / "ledger.json").write_text('{\n  "records": []\n}\n', encoding="utf-8")
    (ws / ".jcs" / "decisions.md").write_text(
        f"# تصمیم‌ها: {title or ws.name}\n\nقاعده‌ها و تصمیم‌های همین دوره. هر خط یه جملهٔ فارسی ساده: "
        "چی تصمیم گرفته شد و چرا. این‌ها بر پیش‌فرض‌های skillها مقدمن.\n", encoding="utf-8")
    spec = ws / "spec.yaml"
    if not spec.exists():
        spec.write_text(_render_spec_template(mode, title, course_id), encoding="utf-8")
    (ws / ".gitignore").write_text(
        ".jcs/cache/\n__pycache__/\n*.zip\n"
        "# the phone preview is rebuilt by `jcs preview`; it may hold copies of licensed fonts\n"
        "reports/preview/\n"
        "# heavy files the human handed over stay on disk, not in git\n"
        + "\n".join(inputs.gitignore_lines()) + "\n", encoding="utf-8")
    if git and not (ws / ".git").exists():
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=ws, check=False)
    return ws
