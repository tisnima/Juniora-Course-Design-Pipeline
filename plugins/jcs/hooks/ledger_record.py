"""PostToolUse: record every successful juniora-content-mcp create/update in
.jcs/ledger.json (local slug -> site id + Rewind version), so sync can update
instead of duplicate, and a human can roll back by version. Stdlib only.
Does nothing outside a course workspace. Never fails the session.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

TOOL_RE = re.compile(r"^mcp__.*juniora[-_]content[-_]mcp__(create|update)[-_](.+)[-_]tool$")


def find_workspace(start: Path) -> Path | None:
    start = start.resolve()
    for d in [start, *start.parents]:
        if (d / ".jcs" / "state.json").is_file():
            return d
    return None


def parse_response(resp):
    """tool_response may be a dict, a JSON string, or MCP content blocks."""
    if isinstance(resp, str):
        try:
            return parse_response(json.loads(resp))
        except json.JSONDecodeError:
            return {}
    if isinstance(resp, list):
        for block in resp:
            if isinstance(block, dict) and "text" in block:
                return parse_response(block["text"])
        return {}
    if isinstance(resp, dict):
        if "content" in resp and isinstance(resp["content"], list):
            return parse_response(resp["content"])
        if "structuredContent" in resp and isinstance(resp["structuredContent"], dict):
            return resp["structuredContent"]
        return resp
    return {}


def pick(d: dict, *keys):
    for k in keys:
        if isinstance(d, dict) and k in d:
            return d[k]
    for v in (d.values() if isinstance(d, dict) else []):
        if isinstance(v, dict):
            found = pick(v, *keys)
            if found is not None:
                return found
    return None


def record(event: dict) -> dict | None:
    m = TOOL_RE.match(event.get("tool_name", ""))
    if not m:
        return None
    ws = find_workspace(Path(event.get("cwd") or "."))
    if ws is None:
        return None
    tool_input = event.get("tool_input") or {}
    resp = parse_response(event.get("tool_response"))
    rec = {
        "at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "op": m.group(1),
        "model": m.group(2).replace("_", "-"),
        "id": tool_input.get("id") or pick(resp, "id"),
        "slug": tool_input.get("slug") or pick(resp, "slug"),
        "version": pick(resp, "version", "current_version"),
    }
    ledger_path = ws / ".jcs" / "ledger.json"
    try:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        ledger = {"records": []}
    ledger.setdefault("records", []).append(rec)
    ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding="utf-8")
    return rec


def main() -> int:
    try:
        record(json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace") or "{}"))
    except Exception as e:  # noqa: BLE001 - a logging hook must never break the session
        sys.stderr.write(f"jcs ledger hook: {e}\n")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
