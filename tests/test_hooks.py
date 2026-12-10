import json
import subprocess
import sys

import pytest

from conftest import PLUGIN
import guard_mcp_write as guard
import ledger_record as ledger
from jcs.workspace import init_workspace, approve_gate, set_stage

MCQ = "mcp__juniora-content-mcp__create-assignment-item-multi-choice-question-tool"
MCQ_UPD = "mcp__juniora-content-mcp__update-assignment-item-multi-choice-question-tool"
CHAT = "mcp__juniora-content-mcp__create-assignment-item-chatbot-tool"
CC = "mcp__juniora-content-mcp__create-assignment-item-code-completion-question-tool"
SUB = "mcp__juniora-content-mcp__update-assignment-item-subsection-tool"


def ev(tool, tool_input, cwd="."):
    return {"tool_name": tool, "tool_input": tool_input, "cwd": str(cwd)}


def mcq_data(answers, choices=("الف", "ب", "ج"), is_multi=False):
    return {"fa": json.dumps({"is_multi": is_multi, "choices": list(choices), "answers": answers},
                             ensure_ascii=False)}


def test_codex_tool_names_match_guard_and_ledger(tmp_path):
    ws = tmp_path / "course"
    (ws / ".jcs").mkdir(parents=True)
    (ws / ".jcs/state.json").write_text("{}", encoding="utf-8")
    event = ev(MCQ.replace("-", "_"), {"data": mcq_data([1])}, ws)
    assert {e[:2] for e in guard.evaluate(event)} == {"G1", "G5"}
    event["tool_response"] = {"id": 123}
    rec = ledger.record(event)
    assert (rec["model"], rec["id"]) == ("assignment-item-multi-choice-question", 123)


@pytest.fixture
def outside(tmp_path):
    return tmp_path  # no .jcs anywhere above a fresh tmp dir


# ---- G1 multi-choice ------------------------------------------------------
def test_mcq_array_answers_blocked(outside):
    errs = guard.evaluate(ev(MCQ, {"slug": "q1", "data": mcq_data([2])}, outside))
    assert any(e.startswith("G1") and "list" in e for e in errs)


def test_mcq_true_list_blocked_with_the_right_map(outside):
    errs = guard.evaluate(ev(MCQ, {"slug": "q1", "data": mcq_data([True, True], is_multi=True)}, outside))
    assert errs and '{"0": true, "1": true}' in errs[0]


def test_mcq_map_answers_allowed(outside):
    assert guard.evaluate(ev(MCQ, {"slug": "q1", "data": mcq_data({"2": True})}, outside)) == []


@pytest.mark.parametrize("answers", [{"5": True}, {"0": True, "1": True}, {"1": False}, {"x": True}, {}])
def test_mcq_bad_maps_blocked(outside, answers):
    assert guard.evaluate(ev(MCQ, {"slug": "q1", "data": mcq_data(answers)}, outside))


def test_mcq_multi_allows_two(outside):
    data = mcq_data({"0": True, "2": True}, is_multi=True)
    assert guard.evaluate(ev(MCQ, {"slug": "q1", "data": data}, outside)) == []


def test_mcq_update_without_data_ok(outside):
    assert guard.evaluate(ev(MCQ_UPD, {"id": 5, "title": {"fa": "x"}}, outside)) == []


# ---- G2 chatbot -------------------------------------------------------------
def test_chatbot_initial_message_blocked(outside):
    errs = guard.evaluate(ev(CHAT, {"slug": "c", "model": "m", "initial_message": "سلام"}, outside))
    assert errs and errs[0].startswith("G2")


def test_chatbot_ok(outside):
    assert guard.evaluate(ev(CHAT, {"slug": "c", "model": "m"}, outside)) == []


# ---- G3 code completion -------------------------------------------------------
@pytest.mark.parametrize("codes,ok", [
    (json.dumps({"main.py": '[[print]]("hi")'}), True),
    ('[[print]]("hi")', False),
    (json.dumps({"main.py": 'print("hi")'}), False),
    (json.dumps({"index.html": "<((h1))>Hello</h1>"}), True),
    (json.dumps({"main.py": 'print([[1]], ((2)))'}), True),
    (json.dumps({"main.py": "print((1 + 2) * 3)"}), False),
    ("{not json", False),
])
def test_cc_codes(outside, codes, ok):
    errs = guard.evaluate(ev(CC, {"slug": "cc", "type": "python", "codes": codes, "codes_hash": "h"}, outside))
    assert (errs == []) is ok


# ---- G4 tokens ----------------------------------------------------------------
def test_unknown_token_prefix_blocked(outside):
    body = {"fa": "متن\n\n%quiz_abc%\n"}
    errs = guard.evaluate(ev(SUB, {"id": 1, "description": body}, outside))
    assert errs and errs[0].startswith("G4")


def test_known_and_builtin_tokens_ok(outside):
    body = {"fa": "%multi_choice_question_q1%\n%web_preview_wp1-password%\n%ai_for_oceans_short%\n%video.aparat_qhk53lt%"}
    assert guard.evaluate(ev(SUB, {"id": 1, "description": body}, outside)) == []


# ---- G5/G6 inside a workspace ---------------------------------------------------
@pytest.fixture
def ws(tmp_path):
    return init_workspace(tmp_path / "course", title="t", git=False)


