import pytest
import yaml

from jcs.workspace import (StateError, approve_gate, init_workspace, load_state, set_stage)


@pytest.fixture
def ws(tmp_path):
    return init_workspace(tmp_path / "c", title="دوره «تست»", git=False)


def test_init_layout(ws):
    for d in (".jcs", "content", "web-previews", "judges", "assets", "reports"):
        assert (ws / d).is_dir()
    spec = yaml.safe_load((ws / "spec.yaml").read_text(encoding="utf-8"))
    assert spec["meta"]["title"] == "دوره «تست»"
    assert load_state(ws)["stage"] == "intake"


def test_init_twice_fails(ws):
    with pytest.raises(StateError):
        init_workspace(ws, git=False)


def test_cannot_skip_spec_gate(ws):
    set_stage(ws, "spec")
    with pytest.raises(StateError, match="spec"):
        set_stage(ws, "product-fit")


def test_cannot_skip_blueprint_gate(ws):
    set_stage(ws, "spec")
    approve_gate(ws, "spec")
    set_stage(ws, "blueprint")
    with pytest.raises(StateError, match="blueprint"):
        set_stage(ws, "production")


def test_gate_only_at_its_stage(ws):
    with pytest.raises(StateError):
        approve_gate(ws, "publish")


def test_full_gate_walk(ws):
    set_stage(ws, "spec")
    approve_gate(ws, "spec")
    set_stage(ws, "blueprint")
    approve_gate(ws, "blueprint", "OK با یک تغییر")
    set_stage(ws, "pilot")
    approve_gate(ws, "pilot")
    set_stage(ws, "sync-plan")
    with pytest.raises(StateError):
        set_stage(ws, "apply-verify")
    approve_gate(ws, "publish")
    st = set_stage(ws, "apply-verify")
    assert st["gates"]["publish"]["approved"]
    assert "OK با یک تغییر" in (ws / ".jcs" / "decisions.md").read_text(encoding="utf-8")


def test_old_state_without_spec_gate_is_migrated(ws):
    import json
    p = ws / ".jcs" / "state.json"
    st = json.loads(p.read_text(encoding="utf-8"))
    del st["gates"]["spec"]
    st["stage"] = "product-fit"           # a v0.2 course already past spec
    p.write_text(json.dumps(st), encoding="utf-8")
    assert load_state(ws)["gates"]["spec"]["approved"] is False
    set_stage(ws, "blueprint")            # moving forward from past the gate still works


def test_revise_mode_has_audit_stages(tmp_path):
    ws = init_workspace(tmp_path / "r", mode="revise", course_id=37, git=False)
    set_stage(ws, "audit")
    spec = yaml.safe_load((ws / "spec.yaml").read_text(encoding="utf-8"))
    assert spec["meta"]["mode"] == "revise" and spec["revise"]["course_id"] == 37


def test_status_says_who_is_waited_on(ws):
    from jcs.workspace import status_text
    assert "AGENT" in status_text(ws)
    set_stage(ws, "spec")
    assert "AGENT: Prepare spec.md" in status_text(ws)
    (ws / "spec.md").write_text("# spec", encoding="utf-8")
    assert "HUMAN: Gate 0" in status_text(ws)
    approve_gate(ws, "spec")
    set_stage(ws, "blueprint")
    assert "AGENT: Prepare blueprint.md" in status_text(ws)
    (ws / "blueprint.md").write_text("# bp", encoding="utf-8")
    assert "HUMAN: Gate 1" in status_text(ws)
    approve_gate(ws, "blueprint")
    assert "approved" in status_text(ws)


# --- reopening a gate -------------------------------------------------------------

def _age(path, seconds):
    """Pretend a file was written `seconds` ago (negative = in the future)."""
    import os
    import time
    t = time.time() - seconds
    os.utime(path, (t, t))


def _to_pilot(ws):
    set_stage(ws, "spec")
    (ws / "spec.md").write_text("# spec", encoding="utf-8")
    approve_gate(ws, "spec")
    set_stage(ws, "blueprint")
    (ws / "blueprint.md").write_text("# bp", encoding="utf-8")
    approve_gate(ws, "blueprint")
    set_stage(ws, "pilot")
    for f in ("spec.md", "blueprint.md"):
        _age(ws / f, 60)


