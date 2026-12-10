import copy

import pytest
import yaml

from conftest import FIXTURES
from jcs.blueprint import RULES, check, churn_risk, render_markdown, walk


def load(name):
    return yaml.safe_load((FIXTURES / name).read_text(encoding="utf-8"))


BP = load("blueprint_good.yaml")
SPEC = load("spec_good.yaml")


def lesson(bp, lid):
    return next(le for le in bp["chapters"][0]["lessons"] if le["id"] == lid)


def step(bp, lid, sid, tid):
    se = next(s for s in lesson(bp, lid)["sections"] if s["id"] == sid)
    return next(t for t in se["steps"] if t["id"] == tid)


def rules(bp, spec=SPEC):
    return {(f.rule, f.severity) for f in check(bp, spec)}


def test_good_blueprint_is_clean():
    assert check(BP, SPEC) == []
    assert len(walk(BP)) == 36


# --- mutators: each returns (bp, spec) -------------------------------------------
def m001(bp, spec):
    del bp["course"]["title"]


def m002(bp, spec):
    step(bp, "l01", "s1", "s1-04")["component"]["slug"] = step(bp, "l01", "s1", "s1-02")["component"]["slug"]


def m003(bp, spec):
    lesson(bp, "l03")["sections"][1]["steps"] = lesson(bp, "l03")["sections"][1]["steps"][:2]


def m004(bp, spec):
    extra = copy.deepcopy(lesson(bp, "l03"))
    extra["id"] = "l04"
    for se in extra["sections"]:
        for st in se["steps"]:
            if "component" in st:
                st["component"]["slug"] += "-x"
    bp["chapters"][0]["lessons"].append(extra)


def m005(bp, spec):
    lesson(bp, "l01")["minutes"] = 25


def m006(bp, spec):
    for le in bp["chapters"][0]["lessons"]:
        for se in le["sections"]:
            for st in se["steps"]:
                if st.get("component", {}).get("outcome") == "O2":
                    st["component"]["outcome"] = "O1"


def m007(bp, spec):
    step(bp, "l01", "s1", "s1-02")["component"]["assesses"] = ["input"]


def m008(bp, spec):
    spec["components"]["max"]["multi_choice"] = 2


def m009(bp, spec):
    spec["meta"]["role"], spec["meta"]["level"] = "main", 1   # isolate R4 from the starter rule
    step(bp, "l01", "s1", "s1-02")["component"]["type"] = "problem"
    spec["components"]["max"]["problem"] = 5


def m010(bp, spec):
    step(bp, "l02", "s1", "s1-01")["media"] = {"type": "video", "duration_sec": 60}


def m011(bp, spec):
    del lesson(bp, "l01")["next_hook"]


def m012(bp, spec):
    spec["targets"]["new_concepts_per_lesson_max"] = 1


def m013(bp, spec):
    lesson(bp, "l01")["sections"][0]["title"] = "سرفصل‌های دوره"


def m014(bp, spec):
    lesson(bp, "l02")["kind"] = "exercise"


def m015(bp, spec):
    step(bp, "l01", "s1", "s1-02")["component"]["type"] = "interactive"
    step(bp, "l01", "s2", "s2-04")["component"]["type"] = "interactive"
    spec["components"]["max"]["interactive"] = 5


def m016(bp, spec):
    lesson(bp, "l03")["kind"] = "project"
    for se in lesson(bp, "l03")["sections"]:
        for st in se["steps"]:
            st.pop("component", None)


def m017(bp, spec):
    bp["concepts"].append({"id": "comment", "fa": "توضیح در کد"})
    step(bp, "l03", "s2", "s2-06")["teaches"] = ["comment"]


def m018(bp, spec):
    bp["fit"]["leads_to"] = "no-such-course"


def m019(bp, spec):
    step(bp, "l03", "s2", "s2-06")["teaches"] = ["loop"]


def m020(bp, spec):
    spec["structure"]["lessons_per_chapter"] = [4]


def m021(bp, spec):
    spec["inputs"] = [{"file": "inputs/logo.png", "kind": "image", "use": "embed", "about": "لوگو"}]


def m022(bp, spec):
    step(bp, "l03", "s2", "s2-06")["media"] = {"type": "image", "source": "inputs/nope.png"}


def m023(bp, spec):
    step(bp, "l03", "s2", "s2-06")["media"] = {"type": "audio"}


def m024(bp, spec):
    bp["pilot"] = ["c09/l09"]


def m025(bp, spec):                      # «می‌سازی» but only multiple choice in the lesson
    le = bp["chapters"][0]["lessons"][0]
    for se in le["sections"]:
        for st in se["steps"]:
            if isinstance(st.get("component"), dict):
                st["component"]["type"] = "multi_choice"


CASES = [
    ("BP-001", "error", m001), ("BP-002", "error", m002), ("BP-003", "warning", m003),
    ("BP-004", "error", m004), ("BP-005", "warning", m005), ("BP-006", "error", m006),
    ("BP-007", "error", m007), ("BP-008", "error", m008), ("BP-009", "error", m009),
    ("BP-010", "error", m010), ("BP-011", "warning", m011), ("BP-012", "warning", m012),
    ("BP-013", "error", m013), ("BP-014", "error", m014), ("BP-015", "warning", m015),
    ("BP-016", "warning", m016), ("BP-017", "warning", m017), ("BP-018", "error", m018),
    ("BP-019", "error", m019), ("BP-020", "warning", m020), ("BP-021", "warning", m021),
    ("BP-022", "error", m022), ("BP-023", "warning", m023), ("BP-024", "error", m024),
    ("BP-025", "warning", m025),
]


