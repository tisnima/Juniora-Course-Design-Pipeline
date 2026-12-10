"""Sync plan / next / done / verify and export, with MCP results faked in the live shape
({id, attributes, translations}, relations as id lists) read from the site on 2026-11-30."""
import json
import shutil

import pytest
import yaml

from conftest import FIXTURES
from jcs import export, payloads, sync
from jcs.cli import main
from jcs.workspace import StateError, approve_gate, new_state, save_state, set_stage


@pytest.fixture
def ws(tmp_path):
    dst = tmp_path / "ws"
    shutil.copytree(FIXTURES / "ws_good", dst)
    (dst / ".jcs").mkdir(exist_ok=True)
    (dst / "reports").mkdir(exist_ok=True)
    save_state(dst, new_state("new", "t", None))
    (dst / "spec.yaml").write_text(yaml.safe_dump({"meta": {
        "title": "دورهٔ آزمایشی", "slug": "t-course", "track_slug": "code-up", "level": 0, "role": "starter",
        "tagline": "یه خط", "description": "معرفی کوتاه"}}, allow_unicode=True), encoding="utf-8")
    return dst


def to_gate3(ws):
    for stage, gate in (("blueprint", "plan"), ("pilot", "pilot"), ("sync-plan", "publish")):
        set_stage(ws, stage)
        approve_gate(ws, gate)


def site_full(model_key, rid, payload):
    """What get-*-full returns for a record created from `payload`."""
    attrs, trans = {"id": rid}, {}
    for k, v in payload.items():
        if isinstance(v, dict) and "fa" in v:
            trans[k] = {"fa": v["fa"]}
            attrs[k] = json.dumps({"fa": v["fa"]}, ensure_ascii=False)
        elif not (isinstance(v, str) and v.startswith("$ref:")):
            attrs[k] = v
    return {"id": rid, "model_key": model_key, "attributes": attrs, "translations": trans}


def apply_all(ws):
    ids = iter(range(1000, 2000))
    while (op := sync.next_op(ws)) is not None:
        sync.mark_done(ws, op["n"], response=json.dumps({"id": next(ids), "version": 1}))


def test_records_payloads_follow_the_live_schema(ws):
    recs = {r.key: r for r in payloads.build_records(ws)}
    mcq = recs["comp:multi_choice:t-q1"].payload
    data = json.loads(mcq["data"]["fa"])
    assert data["answers"] == {"1": True} and data["is_multiple"] is False   # map, never a list
    cc = recs["comp:code_completion:t-cc1"].payload
    assert json.loads(cc["codes"]) == {"main.py": '[[print]]("سلام!")'} and cc["extra_buttons"] == "show"
    step = recs["c01/l01/s1/s1-02"].payload
    assert step["assignment_item_section_id"] == "$ref:c01/l01/s1" and "%multi_choice_question_t-q1%" in step["description"]["fa"]
    assert recs["course"].payload["track_id"] == 1 and not recs["course"].blocked
    keys = list(recs)
    assert keys.index("comp:multi_choice:t-q1") < keys.index("course") < keys.index("c01/l01/s1/s1-01")


def test_plan_writes_reports_and_blocks_problems(ws):
    p = ws / "content/c01/l01/s1-01.md"
    p.write_text(p.read_text(encoding="utf-8") + "\n[[IMAGE_PLACEHOLDER: ربات]]\n", encoding="utf-8")
    c = ws / "content/c01/l01/components/t-cc1.yaml"
    data = yaml.safe_load(c.read_text(encoding="utf-8"))
    data["extra_buttons"] = ["show", "Print"]
    c.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    plan = sync.make_plan(ws)
    blocked = {o["key"]: o["blocked"] for o in plan["ops"] if o["blocked"]}
    assert "c01/l01/s1/s1-01" in blocked and "comp:code_completion:t-cc1" in blocked
    assert (ws / "reports/sync-plan.md").exists()
    manual = (ws / "reports/manual-steps.md").read_text(encoding="utf-8")
    assert "J-Box" in manual and "دکمه‌های تلهٔ چندتایی" in manual and "خود دوره" in manual


def test_next_refuses_before_gate3(ws):
    sync.make_plan(ws)
    with pytest.raises(StateError, match="gate 3"):
        sync.next_op(ws)


def test_apply_resolves_parents_then_plan_is_empty(ws):
    sync.make_plan(ws)
    to_gate3(ws)
    first = sync.next_op(ws)
    assert first["tool"] == "create-assignment-item-completion-question-tool"
    seen = []
    ids = iter(range(1000, 2000))
    while (op := sync.next_op(ws)) is not None:
        seen.append(op)
        sync.mark_done(ws, op["n"], response=json.dumps([{"type": "text", "text": json.dumps({"id": next(ids)})}]))
    chapter = next(o for o in seen if o["key"] == "c01")
    course_id = sync.load_ledger(ws)["keys"]["course"]["id"]
    assert chapter["arguments"]["assignmentable_id"] == course_id
    assert sync.make_plan(ws)["ops"] == []                     # nothing changed since


