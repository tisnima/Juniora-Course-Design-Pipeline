"""M5: analytics (cards in the shape Metabase returned on 2026-11-30), audit, calibration,
retro statistics, MCP change detection without a token."""
import json
import shutil

import pytest
import yaml

from conftest import FIXTURES
from jcs import analytics, maint, paths
from jcs.cli import main
from jcs.report import audit_report


@pytest.fixture
def ws(tmp_path):
    dst = tmp_path / "ws"
    shutil.copytree(FIXTURES / "ws_good", dst)
    (dst / "reports").mkdir(exist_ok=True)
    return dst


def card_file(tmp_path, name, cols, rows):
    p = tmp_path / name
    p.write_text(json.dumps({"returned": len(rows), "truncated": False,
                             "cols": [{"name": c} for c in cols], "rows": rows}, ensure_ascii=False), encoding="utf-8")
    return p


CHURN_COLS = ["course", "item", "section", "subsection", "step_type", "position", "course_progress_pct",
              "learners_arrived", "learners_quit_here", "quit_pct"]
Q_COLS = ["course", "section", "subsection", "question_type", "question_slug", "learners", "first_try_right_pct",
          "never_right", "never_right_pct", "blocked_learners", "blocked_pct", "avg_tries_when_never_right"]


def test_analytics_maps_rows_and_flags_rules(ws, tmp_path):
    churn = card_file(tmp_path, "c2920.json", CHURN_COLS, [
        ["t", "ربات سلام می‌کنه", "سلام", "اولین خط", "Text", "Section start", 5.0, 1000, 400, 40.0],
        ["t", "ربات سلام می‌کنه", "سلام", "کدوم درسته", "GATE · Multiple choice", "Inside section", 20.0, 600, 30, 5.0],
        ["t", "x", "y", "عنوانی که نیست", "Text", "Inside section", 50.0, 100, 1, 1.0]])
    qs = card_file(tmp_path, "c2917.json", Q_COLS, [
        ["t", "سلام", "کدوم درسته", "Multiple choice", "t-q1", 500, 42.0, 40, 8.0, 10, 2.0, 1.2],
        ["t", "سلام", "عدد رو بنویس", "Completion", "t-c1", 500, 70.0, 200, 40.0, 5, 1.0, 1.0]])
    assert main(["analytics", "import", str(churn), "--card", "2920", "--path", str(ws)]) == 0
    assert main(["analytics", "import", str(qs), "--card", "2917", "--path", str(ws)]) == 0
    s = analytics.analyse(ws)
    keys = {c["key"] for c in s["churn_points"]}
    assert keys == {"c01/l01/s1/s1-01", "c01/l01/s1/s1-02"} and len(s["unmatched"]) == 1
    assert [b["key"] for b in s["bugs"]] == ["c01/l01/s1/s1-01"]                 # R11
    assert [q["key"] for q in s["hard_questions"]] == ["comp:multi_choice:t-q1"]   # R8
    assert [q["question_slug"] for q in s["strict_regex"]] == ["t-c1"]            # R9
    md = analytics.report(ws).read_text(encoding="utf-8")
    assert "احتمال باگ" in md and "`t-q1`" in md


def test_prediction_scoring(ws):
    d = ws / "reviews" / "c01-l01" / "r1"
    d.mkdir(parents=True)
    (d / "learner.yaml").write_text(yaml.safe_dump({"critic": "learner", "personas": [
        {"persona": "teen-learner", "first_try": {"t-q1": 0.8}}]}), encoding="utf-8")
    assert analytics.predicted_first_try(ws) == {"t-q1": 0.8}
    assert analytics._spearman([1, 2, 3, 4], [10, 20, 30, 40]) == 1.0
    assert analytics._spearman([1, 2, 3], [1, 2, 3]) is None


def test_audit_report_lists_export_bug_and_rules(ws):
    (ws / ".jcs" / "export").mkdir(parents=True, exist_ok=True)
    (ws / ".jcs" / "export" / "findings.json").write_text(json.dumps([
        {"rule": "EX-002", "severity": "error", "path": "comp:old-q", "message": "answers stored as a list"}]),
        encoding="utf-8")
    md = audit_report(ws).read_text(encoding="utf-8")
    assert "جواب اشتباه" in md and "comp:old-q" in md and "هنوز import نشده" in md


