"""Consistency of the committed knowledge snapshots."""
import json

import yaml

from conftest import PLUGIN
from jcs.snapshots import compact_catalog, diff_tools, load_catalog

K = PLUGIN / "knowledge"


def test_catalog_complete():
    cat = load_catalog()
    assert len(cat["tracks"]) == 22                 # + agent-playground (2026-12-10)
    assert len(cat["courses"]) == 186
    assert len({c["id"] for c in cat["courses"]}) == 186
    track_ids = {t["id"] for t in cat["tracks"]}
    assert all(c["track_id"] in track_ids for c in cat["courses"])


def test_catalog_roundtrip():
    tracks = [{"id": 1, "slug": "code-up", "title_fa": "کدآپ", "is_visible": True, "show_in_landing": True,
               "available_for_role": {"student": True, "teacher": False, "school": False, "parent": False}}]
    courses = [{"id": 37, "slug": "code-up-starter", "title_fa": "استارتر", "track_id": 1, "level": None,
                "is_enabled": True, "updated_at": "x"}]
    raw = compact_catalog(tracks, courses)
    assert raw["course_rows"][0] == [37, "code-up-starter", "استارتر", 1, None, True]


def test_catalog_import_from_saved_mcp_responses(tmp_path):
    from jcs.snapshots import catalog_import
    t = tmp_path / "tracks.json"
    t.write_text(json.dumps({"model_key": "track", "items": [
        {"id": 1, "slug": "code-up", "title_fa": "کدآپ", "is_visible": True, "show_in_landing": True,
         "available_for_role": {"student": True}}]}), encoding="utf-8")
    c1 = tmp_path / "c1.json"
    c1.write_text(json.dumps({"model_key": "course", "items": [
        {"id": 37, "slug": "code-up-starter", "title_fa": "استارتر", "track_id": 1, "level": None,
         "is_enabled": True}]}), encoding="utf-8")
    c2 = tmp_path / "c2.json"  # second page, plus a duplicate that must not double-count
    c2.write_text(json.dumps({"model_key": "course", "items": [
        {"id": 37, "slug": "code-up-starter", "title_fa": "استارتر", "track_id": 1, "level": None,
         "is_enabled": True},
        {"id": 1, "slug": "code-up-1", "title_fa": "سطح ۱", "track_id": 1, "level": 1, "is_enabled": True}]}),
        encoding="utf-8")
    out = tmp_path / "catalog.json"
    assert catalog_import([t, c1, c2], out) == {"tracks": 1, "courses": 2}
    assert [c["id"] for c in load_catalog(out)["courses"]] == [1, 37]


def test_characters_point_to_real_tracks():
    cat = load_catalog()
    by_slug = {t["slug"]: t["id"] for t in cat["tracks"]}
    chars = yaml.safe_load((K / "characters.yaml").read_text(encoding="utf-8"))
    for c in chars["characters"]:
        if c.get("track_slug"):
            assert by_slug[c["track_slug"]] == c["track_id"], c["id"]
    visible = {t["slug"] for t in cat["tracks"] if t["is_visible"] and t["student"]}
    covered = {c.get("track_slug") for c in chars["characters"]}
    assert visible <= covered, visible - covered


def test_character_and_logo_files_are_bundled():
    """Every asset path in characters.yaml must exist inside the plugin (no Desktop paths)."""
    chars = yaml.safe_load((K / "characters.yaml").read_text(encoding="utf-8"))
    found = []

    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, str) and v.startswith("assets/"):
            found.append(v)

    walk(chars)
    assert len(found) > 20
    missing = [f for f in found if not (PLUGIN / f).is_file()]
    assert not missing, missing
    for name in ("characters", "brand", "illustrations", "lottie"):
        assert (PLUGIN / "assets" / name).is_dir()
    for leaf in ("svg", "png", "jpg"):
        for f in (PLUGIN / "assets").rglob(f"*.{leaf}"):
            assert f.stat().st_size < 600_000, f


def test_mcp_gaps_registry():
    gaps = yaml.safe_load((K / "mcp-gaps.yaml").read_text(encoding="utf-8"))["gaps"]
    ids = [g["id"] for g in gaps]
    assert len(ids) == len(set(ids))
    assert set(range(1, 11)) <= set(ids)  # thread items 1-10
    for g in gaps:
        assert {"id", "title", "priority", "status"} <= set(g), g["id"]
        assert g["status"] in ("open", "fixed", "by-design")


def test_guarded_gaps_are_really_guarded():
    """Every gap that claims a hook guard must name a rule the guard implements."""
    import guard_mcp_write
    src = (PLUGIN / "hooks" / "guard_mcp_write.py").read_text(encoding="utf-8")
    gaps = yaml.safe_load((K / "mcp-gaps.yaml").read_text(encoding="utf-8"))["gaps"]
    for g in gaps:
        if "guard" in g and "guard_mcp_write" in g["guard"]:
            assert g["id"] in (4, "x-chatbot-initial-message", "x-code-completion-codes")
    assert "G1" in src and "G2" in src and "G3" in src
    assert guard_mcp_write.TOKEN_PREFIXES


def test_resources_index_matches_files():
    idx = json.loads((K / "mcp-resources" / "index.json").read_text(encoding="utf-8"))
    assert len(idx["resources"]) == 19
    for r in idx["resources"]:
        assert (K / "mcp-resources" / r["file"]).is_file()


def test_tools_snapshot_has_write_tools():
    tools = json.loads((K / "mcp-tools.snapshot.json").read_text(encoding="utf-8"))["tools"]
    assert "create-assignment-item-multi-choice-question-tool" in tools
    assert "validate-persian-style-tool" in tools


def test_diff_tools():
    old = {"a": {"inputSchema": {"properties": {"x": {}}}}, "gone": {}}
    new = {"a": {"inputSchema": {"properties": {"x": {}, "is_enabled": {}}}}, "new": {}}
    d = diff_tools(old, new)
    assert d["added"] == ["new"] and d["removed"] == ["gone"]
    assert d["changed"][0]["params_added"] == ["is_enabled"]