def test_reopen_spec_revokes_it_and_later_gates(ws):
    from jcs.workspace import reopen_gate
    _to_pilot(ws)
    st, built_on = reopen_gate(ws, "spec", "سن مخاطب ۱۰ تا ۱۴ بشه")
    assert st["stage"] == "spec"
    assert not any(v["approved"] for v in st["gates"].values())
    assert {"spec.md", "blueprint.md"} <= set(built_on)
    assert "سن مخاطب ۱۰ تا ۱۴ بشه" in (ws / ".jcs" / "decisions.md").read_text(encoding="utf-8")
    assert st["history"][-1]["event"] == "reopen"
    with pytest.raises(StateError, match="spec"):
        set_stage(ws, "product-fit")        # cannot walk forward on the old approval


def test_reopen_later_gate_keeps_earlier_ones(ws):
    from jcs.workspace import reopen_gate
    _to_pilot(ws)
    st, _ = reopen_gate(ws, "blueprint", "فصل ۲ کوتاه‌تر")
    assert st["stage"] == "blueprint"
    assert st["gates"]["spec"]["approved"] and not st["gates"]["blueprint"]["approved"]


def test_stale_deliverable_blocks_approval_until_rewritten(ws):
    from jcs.workspace import reopen_gate, stale_gates, status_text
    _to_pilot(ws)
    reopen_gate(ws, "spec", "تغییر سن")
    assert stale_gates(ws) == ["spec", "blueprint"]
    text = status_text(ws)
    assert "Stale:  spec.md, blueprint.md" in text and "spec ↺" in text
    assert "AGENT: Gate spec was reopened (تغییر سن)" in text
    with pytest.raises(StateError, match="older than the reopen"):
        approve_gate(ws, "spec")
    (ws / "spec.md").write_text("# spec v2", encoding="utf-8")
    _age(ws / "spec.md", -5)
    assert "HUMAN: Gate 0" in status_text(ws)
    approve_gate(ws, "spec")
    set_stage(ws, "blueprint")
    assert stale_gates(ws) == ["blueprint"]
    with pytest.raises(StateError, match="older than the reopen"):
        approve_gate(ws, "blueprint")


def test_reopen_needs_reason_and_a_reached_gate(ws):
    from jcs.workspace import reopen_gate
    with pytest.raises(StateError, match="before gate"):
        reopen_gate(ws, "blueprint", "x")
    set_stage(ws, "spec")
    with pytest.raises(StateError, match="already open"):
        reopen_gate(ws, "spec", "x")
    with pytest.raises(StateError, match="reason"):
        reopen_gate(ws, "spec", "  ")
    with pytest.raises(StateError, match="Unknown gate"):
        reopen_gate(ws, "nope", "x")


def test_cli_reopen_prints_and_errors_cleanly(ws, capsys):
    from jcs.cli import main
    _to_pilot(ws)
    assert main(["state", "reopen", "pilot", "--path", str(ws)]) == 2
    assert "error:" in capsys.readouterr().err
    assert main(["state", "reopen", "blueprint", "--note", "کوتاه‌تر", "--path", str(ws)]) == 0
    out = capsys.readouterr().out
    assert "back at stage 'blueprint'" in out and "Revoked: blueprint, pilot, publish" in out


# --- production order ------------------------------------------------------------

def test_default_production_order_in_status(ws):
    from jcs.workspace import status_text
    assert "Order:  درس‌نامه به درس‌نامه: متن → کامپوننت‌ها + رسانه" in status_text(ws)


def test_parse_order_fills_missing_phases_and_rejects_bad_ones():
    from jcs.workspace import parse_order
    assert parse_order("web_preview, text, components+media") == ["web_preview", "text", ["components", "media"]]
    assert parse_order("web_preview, text") == ["web_preview", "text", "components", "media"]
    for bad, msg in [("components, media", "text"), ("text, nope", "Unknown"), ("text, text", "twice")]:
        with pytest.raises(StateError, match=msg):
            parse_order(bad)


def test_set_production_and_reset_via_cli(ws, capsys):
    from jcs.cli import main
    from jcs.workspace import DEFAULT_PRODUCTION
    assert main(["state", "production", "--by", "phase", "--order", "web_preview, text",
                 "--path", str(ws)]) == 0
    out = capsys.readouterr().out
    assert "مرحله به مرحله برای کل دوره: web-preview → متن → کامپوننت‌ها → رسانه (غیرپیش‌فرض)" in out
    st = load_state(ws)
    assert st["production"] == {"by": "phase", "order": ["web_preview", "text", "components", "media"]}
    assert st["history"][-1]["event"] == "production"
    assert main(["state", "production", "--reset", "--path", str(ws)]) == 0
    assert load_state(ws)["production"] == DEFAULT_PRODUCTION
    assert main(["state", "production", "--order", "media", "--path", str(ws)]) == 2   # no text
