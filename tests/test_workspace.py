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


def test_spec_flows_into_the_blueprint_without_a_gate(ws):
    set_stage(ws, "spec")
    set_stage(ws, "product-fit")
    set_stage(ws, "blueprint")


def test_cannot_skip_plan_gate(ws):
    set_stage(ws, "blueprint")
    with pytest.raises(StateError, match="plan"):
        set_stage(ws, "pilot")


def test_gate_only_at_its_stage(ws):
    with pytest.raises(StateError):
        approve_gate(ws, "publish")


def test_full_gate_walk(ws):
    set_stage(ws, "blueprint")
    approve_gate(ws, "plan", "OK با یک تغییر", via="chat")
    set_stage(ws, "pilot")
    approve_gate(ws, "نمونه", via="chat")          # Persian alias
    set_stage(ws, "sync-plan")
    with pytest.raises(StateError):
        set_stage(ws, "apply-verify")
    with pytest.raises(StateError, match="live site"):
        approve_gate(ws, "publish", via="chat")    # publishing needs the explicit command
    approve_gate(ws, "publish")
    st = set_stage(ws, "apply-verify")
    assert st["gates"]["publish"]["approved"] and st["gates"]["plan"]["via"] == "chat"
    assert "OK با یک تغییر" in (ws / ".jcs" / "decisions.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("old", ["spec", "blueprint"])
def test_old_gate_names_mean_plan(ws, old):
    set_stage(ws, "blueprint")
    assert approve_gate(ws, old)["gates"]["plan"]["approved"]


def test_old_four_gate_state_is_migrated(ws):
    import json
    p = ws / ".jcs" / "state.json"
    st = json.loads(p.read_text(encoding="utf-8"))
    st["gates"] = {"spec": {"approved": False, "at": None, "note": ""},
                   "blueprint": {"approved": True, "at": "2026-11-30", "note": ""},
                   "pilot": {"approved": False, "at": None, "note": ""},
                   "publish": {"approved": False, "at": None, "note": ""}}
    st["stage"] = "pilot"                 # a 0.11 course waiting at the pilot gate
    p.write_text(json.dumps(st), encoding="utf-8")
    gates = load_state(ws)["gates"]
    assert list(gates) == ["plan", "pilot", "publish"] and gates["plan"]["approved"]
    approve_gate(ws, "pilot")
    set_stage(ws, "production")


def test_revise_mode_has_audit_stages(tmp_path):
    ws = init_workspace(tmp_path / "r", mode="revise", course_id=37, git=False)
    set_stage(ws, "audit")
    spec = yaml.safe_load((ws / "spec.yaml").read_text(encoding="utf-8"))
    assert spec["meta"]["mode"] == "revise" and spec["revise"]["course_id"] == 37


def test_status_says_who_is_waited_on(ws):
    from jcs.workspace import status_text
    assert "AGENT" in status_text(ws)
    set_stage(ws, "spec")
    assert "AGENT: Write spec.yaml" in status_text(ws)
    set_stage(ws, "blueprint")
    assert "AGENT: Prepare blueprint.md" in status_text(ws)
    (ws / "blueprint.md").write_text("# bp", encoding="utf-8")
    assert "HUMAN: Plan gate" in status_text(ws)
    assert "plan (طرح دوره) …" in status_text(ws)
    approve_gate(ws, "plan")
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
    set_stage(ws, "blueprint")
    (ws / "blueprint.md").write_text("# bp", encoding="utf-8")
    approve_gate(ws, "plan")
    set_stage(ws, "pilot")
    for f in ("spec.md", "blueprint.md"):
        _age(ws / f, 60)


def test_reopen_plan_revokes_it_and_later_gates(ws):
    from jcs.workspace import reopen_gate
    _to_pilot(ws)
    st, built_on = reopen_gate(ws, "plan", "سن مخاطب ۱۰ تا ۱۴ بشه")
    assert st["stage"] == "blueprint"
    assert not any(v["approved"] for v in st["gates"].values())
    assert {"spec.md", "blueprint.md"} <= set(built_on)
    assert "سن مخاطب ۱۰ تا ۱۴ بشه" in (ws / ".jcs" / "decisions.md").read_text(encoding="utf-8")
    assert st["history"][-1]["event"] == "reopen"
    with pytest.raises(StateError, match="plan"):
        set_stage(ws, "pilot")              # cannot walk forward on the old approval


def test_reopen_later_gate_keeps_earlier_ones(ws):
    from jcs.workspace import reopen_gate
    _to_pilot(ws)
    approve_gate(ws, "pilot")
    set_stage(ws, "production")
    st, _ = reopen_gate(ws, "pilot", "لحن خودمونی‌تر")
    assert st["stage"] == "pilot"
    assert st["gates"]["plan"]["approved"] and not st["gates"]["pilot"]["approved"]


def test_stale_deliverable_blocks_approval_until_rewritten(ws):
    from jcs.workspace import reopen_gate, stale_gates, status_text
    _to_pilot(ws)
    reopen_gate(ws, "spec", "تغییر سن")     # old name still works
    assert stale_gates(ws) == ["plan"]
    text = status_text(ws)
    assert "Stale:  blueprint.md" in text and "plan (طرح دوره) ↺" in text
    assert "AGENT: Gate plan was reopened (تغییر سن)" in text
    with pytest.raises(StateError, match="older than the reopen"):
        approve_gate(ws, "plan")
    (ws / "blueprint.md").write_text("# bp v2", encoding="utf-8")
    _age(ws / "blueprint.md", -5)
    assert "HUMAN: Plan gate" in status_text(ws)
    approve_gate(ws, "plan")
    assert stale_gates(ws) == []


def test_reopen_needs_reason_and_a_reached_gate(ws):
    from jcs.workspace import reopen_gate
    with pytest.raises(StateError, match="before gate"):
        reopen_gate(ws, "plan", "x")
    set_stage(ws, "blueprint")
    with pytest.raises(StateError, match="already open"):
        reopen_gate(ws, "plan", "x")
    with pytest.raises(StateError, match="reason"):
        reopen_gate(ws, "plan", "  ")
    with pytest.raises(StateError, match="Unknown gate"):
        reopen_gate(ws, "nope", "x")


def test_cli_reopen_prints_and_errors_cleanly(ws, capsys):
    from jcs.cli import main
    _to_pilot(ws)
    assert main(["state", "reopen", "pilot", "--path", str(ws)]) == 2
    assert "error:" in capsys.readouterr().err
    assert main(["state", "reopen", "طرح", "--note", "کوتاه‌تر", "--path", str(ws)]) == 0
    out = capsys.readouterr().out
    assert "back at stage 'blueprint'" in out and "Revoked: plan, pilot, publish" in out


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