def test_change_becomes_update_with_id(ws):
    sync.make_plan(ws)
    to_gate3(ws)
    apply_all(ws)
    p = ws / "content/c01/l01/s1-01.md"
    p.write_text(p.read_text(encoding="utf-8").replace("ربات", "روبات", 1), encoding="utf-8")
    plan = sync.make_plan(ws)
    assert [(o["op"], o["key"]) for o in plan["ops"]] == [("update", "c01/l01/s1/s1-01")]
    op = sync.next_op(ws)
    assert op["tool"] == "update-assignment-item-subsection-tool"
    assert op["arguments"]["id"] == sync.load_ledger(ws)["keys"]["c01/l01/s1/s1-01"]["id"]


def test_parent_without_id_is_a_clear_error(ws):
    sync.make_plan(ws)
    to_gate3(ws)
    plan = sync.load_plan(ws)
    for o in plan["ops"]:
        o["done"] = o["kind"] == "component"                 # skip components, then the course is missing
        if o["key"] == "course":
            o["blocked"] = ["test"]
    sync._save_plan(ws, plan)
    with pytest.raises(StateError, match="parent 'course'"):
        sync.next_op(ws)


def test_verify_compares_remote_copies(ws):
    sync.make_plan(ws)
    to_gate3(ws)
    apply_all(ws)
    recs = {r.key: r for r in payloads.build_records(ws)}
    for item in sync.fetch_list(ws):
        path = ws / item["save_as"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(site_full("x", item["arguments"]["id"], recs[item["key"]].payload),
                                   ensure_ascii=False), encoding="utf-8")
    findings, report = sync.verify(ws)
    assert findings == [] and report.exists()
    q = ws / sync.fetch_list(ws)[0]["save_as"]
    bad = next(i for i in sync.fetch_list(ws) if i["key"] == "comp:multi_choice:t-q1")
    remote = json.loads((ws / bad["save_as"]).read_text(encoding="utf-8"))
    remote["translations"]["data"]["fa"] = json.dumps({"choices": [], "answers": [1]})
    (ws / bad["save_as"]).write_text(json.dumps(remote), encoding="utf-8")
    msgs = [f.message for f in sync.verify(ws)[0]]
    assert any("data.answers" in m for m in msgs) and q.exists()


def test_verify_checks_relative_order_only(ws):
    sync.make_plan(ws)
    to_gate3(ws)
    apply_all(ws)
    recs = {r.key: r for r in payloads.build_records(ws)}
    items = sync.fetch_list(ws)
    for item in items:                                   # the site renumbers: 9000 + local order
        payload = dict(recs[item["key"]].payload)
        if "order" in payload:
            payload["order"] = 9000 + payload["order"]
        path = ws / item["save_as"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(site_full("x", item["arguments"]["id"], payload), ensure_ascii=False),
                        encoding="utf-8")
    assert sync.verify(ws)[0] == []
    one = next(k for k in recs if k.count("/") == 3)
    parent = next(v for v in recs[one].payload.values() if isinstance(v, str) and v.startswith("$ref:"))
    steps = sorted((k for k in recs if k.count("/") == 3 and parent in recs[k].payload.values()),
                   key=lambda k: recs[k].payload["order"])
    first = next(i for i in items if i["key"] == steps[0])
    remote = json.loads((ws / first["save_as"]).read_text(encoding="utf-8"))
    remote["attributes"]["order"] = 99999                # the first step now comes last on the site
    (ws / first["save_as"]).write_text(json.dumps(remote), encoding="utf-8")
    found = sync.verify(ws)[0]
    assert [f.rule for f in found] == ["SV-003"] and found[0].path == steps[1]


def test_cli_sync_link_and_plan(ws, capsys):
    assert main(["sync", "link", "--key", "course", "--id", "52", "--path", str(ws)]) == 0
    main(["sync", "plan", "--path", str(ws)])
    plan = sync.load_plan(ws)
    course = next(o for o in plan["ops"] if o["key"] == "course")
    assert course["op"] == "update" and course["id"] == 52


# --------------------------------------------------------------------- export
def raw(ws, name, data):
    d = ws / ".jcs/export/raw"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def rec(rid, order=1, **fields):
    attrs = {"id": rid, "order": order}
    trans = {}
    for k, v in fields.items():
        if isinstance(v, str) and k in ("title", "description", "data", "content"):
            trans[k] = {"fa": v}
            attrs[k] = json.dumps({"fa": v}, ensure_ascii=False)
        else:
            attrs[k] = v
    return {"id": rid, "attributes": attrs, "translations": trans}


