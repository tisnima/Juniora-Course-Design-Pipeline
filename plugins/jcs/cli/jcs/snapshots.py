"""`jcs mcp snapshot|diff` and `jcs catalog refresh`.

Snapshots are committed to the repo so the plugin works offline and so that
`/jcs:mcp-changed` can show exactly what changed on the server side.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

from . import paths
from .mcp_client import McpClient


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def _slug_for_uri(uri: str) -> str:
    name = re.sub(r"^[a-z]+://", "", uri)
    name = re.sub(r"^resources/", "", name)
    return re.sub(r"[^A-Za-z0-9._-]+", "__", name).strip("_") or "resource"


def normalize_tools(tools: list[dict]) -> dict:
    return {t["name"]: {"description": t.get("description", ""),
                        "inputSchema": t.get("inputSchema", {})}
            for t in sorted(tools, key=lambda t: t["name"])}


def mcp_snapshot(client: McpClient, out_tools: Path = paths.MCP_TOOLS_SNAPSHOT,
                 out_resources: Path = paths.MCP_RESOURCES_DIR) -> dict:
    tools = normalize_tools(client.list_tools())
    out_tools.write_text(json.dumps({"taken_at": _now(), "tools": tools},
                                    ensure_ascii=False, indent=2), encoding="utf-8")
    out_resources.mkdir(parents=True, exist_ok=True)
    index = []
    for r in client.list_resources():
        uri = r["uri"]
        fname = _slug_for_uri(uri) + ".md"
        (out_resources / fname).write_text(client.read_resource(uri), encoding="utf-8")
        index.append({"uri": uri, "name": r.get("name", ""), "file": fname,
                      "description": r.get("description", "")})
    (out_resources / "index.json").write_text(
        json.dumps({"taken_at": _now(), "resources": index}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    return {"tools": len(tools), "resources": len(index)}


def diff_tools(old: dict, new: dict) -> dict:
    """Compare two {name: {description, inputSchema}} maps."""
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = []
    for name in sorted(set(old) & set(new)):
        o, n = old[name], new[name]
        o_props = set((o.get("inputSchema") or {}).get("properties", {}))
        n_props = set((n.get("inputSchema") or {}).get("properties", {}))
        entry = {}
        if o_props != n_props:
            entry["params_added"] = sorted(n_props - o_props)
            entry["params_removed"] = sorted(o_props - n_props)
        if o.get("description") != n.get("description"):
            entry["description_changed"] = True
        if (o.get("inputSchema") or {}).get("required") != (n.get("inputSchema") or {}).get("required"):
            entry["required_changed"] = True
        if entry:
            changed.append({"tool": name, **entry})
    return {"added": added, "removed": removed, "changed": changed}


def mcp_diff(client: McpClient, snapshot: Path = paths.MCP_TOOLS_SNAPSHOT) -> dict:
    old = json.loads(snapshot.read_text(encoding="utf-8"))["tools"] if snapshot.exists() else {}
    return diff_tools(old, normalize_tools(client.list_tools()))


TRACK_FIELDS = ["id", "slug", "title_fa", "is_visible", "show_in_landing",
                "student", "teacher", "school", "parent"]
COURSE_FIELDS = ["id", "slug", "title_fa", "track_id", "level", "is_enabled"]


def compact_catalog(tracks: list[dict], courses: list[dict]) -> dict:
    """Rows + field list keeps the committed snapshot small and diff-friendly."""
    def trow(t):
        roles = t.get("available_for_role") or {}
        return [t.get("id"), t.get("slug"), t.get("title_fa"), t.get("is_visible"),
                t.get("show_in_landing"), roles.get("student"), roles.get("teacher"),
                roles.get("school"), roles.get("parent")]
    return {
        "taken_at": _now(),
        "source": "juniora-content-mcp list-tracks-tool + list-courses-tool",
        "track_fields": TRACK_FIELDS,
        "track_rows": [trow(t) for t in sorted(tracks, key=lambda t: t["id"])],
        "course_fields": COURSE_FIELDS,
        "course_rows": [[c.get(f) for f in COURSE_FIELDS] for c in sorted(courses, key=lambda c: c["id"])],
    }


def catalog_refresh(client: McpClient, out: Path = paths.CATALOG_SNAPSHOT) -> dict:
    tracks = client.list_all("list-tracks-tool")
    courses = client.list_all("list-courses-tool")
    out.write_text(json.dumps(compact_catalog(tracks, courses), ensure_ascii=False, indent=2),
                   encoding="utf-8")
    return {"tracks": len(tracks), "courses": len(courses)}


def _items(path: Path) -> tuple[str | None, list[dict]]:
    """Read a saved list-*-tool response: {"model_key": ..., "items": [...]} or a bare list."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return None, raw
    return raw.get("model_key"), raw.get("items", [])


def catalog_import(files: list[Path], out: Path = paths.CATALOG_SNAPSHOT) -> dict:
    """Build the snapshot from list-tracks/list-courses responses saved by the agent
    (the server is OAuth-only, so the CLI cannot fetch them itself)."""
    tracks: dict[int, dict] = {}
    courses: dict[int, dict] = {}
    for f in files:
        key, items = _items(f)
        if key is None and items:
            key = "track" if "available_for_role" in items[0] else "course"
        target = {"track": tracks, "course": courses}.get(key)
        if target is None:
            raise ValueError(f"{f}: not a list-tracks/list-courses response (model_key={key!r})")
        for it in items:
            target[it["id"]] = it
    if not tracks or not courses:
        raise ValueError("need at least one tracks file and one courses file")
    out.write_text(json.dumps(compact_catalog(list(tracks.values()), list(courses.values())),
                              ensure_ascii=False, indent=2), encoding="utf-8")
    return {"tracks": len(tracks), "courses": len(courses)}


def course_label(slug: str | None, catalog: dict | None = None) -> str:
    """«وب‌آپ · سطح ۱ (`web-1`)» for a course slug; the bare slug if it is not in the catalog."""
    if not slug:
        return "-"
    catalog = catalog if catalog is not None else load_catalog()
    tracks = {t.get("id"): t.get("title_fa") for t in catalog.get("tracks", [])}
    for c in catalog.get("courses", []):
        if c.get("slug") == slug:
            track = tracks.get(c.get("track_id"))
            name = f"{track} · {c.get('title_fa')}" if track else c.get("title_fa")
            return f"{name} (`{slug}`)"
    return f"`{slug}` (در کاتالوگ نیست)"


def load_catalog(path: Path = paths.CATALOG_SNAPSHOT) -> dict:
    """Return {"tracks": [dict], "courses": [dict]} from the compact snapshot."""
    if not path.exists():
        return {"tracks": [], "courses": []}
    raw = json.loads(path.read_text(encoding="utf-8"))
    return {
        "taken_at": raw.get("taken_at"),
        "tracks": [dict(zip(raw["track_fields"], r)) for r in raw.get("track_rows", [])],
        "courses": [dict(zip(raw["course_fields"], r)) for r in raw.get("course_rows", [])],
    }