def test_workspace_blocks_before_gate3(ws):
    errs = guard.evaluate(ev(MCQ, {"slug": "q1", "data": mcq_data({"0": True})}, ws / "content"))
    assert any(e.startswith("G5") for e in errs)


def _to_publish(ws):
    for stage, gate in (("blueprint", "plan"), ("pilot", "pilot"), ("sync-plan", "publish")):
        set_stage(ws, stage)
        approve_gate(ws, gate)


def test_workspace_allows_after_gate3(ws):
    _to_publish(ws)
    assert guard.evaluate(ev(MCQ, {"slug": "q1", "data": mcq_data({"0": True})}, ws)) == []


@pytest.mark.parametrize("gate", ["plan", "publish"])
def test_reopened_gate_blocks_writes_again(ws, gate):
    from jcs.workspace import reopen_gate
    _to_publish(ws)
    set_stage(ws, "apply-verify")
    reopen_gate(ws, gate, "یه تغییر")
    errs = guard.evaluate(ev(MCQ, {"slug": "q1", "data": mcq_data({"0": True})}, ws))
    assert any(e.startswith("G5") for e in errs)


def test_workspace_token_must_exist(ws):
    _to_publish(ws)
    comp = ws / "content" / "c01" / "l01" / "components"
    comp.mkdir(parents=True)
    (comp / "q-known.yaml").write_text("type: multi_choice\n", encoding="utf-8")
    ok = {"fa": "%multi_choice_question_q-known%"}
    bad = {"fa": "%multi_choice_question_q-missing%"}
    assert guard.evaluate(ev(SUB, {"id": 1, "description": ok}, ws)) == []
    assert any(e.startswith("G6") for e in guard.evaluate(ev(SUB, {"id": 1, "description": bad}, ws)))


def test_non_juniora_tool_ignored(outside):
    assert guard.evaluate(ev("Bash", {"command": "ls"}, outside)) == []


# ---- process level: exit codes ---------------------------------------------------
def run_hook(script, event):
    return subprocess.run([sys.executable, str(PLUGIN / "hooks" / script)],
                          input=json.dumps(event), capture_output=True, text=True, encoding="utf-8")


def test_guard_process_exit_code_2(outside):
    r = run_hook("guard_mcp_write.py", ev(MCQ, {"slug": "q", "data": mcq_data([1])}, outside))
    assert r.returncode == 2 and "G1" in r.stderr


def test_guard_process_garbage_input_passes():
    r = subprocess.run([sys.executable, str(PLUGIN / "hooks" / "guard_mcp_write.py")],
                       input="not json", capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0


# ---- ledger -------------------------------------------------------------------------
def test_ledger_records_id_and_version(ws):
    event = ev(MCQ, {"slug": "q1"}, ws)
    event["tool_response"] = [{"type": "text", "text": json.dumps({"id": 6071, "slug": "q1", "version": 3})}]
    rec = ledger.record(event)
    assert rec["id"] == 6071 and rec["version"] == 3 and rec["slug"] == "q1"
    saved = json.loads((ws / ".jcs" / "ledger.json").read_text(encoding="utf-8"))
    assert saved["records"][-1]["id"] == 6071


def test_ledger_outside_workspace_is_noop(outside):
    assert ledger.record(ev(MCQ, {"slug": "q"}, outside)) is None


def test_hooks_json_points_to_existing_scripts():
    import re
    cfg = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    for phase in ("PreToolUse", "PostToolUse"):
        for entry in cfg["hooks"][phase]:
            for h in entry["hooks"]:
                scripts = re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"]+)", h["command"])
                assert len(scripts) == 2
                for s in scripts:
                    assert (PLUGIN / s).is_file(), s


def test_hook_command_through_launcher_keeps_exit_code(outside):
    """Run exactly the configured command line (via sh) and expect a block."""
    import os
    cfg = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    cmd = cfg["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    env = {**os.environ, "CLAUDE_PLUGIN_ROOT": PLUGIN.as_posix()}
    r = subprocess.run(["sh", "-c", cmd], input=json.dumps(ev(MCQ, {"slug": "q", "data": mcq_data([0])}, outside)),
                       capture_output=True, text=True, encoding="utf-8", env=env)
    assert r.returncode == 2, r.stderr


def test_guard_reads_raw_utf8_persian_input(outside):
    """Claude Code sends UTF-8 JSON (non-ASCII not escaped). The hook must not decode it with the
    Windows ANSI code page (cp1252/cp1256)."""
    raw = json.dumps(ev(MCQ, {"slug": "q", "title": "سؤال فارسی", "data": mcq_data([1])}, outside),
                     ensure_ascii=False).encode("utf-8")
    r = subprocess.run([sys.executable, str(PLUGIN / "hooks" / "guard_mcp_write.py")],
                       input=raw, capture_output=True)
    assert r.returncode == 2 and b"G1" in r.stderr


# ---- plugin problems (issue #5) ---------------------------------------------------
def test_guard_block_message_points_to_report_problem(outside, capsys, monkeypatch):
    import io
    event = ev(CC, {"slug": "cc", "type": "python", "codes": "{not json"}, outside)
    monkeypatch.setattr(guard.sys, "stdin", type("S", (), {"buffer": io.BytesIO(json.dumps(event).encode())})())
    assert guard.main() == 2
    assert "/jcs:report-problem" in capsys.readouterr().err