@pytest.mark.parametrize("rule,severity,mutate", CASES, ids=[c[0] for c in CASES])
def test_each_rule_fires(rule, severity, mutate):
    bp, spec = copy.deepcopy(BP), copy.deepcopy(SPEC)
    mutate(bp, spec)
    assert (rule, severity) in rules(bp, spec)


def test_every_rule_has_a_case():
    assert {c[0] for c in CASES} == set(RULES)


def test_teach_then_ask_in_same_step_is_allowed():
    bp = copy.deepcopy(BP)
    st = step(bp, "l01", "s1", "s1-01")
    st["component"] = {"type": "multi_choice", "slug": "same-step-q", "assesses": ["print"], "outcome": "O1"}
    assert ("BP-007", "error") not in rules(bp)


def test_long_video_outside_safe_zone_blocked():
    bp = copy.deepcopy(BP)
    step(bp, "l02", "s2", "s2-03")["media"]["duration_sec"] = 240
    assert ("BP-010", "error") in rules(bp)


def test_render_contains_matrix_and_risk():
    md = render_markdown(BP, SPEC, [])
    assert "ماتریس هدف" in md and "O2" in md and "پرریسک" in md
    top = churn_risk(BP)[0]
    assert top[1] == "c01/l01/s1/s1-01"


def test_template_parses_and_flags_placeholders():
    from conftest import PLUGIN
    tpl = yaml.safe_load((PLUGIN / "templates" / "blueprint.yaml").read_text(encoding="utf-8"))
    findings = check(tpl, SPEC)
    assert any(f.rule == "BP-001" and "placeholder" in f.message for f in findings)
    # the template's shape itself must be valid: no id/format/opener errors
    assert not [f for f in findings if f.rule == "BP-002"]


def test_lint_ignore():
    bp = copy.deepcopy(BP)
    lesson(bp, "l01")["minutes"] = 25
    bp["lint_ignore"] = ["BP-005"]
    assert not any(r == "BP-005" for r, _ in rules(bp))


def test_placed_embedded_input_is_clean():
    bp, spec = copy.deepcopy(BP), copy.deepcopy(SPEC)
    spec["inputs"] = [{"file": "inputs/logo.png", "kind": "image", "use": "embed", "about": "لوگو"}]
    step(bp, "l03", "s2", "s2-06")["media"] = {"type": "image", "source": "inputs/logo.png"}
    assert not {r for r, _ in rules(bp, spec)} & {"BP-021", "BP-022"}


def test_pilot_default_is_first_lesson_and_choice_is_kept():
    from jcs.blueprint import pilot_lessons, render_markdown
    bp, spec = copy.deepcopy(BP), copy.deepcopy(SPEC)
    first = f"{bp['chapters'][0]['id']}/{bp['chapters'][0]['lessons'][0]['id']}"
    assert pilot_lessons(bp) == [first]
    assert "(پیش‌فرض: درس اول)" in render_markdown(bp, spec, [])
    last = f"{bp['chapters'][-1]['id']}/{bp['chapters'][-1]['lessons'][-1]['id']}"
    bp["pilot"] = [first, last]
    assert pilot_lessons(bp) == [first, last]
    assert "BP-024" not in {r for r, _ in rules(bp, spec)}
    assert f"**{first}، {last}**" in render_markdown(bp, spec, [])
    bp["pilot"] = [first] * 4
    assert ("BP-024", "warning") in rules(bp, spec)


def test_hook_saying_tomorrow_is_flagged_and_old_key_still_read():
    bp, spec = copy.deepcopy(BP), copy.deepcopy(SPEC)
    le = lesson(bp, "l01")
    le["tomorrow_hook"] = le.pop("next_hook")               # old workspaces
    assert ("BP-011", "warning") not in rules(bp, spec)
    le["tomorrow_hook"] = "فردا ربات حرف می‌زنه"
    assert ("BP-011", "warning") in rules(bp, spec)


def test_render_uses_platform_words_and_course_label():
    from jcs.blueprint import render_markdown
    bp, spec = copy.deepcopy(BP), copy.deepcopy(SPEC)
    bp["fit"]["leads_to"] = "web-1"
    md = render_markdown(bp, spec, [])
    assert "گام" not in md and "فردا" not in md
    assert "زیربخش" in md and "قلاب درس بعد" in md
    assert "وب‌آپ · سطح ۱ (`web-1`)" in md


def test_no_next_course_is_fine_and_rendered_as_none():
    from jcs.blueprint import render_markdown
    bp, spec = copy.deepcopy(BP), copy.deepcopy(SPEC)
    del bp["fit"]["leads_to"]
    spec["narrative_engagement"]["conversion"]["target_course_slug"] = ""
    assert "BP-018" not in {r for r, _ in rules(bp, spec)}
    assert "دورهٔ بعدی: پیشنهاد نمی‌شه" in render_markdown(bp, spec, [])
