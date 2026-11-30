"""The critic review loop: files, validation, the stop rule, the QA report."""
import shutil

import pytest
import yaml

from conftest import FIXTURES
from jcs import review
from jcs.cli import main
from jcs.report import lesson_statuses, qa_report

LESSON = "c01/l01"
TYPES = {"multi_choice", "code_completion", "completion"}
SCORES = {"pedagogy": ["alignment", "sequencing", "cognitive_load"], "language": ["register", "clarity", "correctness"],
          "accuracy": ["correctness", "consistency"], "engagement": ["hooks", "variety", "momentum"],
          "learner": ["clarity_for_age", "no_stuck_points", "session_fit"], "cc-breaker": [], "question-breaker": []}
FIRST_ITEM = {"pedagogy": "PED-01", "language": "LANG-01", "accuracy": "ACC-01", "engagement": "ENG-01",
              "learner": "SIM-02", "cc-breaker": "CCB-01", "question-breaker": "QB-01"}


@pytest.fixture
def ws(tmp_path):
    dst = tmp_path / "ws"
    shutil.copytree(FIXTURES / "ws_good", dst)
    return dst


def write_critics(ws, n, score=5, issue_for=None, severity="blocker", personas=None):
    d = review.lesson_dir(ws, LESSON) / f"r{n}"
    d.mkdir(parents=True, exist_ok=True)
    for critic, dims in SCORES.items():
        data = {"critic": critic, "lesson": LESSON, "round": n, "scores": {k: score for k in dims}, "issues": []}
        if critic == issue_for:
            data["issues"] = [{"id": "x1", "checklist": FIRST_ITEM[critic], "severity": severity,
                               "where": "content/c01/l01/s1-02.md:3", "evidence": "e", "suggestion": "s"}]
        else:
            data["note"] = "checked every step; nothing wrong"
        if critic == "learner" and personas:
            data["personas"] = personas
        (d / f"{critic}.yaml").write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return d


def st(ws):
    return review.status(ws, LESSON, TYPES, machine_errors=0)


def test_required_critics_depend_on_components():
    assert review.required_critics({"multi_choice"}) == list(review.REVIEWERS) + ["question-breaker"]
    assert review.required_critics(set()) == list(review.REVIEWERS)
    assert "cc-breaker" in review.required_critics({"code_completion"})


def test_not_started_then_missing_critics(ws):
    assert st(ws).verdict == "NOT_STARTED"
    n, d, critics = review.new_round(ws, LESSON, TYPES)
    assert n == 1 and d.is_dir() and len(critics) == 7
    assert st(ws).verdict == "NEEDS_CRITICS"


def test_clean_round_passes(ws):
    write_critics(ws, 1)
    assert st(ws).verdict == "PASS"
    assert review.status(ws, LESSON, TYPES, machine_errors=2).verdict == "NEXT_ROUND"


def test_low_score_needs_next_round(ws):
    write_critics(ws, 1, score=3)
    assert st(ws).verdict == "NEXT_ROUND"


def test_hard_issue_flow_response_arbiter_next_round(ws):
    d = write_critics(ws, 1, issue_for="pedagogy")
    assert st(ws).verdict == "NEEDS_RESPONSES"
    (d / "responses.yaml").write_text("round: 1\nresponses:\n  - {issue: pedagogy/x1, action: rejected, note: rule}\n",
                                      encoding="utf-8")
    assert st(ws).verdict == "NEEDS_ARBITER"
    (d / "arbiter.yaml").write_text("round: 1\nrulings:\n  - {issue: pedagogy/x1, ruling: dismiss, note: ok}\n",
                                    encoding="utf-8")
    assert st(ws).verdict == "PASS"                       # dismissed: nothing hard left
    (d / "arbiter.yaml").write_text("round: 1\nrulings:\n  - {issue: pedagogy/x1, ruling: uphold, note: no}\n",
                                    encoding="utf-8")
    assert st(ws).verdict == "NEXT_ROUND"


def test_fixed_issue_needs_a_fresh_round_and_escalates_at_three(ws):
    for n in (1, 2, 3):
        d = write_critics(ws, n, issue_for="accuracy", severity="major")
        (d / "responses.yaml").write_text(
            f"round: {n}\nresponses:\n  - {{issue: accuracy/x1, action: fixed, note: done}}\n", encoding="utf-8")
        assert st(ws).verdict == ("ESCALATE" if n == 3 else "NEXT_ROUND")


def test_minor_issue_does_not_block(ws):
    write_critics(ws, 1, issue_for="language", severity="minor")
    assert st(ws).verdict == "PASS"


def test_validation_catches_bad_files(ws):
    d = write_critics(ws, 1)
    (d / "pedagogy.yaml").write_text("critic: pedagogy\nscores: {alignment: 9}\nissues:\n  - {id: a, checklist: LANG-01, severity: huge}\n",
                                     encoding="utf-8")
    (d / "responses.yaml").write_text("responses:\n  - {issue: nope/1, action: maybe}\n", encoding="utf-8")
    msgs = [f.message for f in review.validate_round(ws, LESSON, 1)]
    assert any("1-5" in m for m in msgs) and any("not a pedagogy item" in m for m in msgs)
    assert any("severity" in m for m in msgs) and any("unknown issue" in m for m in msgs)
    assert st(ws).verdict == "NEEDS_CRITICS"


def test_every_checklist_id_is_unique_and_critics_have_agents():
    from conftest import PLUGIN
    cl = review.checklists()
    ids = [i["id"] for c in cl["critics"].values() for i in c["items"]]
    assert len(ids) == len(set(ids))
    agents = {"pedagogy": "reviewer-pedagogy", "language": "reviewer-language", "accuracy": "reviewer-accuracy",
              "engagement": "reviewer-engagement", "learner": "learner-simulator", "cc-breaker": "cc-breaker",
              "question-breaker": "question-breaker"}
    assert set(cl["critics"]) == set(agents)
    for critic, agent in agents.items():
        text = (PLUGIN / "agents" / f"{agent}.md").read_text(encoding="utf-8")
        assert f"{critic}.yaml" in text


def test_qa_report_lists_escalations_and_low_first_try(ws):
    write_critics(ws, 1, personas=[{"persona": "young-learner", "first_try": {"t-cc1": 0.4}}])
    md = qa_report(ws).read_text(encoding="utf-8")
    assert "PASS: 1" in md and "`t-cc1` در `c01/l01`: 40%" in md


def test_cli_review_commands(ws, capsys):
    assert main(["review", "new-round", LESSON, "--path", str(ws)]) == 0
    assert "question-breaker" in capsys.readouterr().out
    assert main(["review", "status", "--path", str(ws)]) == 0
    assert "NEEDS_CRITICS" in capsys.readouterr().out
    assert [s.verdict for s in lesson_statuses(ws)] == ["NEEDS_CRITICS"]
    assert main(["report", "qa", "--path", str(ws)]) == 0
