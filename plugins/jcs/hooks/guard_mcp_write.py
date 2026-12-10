"""PreToolUse guard for juniora-content-mcp create/update calls (stdlib only).

Blocks (exit code 2, reason on stderr) when a write would silently break the
live site. Every rule here maps to an entry in knowledge/mcp-gaps.yaml.

Always checked:
  G1  multi-choice: data.<locale> must decode to {"choices": [...], "answers": {"<i>": true}}
      (answers as a list marks choice 0 correct on the site; mcp-gaps #4)
  G2  chatbot: initial_message must not be sent (SQL error; x-chatbot-initial-message)
  G3  code-completion: codes must be a JSON object string {"file": "code with [[blank]]"}
  G4  subsection: every %token% must use a known component prefix

Checked only inside a course workspace (a folder with .jcs/state.json):
  G5  writes are allowed only after gate 3 (pre-publish) is approved
  G6  subsection tokens must point to a slug that exists locally or in ledger.json
  G7  a course in the agent-playground track is never enabled (is_enabled true is blocked)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TOOL_RE = re.compile(r"^mcp__.*juniora[-_]content[-_]mcp__(create|update)[-_](.+)[-_]tool$")

# Embed prefixes seen in the component catalog and in published courses.
TOKEN_PREFIXES = (
    "code_completion_question", "multi_choice_question", "interactive_question",
    "completion_question", "web_preview", "dataset", "chatbot", "blockpy", "form",
)
BUILTIN_TOKENS = re.compile(r"^(ai_for_oceans_[a-z]+|video\.(aparat|arvan|youtube)_[A-Za-z0-9_-]+|"
                            r"align_(right|left|center)_(start|end)|problem\.[A-Za-z0-9_.-]+)$")
TOKEN_RE = re.compile(r"%([A-Za-z][A-Za-z0-9_.\-]*)%")
COMPONENT_DIRS = ("components",)


def _locales(value):
    """Translatable fields arrive as {"fa": "...", "en": "..."}; tolerate a bare string."""
    if isinstance(value, dict):
        return [(k, v) for k, v in value.items() if v not in (None, "")]
    if isinstance(value, str):
        return [("fa", value)]
    return []


def check_mcq(tool_input: dict) -> list[str]:
    errors = []
    data = tool_input.get("data")
    if data is None:
        return errors  # update without data is fine
    for loc, raw in _locales(data):
        try:
            obj = json.loads(raw) if isinstance(raw, str) else raw
        except json.JSONDecodeError as e:
            errors.append(f"G1 data.{loc} is not valid JSON: {e}")
            continue
        if not isinstance(obj, dict):
            errors.append(f"G1 data.{loc} must be a JSON object")
            continue
        choices = obj.get("choices")
        answers = obj.get("answers")
        if not isinstance(choices, list) or len(choices) < 2:
            errors.append(f"G1 data.{loc}.choices must be a list of at least 2 choices")
            choices = choices if isinstance(choices, list) else []
        if isinstance(answers, list):
            # [true, true] is how the site returns {"0": true, "1": true}; [2] is a list of indices
            idx = [i for i, x in enumerate(answers) if x] if all(isinstance(x, bool) for x in answers) else answers
            example = json.dumps({str(i): True for i in idx or [0]})
            errors.append(
                f"G1 data.{loc}.answers is a list {answers!r}. A list of indices makes the site mark "
                f"choice 0 correct. Send a map instead, e.g. {example} "
                "(see skills/comp-multi-choice).")
            continue
        if not isinstance(answers, dict) or not answers:
            errors.append(f"G1 data.{loc}.answers must be a non-empty map like {{\"2\": true}}")
            continue
        correct = []
        for k, v in answers.items():
            if not str(k).isdigit():
                errors.append(f"G1 data.{loc}.answers key {k!r} is not a 0-based index")
                continue
            if v is not True:
                errors.append(f"G1 data.{loc}.answers[{k}] must be true (drop wrong choices instead of false)")
            if choices and int(k) >= len(choices):
                errors.append(f"G1 data.{loc}.answers index {k} is out of range for {len(choices)} choices")
            correct.append(int(k))
        if not obj.get("is_multi") and len(correct) != 1:
            errors.append(f"G1 data.{loc}: single-answer question must have exactly one correct index, got {correct}")
    return errors


def check_chatbot(tool_input: dict) -> list[str]:
    if "initial_message" in tool_input:
        return ["G2 chatbot initial_message causes an SQL error on the server. Remove it and put "
                "the greeting at the start of instructions (see knowledge/mcp-gaps.yaml)."]
    return []


def check_code_completion(tool_input: dict) -> list[str]:
    codes = tool_input.get("codes")
    if codes is None:
        return []
    if not isinstance(codes, str) or not codes.lstrip().startswith("{"):
        return ['G3 codes must be a JSON-encoded object string like {"main.py": "[[print]](\\"hi\\")"}']
    try:
        obj = json.loads(codes)
    except json.JSONDecodeError as e:
        return [f"G3 codes is not valid JSON: {e}"]
    if not isinstance(obj, dict) or not obj or not all(isinstance(v, str) for v in obj.values()):
        return ["G3 codes must map file names to code strings"]
    if not any("[[" in v and "]]" in v for v in obj.values()):
        return ["G3 codes has no [[blank]]; a code-completion question needs at least one"]
    return []


def split_token(token: str) -> tuple[str, str] | None:
    for prefix in TOKEN_PREFIXES:
        if token.startswith(prefix + "_") and len(token) > len(prefix) + 1:
            return prefix, token[len(prefix) + 1:]
    return None


def check_subsection_tokens(tool_input: dict, known_slugs: set[str] | None) -> list[str]:
    errors = []
    for loc, text in _locales(tool_input.get("description")):
        for token in TOKEN_RE.findall(text):
            if BUILTIN_TOKENS.match(token):
                continue
            parts = split_token(token)
            if parts is None:
                errors.append(f"G4 description.{loc}: unknown embed %{token}% "
                              f"(known prefixes: {', '.join(TOKEN_PREFIXES)})")
                continue
            if known_slugs is not None and parts[1] not in known_slugs:
                errors.append(f"G6 description.{loc}: %{token}% points to slug '{parts[1]}', which is "
                              "neither in components/ nor in .jcs/ledger.json. Create the component first.")
    return errors


# -- workspace ------------------------------------------------------------
def find_workspace(start: Path) -> Path | None:
    start = start.resolve()
    for d in [start, *start.parents]:
        if (d / ".jcs" / "state.json").is_file():
            return d
    return None


def known_slugs(ws: Path) -> set[str]:
    slugs: set[str] = set()
    ledger = ws / ".jcs" / "ledger.json"
    if ledger.is_file():
        try:
            for rec in json.loads(ledger.read_text(encoding="utf-8")).get("records", []):
                if rec.get("slug"):
                    slugs.add(rec["slug"])
        except (json.JSONDecodeError, AttributeError):
            pass
    for f in (ws / "content").rglob("components/*.yaml") if (ws / "content").is_dir() else []:
        slugs.add(f.stem)
    for d in ("web-previews",):
        if (ws / d).is_dir():
            slugs.update(p.name for p in (ws / d).iterdir() if p.is_dir())
    return slugs


PLAYGROUND_TRACK = "agent-playground"
TRACK_RE = re.compile(r"(?m)^\s*track_slug:\s*[\"']?([A-Za-z0-9_-]+)")


def in_playground(ws: Path) -> bool:
    """True when blueprint.yaml or spec.yaml names the agent-playground track (stdlib only)."""
    for name in ("blueprint.yaml", "spec.yaml"):
        f = ws / name
        if f.is_file():
            m = TRACK_RE.search(f.read_text(encoding="utf-8", errors="replace"))
            if m:
                return m.group(1) == PLAYGROUND_TRACK
    return False


def gate3_approved(ws: Path) -> bool:
    try:
        state = json.loads((ws / ".jcs" / "state.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(state.get("gates", {}).get("publish", {}).get("approved"))


def evaluate(event: dict) -> list[str]:
    tool = event.get("tool_name", "")
    m = TOOL_RE.match(tool)
    if not m:
        return []
    model = m.group(2).replace("_", "-")
    tool_input = event.get("tool_input") or {}
    errors: list[str] = []

    ws = find_workspace(Path(event.get("cwd") or "."))
    if ws is not None and not gate3_approved(ws):
        errors.append(f"G5 workspace {ws.name}: gate 3 (pre-publish) is not approved. Run /jcs:qa and "
                      "/jcs:publish; writes to the live site happen only after /jcs:approve publish.")

    if ws is not None and tool_input.get("is_enabled") in (True, 1, "true", "1") and in_playground(ws):
        errors.append("G7 this course is in the agent-playground track: it and its records stay disabled "
                      "(is_enabled must not be true). Admins can see disabled courses.")

    if model.endswith("multi-choice-question"):
        errors += check_mcq(tool_input)
    elif model.endswith("chatbot"):
        errors += check_chatbot(tool_input)
    elif model.endswith("code-completion-question"):
        errors += check_code_completion(tool_input)
    elif model.endswith("subsection"):
        errors += check_subsection_tokens(tool_input, known_slugs(ws) if ws else None)
    return errors


def main() -> int:
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace") or "{}")
    except json.JSONDecodeError:
        return 0  # never break the session on malformed hook input
    errors = evaluate(event)
    if errors:
        sys.stderr.write("jcs guard blocked this juniora-content-mcp write:\n- " + "\n- ".join(errors) + "\n")
        return 2
    return 0


if __name__ == "__main__":
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
