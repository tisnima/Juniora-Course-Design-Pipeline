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