def test_calibration_plants_and_scores(ws, tmp_path):
    run = maint.plant(ws, "c01/l01", seed=3)
    key = json.loads((run / "calibration-key.json").read_text(encoding="utf-8"))
    critics = {p["critic"] for p in key["planted"]}
    assert {"engagement", "language", "accuracy", "learner", "pedagogy", "question-breaker", "cc-breaker"} <= critics
    text = "".join(p.read_text(encoding="utf-8") for p in (run / "content/c01/l01").glob("s*.md"))
    assert maint.FALSE_FACT in text and maint.ADMIN in text
    assert (ws / "content/c01/l01/s1-01.md").read_text(encoding="utf-8").count(maint.FALSE_FACT) == 0  # original intact
    d = run / "reviews" / "c01-l01" / "r1"
    d.mkdir(parents=True)
    acc = next(p for p in key["planted"] if p["critic"] == "accuracy")
    (d / "accuracy.yaml").write_text(yaml.safe_dump({"critic": "accuracy", "issues": [
        {"id": "a1", "checklist": "ACC-01", "severity": "blocker", "where": f"{acc['file']}:{acc['line'] + 1}",
         "evidence": "e", "suggestion": "s"}]}, allow_unicode=True), encoding="utf-8")
    result, report = maint.score(run)
    assert result["recall"]["accuracy"] == 1.0 and result["recall"]["engagement"] == 0.0
    assert "⚠️" in report.read_text(encoding="utf-8")


def test_retro_stats(ws):
    from jcs.workspace import new_state, save_state
    save_state(ws, new_state("new", "t", None))
    d = ws / "reviews" / "c01-l01" / "r1"
    d.mkdir(parents=True)
    (d / "pedagogy.yaml").write_text(yaml.safe_dump({"critic": "pedagogy", "issues": [
        {"id": "p1", "checklist": "PED-01", "severity": "blocker"}, {"id": "p2", "checklist": "PED-01", "severity": "major"}]}),
        encoding="utf-8")
    assert main(["retro", "stats", "--path", str(ws)]) == 0
    md = (ws / "reports" / "retro-stats.md").read_text(encoding="utf-8")
    assert "`PED-01`: 2" in md


def test_mcp_diff_from_saved_tool_list(tmp_path, monkeypatch):
    snap = tmp_path / "snap.json"
    snap.write_text(paths.MCP_TOOLS_SNAPSHOT.read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setattr(paths, "MCP_TOOLS_SNAPSHOT", snap)
    tools = {k: {"description": "d", "inputSchema": {"properties": {"id": {}}}}
             for k in json.loads(snap.read_text(encoding="utf-8"))["tools"]}
    tools.pop("validate-persian-style-tool")
    tools["mcp__juniora-content-mcp__upload-file-tool"] = {"description": "new", "inputSchema": {}}
    f = tmp_path / "tools.json"
    f.write_text(json.dumps(tools), encoding="utf-8")
    diff = maint.mcp_diff_file(f)
    assert diff["added"] == ["upload-file-tool"] and diff["removed"] == ["validate-persian-style-tool"]
    assert diff["changed"] == []                       # first schema capture is not a change
    assert any("persian-style" in p for p in diff["impact"]["validate-persian-style-tool"])
    assert maint.mcp_accept(f) == len(tools)
    assert "upload-file-tool" in json.loads(snap.read_text(encoding="utf-8"))["tools"]


def test_mcp_resources_diff(tmp_path, monkeypatch):
    old = tmp_path / "old"
    old.mkdir()
    (old / "a.md").write_text("x\ny\n", encoding="utf-8")
    (old / "b.md").write_text("b\n", encoding="utf-8")
    new = tmp_path / "new"
    new.mkdir()
    (new / "a.md").write_text("x\nz\n", encoding="utf-8")
    (new / "c.md").write_text("c\n", encoding="utf-8")
    monkeypatch.setattr(paths, "MCP_RESOURCES_DIR", old)
    d = maint.resources_diff(new)
    assert d == {"added": ["c.md"], "removed": ["b.md"], "changed": [{"file": "a.md", "lines_added": 1, "lines_removed": 1}]}
