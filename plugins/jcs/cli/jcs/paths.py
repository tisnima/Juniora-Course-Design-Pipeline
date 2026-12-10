"""Well-known locations inside the plugin and inside a course workspace."""
from __future__ import annotations

from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[2]          # plugins/jcs
KNOWLEDGE = PLUGIN_ROOT / "knowledge"
TEMPLATES = PLUGIN_ROOT / "templates"
MCP_TOOLS_SNAPSHOT = KNOWLEDGE / "mcp-tools.snapshot.json"
MCP_RESOURCES_DIR = KNOWLEDGE / "mcp-resources"
CATALOG_SNAPSHOT = KNOWLEDGE / "catalog.snapshot.json"
MCP_GAPS = KNOWLEDGE / "mcp-gaps.yaml"
CHARACTERS = KNOWLEDGE / "characters.yaml"
ASSETS = PLUGIN_ROOT / "assets"                             # bundled brand/character/illustration/lottie files

WORKSPACE_MARKER = Path(".jcs") / "state.json"

# Courses built with the jcs agents are tried in this hidden track (id 22). Every course in it
# stays DISABLED: hidden from learners, but on the site, in Metabase and visible to admins.
PLAYGROUND_TRACK = "agent-playground"


def track_of(ws: Path) -> str | None:
    """The course's track slug: blueprint `course.track_slug`, else spec `meta.track_slug`."""
    import yaml
    for name, keys in (("blueprint.yaml", ("course", "track_slug")), ("spec.yaml", ("meta", "track_slug"))):
        f = ws / name
        if not f.exists():
            continue
        try:
            data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue
        value = (data.get(keys[0]) or {}).get(keys[1]) if isinstance(data, dict) else None
        if value:
            return str(value)
    return None


def is_playground(ws: Path) -> bool:
    return track_of(ws) == PLAYGROUND_TRACK


def find_workspace(start: Path) -> Path | None:
    """Walk up from `start` to the folder that holds .jcs/state.json."""
    start = start.resolve()
    for d in [start, *start.parents]:
        if (d / WORKSPACE_MARKER).is_file():
            return d
    return None