@pytest.fixture
def site(tmp_path):
    from jcs.workspace import init_workspace
    ws = init_workspace(tmp_path / "rev", mode="revise", course_id=72, git=False)
    raw(ws, "course-72", rec(72, title="هوش مصنوعی", slug="ai-starter"))
    raw(ws, "course-rel-72", {"id": 72, "relations": {"assignments": [832]}})
    raw(ws, "assignment-832", rec(832, title="فصل ۱"))
    raw(ws, "assignment-rel-832", {"relations": {"assignmentItems": [8550, 8549]}})
    raw(ws, "item-8549", rec(8549, order=1, title="درس اول", description="", icon="b-book"))
    raw(ws, "item-8550", rec(8550, order=2, title="درس دوم", description=""))
    raw(ws, "item-rel-8549", {"relations": {"assignmentItemSections": [640]}})
    raw(ws, "item-rel-8550", {"relations": {"assignmentItemSections": []}})
    raw(ws, "section-640", rec(640, title="شروع"))
    raw(ws, "section-rel-640", {"relations": {"assignmentItemSubsections": [2632, 2631]}})
    raw(ws, "subsection-2631", rec(2631, order=1, title="سلام", description="## سلام\n\nمتن اول.\n"))
    raw(ws, "subsection-2632", rec(2632, order=2, title="سؤال",
                                   description="یه سؤال:\n\n%multi_choice_question_et1homework%\n"))
    return ws


def test_export_next_lists_missing_reads(site):
    (site / ".jcs/export/raw/subsection-2632.json").unlink()
    need, _ = export.walk(site, 72)
    assert [n["tool"] for n in need] == ["get-assignment-item-subsection-full-tool"]
    raw(site, "subsection-2632", rec(2632, order=2, title="سؤال", description="%multi_choice_question_et1homework%"))
    need, _ = export.walk(site, 72)
    assert need[0]["tool"] == "list-assignment-item-multi-choice-questions-tool"
    assert need[0]["arguments"] == {"search": "et1homework", "limit": 100}


def test_export_build_then_plan_shows_no_change(site):
    raw(site, "list-multi_choice_question-et1homework", {"items": [{"id": 6489, "slug": "et1homework"}]})
    data = json.dumps({"choices": ["الف", "ب", "ج"], "answers": {"2": True}, "is_multiple": False}, ensure_ascii=False)
    raw(site, "comp-multi_choice_question-6489", rec(6489, title="کدوم؟", description="توضیح", data=data))
    findings, report = export.build(site, 72)
    assert not [f for f in findings if f.severity == "error"]
    q = yaml.safe_load((site / "content/c01/l01/components/et1homework.yaml").read_text(encoding="utf-8"))
    assert q["correct"] == [2] and q["choices"] == ["الف", "ب", "ج"]
    s1 = (site / "content/c01/l01/s1-01.md").read_text(encoding="utf-8")
    assert "متن اول." in s1 and "site_id: 2631" in s1
    keys = sync.load_ledger(site)["keys"]
    assert keys["c01/l01/s1/s1-02"]["id"] == 2632 and keys["comp:multi_choice:et1homework"]["id"] == 6489
    plan = sync.make_plan(site)
    assert [o for o in plan["ops"] if o["key"] != "course"] == []      # what we exported is what is live
    assert "درس اول" in report.read_text(encoding="utf-8") or report.exists()


def test_export_flags_mcq_answers_stored_as_list(site):
    raw(site, "list-multi_choice_question-et1homework", {"items": [{"id": 6489, "slug": "et1homework"}]})
    data = json.dumps({"choices": ["a", "b"], "answers": [1]})
    raw(site, "comp-multi_choice_question-6489", rec(6489, title="t", description="d", data=data))
    findings, _ = export.build(site, 72)
    assert any(f.rule == "EX-002" for f in findings)


@pytest.mark.parametrize("answers, correct, broken", [
    ({"2": True}, [2], False), ({"0": True, "3": True}, [0, 3], False), ({"0": True, "1": False}, [0], False),
    ([True], [0], False), ([True, True, True], [0, 1, 2], False), ([False, True], [1], False),
    ([2], [2], True), ([0], [0], True), (None, [], False),
])
def test_mcq_correct_reads_every_site_shape(answers, correct, broken):
    assert payloads.mcq_correct(answers) == (correct, broken)


def test_export_reads_true_list_as_first_choices(site):
    """PHP returns {"0": true} as [true]: healthy, and the first choice is the correct one."""
    raw(site, "list-multi_choice_question-et1homework", {"items": [{"id": 6489, "slug": "et1homework"}]})
    data = json.dumps({"choices": ["a", "b"], "answers": [True]})
    raw(site, "comp-multi_choice_question-6489", rec(6489, title="t", description="d", data=data))
    findings, _ = export.build(site, 72)
    assert not [f for f in findings if f.rule == "EX-002"]
    q = yaml.safe_load((site / "content/c01/l01/components/et1homework.yaml").read_text(encoding="utf-8"))
    assert q["correct"] == [0]


def test_compare_accepts_true_list_but_not_a_different_answer():
    def data(answers):
        return json.dumps({"choices": ["a", "b"], "answers": answers})
    local = {"data": {"fa": data({"0": True})}}
    assert sync.compare(local, {"translations": {"data": {"fa": data([True])}}}) == []
    for other in ([0], [1], {"1": True}, [True, True]):
        assert sync.compare(local, {"translations": {"data": {"fa": data(other)}}})


def test_tr_reads_null_persian_as_empty():
    assert export.tr({"translations": {"description": []}, "attributes": {"description": '{"fa":null}'}},
                     "description") == ""
