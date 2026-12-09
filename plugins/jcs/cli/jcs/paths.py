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


def find_workspace(start: Path) -> Path | None:
    """Walk up from `start` to the folder that holds .jcs/state.json."""
    start = start.resolve()
    for d in [start, *start.parents]:
        if (d / WORKSPACE_MARKER).is_file():
            return d
    return None
