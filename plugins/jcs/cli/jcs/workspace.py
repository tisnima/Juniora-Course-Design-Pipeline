"""Course workspace: layout, .jcs/state.json state machine, and the 3 human gates."""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
from pathlib import Path

from . import paths

STAGES_NEW = ["intake", "spec", "product-fit", "blueprint", "pilot", "production",
              "review", "course-qa", "sync-plan", "apply-verify", "retro"]
STAGES_REVISE = ["intake", "export", "audit", "change-spec", "spec", "product-fit", "blueprint",
                 "pilot", "production", "review", "course-qa", "sync-plan", "apply-verify", "retro"]

# gate name -> stage where it is decided
GATES = {"blueprint": "blueprint", "pilot": "pilot", "publish": "sync-plan"}
# stage -> gate that must be approved before entering it
REQUIRES = {"pilot": "blueprint", "production": "pilot", "apply-verify": "publish"}


class StateError(RuntimeError):
    pass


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
    return json.loads(_state_path(ws).read_text(encoding="utf-8"))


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
            raise StateError(f"Cannot enter '{s}': gate '{gate}' is not approved (/jcs:approve {gate}).")
    state["stage"] = stage
    state["history"].append({"at": _now(), "event": "stage", "stage": stage})
    save_state(ws, state)
    return state


def approve_gate(ws: Path, gate: str, note: str = "") -> dict:
    if gate not in GATES:
        raise StateError(f"Unknown gate '{gate}'. Gates: {', '.join(GATES)}")
    state = load_state(ws)
    if state["stage"] != GATES[gate]:
        raise StateError(f"Gate '{gate}' is decided at stage '{GATES[gate]}', but the course is at "
                         f"'{state['stage']}'.")
    state["gates"][gate] = {"approved": True, "at": _now(), "note": note}
    state["history"].append({"at": _now(), "event": "approve", "gate": gate, "note": note})
    save_state(ws, state)
    with (ws / ".jcs" / "decisions.md").open("a", encoding="utf-8") as f:
        f.write(f"\n## {_now()} gate `{gate}` approved\n\n{note or '(no note)'}\n")
    return state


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
    for d in (".jcs", "content", "web-previews", "judges", "assets", "reports"):
        (ws / d).mkdir(parents=True, exist_ok=True)
    save_state(ws, new_state(mode, title, course_id))
    (ws / ".jcs" / "ledger.json").write_text('{\n  "records": []\n}\n', encoding="utf-8")
    (ws / ".jcs" / "decisions.md").write_text(
        f"# Decisions: {title or ws.name}\n\nCourse-specific rules from gate feedback. "
        "These override general skill defaults for this course only.\n", encoding="utf-8")
    spec = ws / "spec.yaml"
    if not spec.exists():
        spec.write_text(_render_spec_template(mode, title, course_id), encoding="utf-8")
    (ws / ".gitignore").write_text(".jcs/cache/\n__pycache__/\n*.zip\n", encoding="utf-8")
    if git and not (ws / ".git").exists():
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=ws, check=False)
    return ws
