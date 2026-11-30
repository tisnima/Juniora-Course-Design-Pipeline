import copy

import pytest
import yaml

from conftest import FIXTURES, PLUGIN
from jcs import spec_lint
from jcs.spec_lint import RULES, check, load_context

CATALOG, CHARACTERS = load_context()


def good():
    return yaml.safe_load((FIXTURES / "spec_good.yaml").read_text(encoding="utf-8"))


def rules_of(spec):
    return {(f.rule, f.severity) for f in check(spec, CATALOG, CHARACTERS)}



DELETE = object()


def test_good_spec_is_clean():
    findings = check(good(), CATALOG, CHARACTERS)
    assert findings == [], [f.as_dict() for f in findings]


# (path, value, expected rule, expected severity): one bad fixture per rule
BAD = [
    ("meta.owner", DELETE, "SPEC-001", "error"),
    ("meta.role", "hero", "SPEC-002", "error"),
    ("structure.pilot", "درس اول", "SPEC-002", "error"),     # must be a list
    ("meta.slug", "Test Starter", "SPEC-003", "error"),
    ("meta.track_slug", "no-such-track", "SPEC-004", "error"),
    ("outcomes.abilities", [{"id": "O1", "text": "می‌تونه print بنویسه", "evidence": ["mcq"]}], "SPEC-005", "error"),
    ("outcomes.abilities.0.text", "با تابع print آشنا بشه", "SPEC-006", "error"),
    ("narrative_engagement.theme", "یه داستان جذاب", "SPEC-007", "warning"),
    ("targets.steps_total", 64, "SPEC-008", "error"),
    ("structure.minutes_per_lesson", 25, "SPEC-009", "warning"),
    ("targets.subsections_per_section", [1, 3], "SPEC-010", "warning"),
    ("targets.first_try_target", [0.3, 0.5], "SPEC-011", "warning"),
    ("components.judge", "python_judge", "SPEC-012", "error"),
    ("meta.mode", "revise", "SPEC-013", "error"),
    ("meta.title", "TODO", "SPEC-014", "error"),
    ("narrative_engagement.character", "blocky", "SPEC-015", "warning"),
    ("components.max.chatbot", 3, "SPEC-016", "warning"),
    ("meta.deadline", "1405/09/10", "SPEC-017", "error"),
    ("audience.age_min", 20, "SPEC-018", "error"),
    ("components.max.multi_choice", 0, "SPEC-019", "error"),
    ("narrative_engagement.conversion.target_course_slug", "no-such-course", "SPEC-020", "warning"),
    ("structure.lessons_per_chapter", [3, 3], "SPEC-021", "error"),
    ("structure.microlearning", False, "SPEC-022", "error"),
    ("pedagogy.assessment_policy.mcq_per_lesson", [3, 1], "SPEC-023", "error"),
    ("inputs", [{"file": "inputs/a.mp4", "kind": "video", "use": "embed", "about": "معرفی"}],
     "SPEC-024", "error"),                                   # embedded video without duration
    ("media.existing_videos", [{"url": "https://aparat.com/v/x"}], "SPEC-027", "warning"),
    ("inputs", [{"file": "inputs/a.mp4", "kind": "video", "use": "embed", "about": "معرفی",
                 "duration_sec": 300}], "SPEC-028", "warning"),
]
# rules that need the workspace folder (tested in test_inputs.py)
WS_RULES = {"SPEC-025", "SPEC-026"}


def _apply(spec, path, value):
    keys = path.split(".")
    node = spec
    for k in keys[:-1]:
        node = node[int(k)] if k.isdigit() else node[k]
    last = keys[-1]
    if value is DELETE:
        del node[last]
    else:
        node[int(last) if last.isdigit() else last] = value
    return spec


@pytest.mark.parametrize("path,value,rule,severity", BAD, ids=[b[2] for b in BAD])
def test_each_rule_fires(path, value, rule, severity):
    spec = _apply(copy.deepcopy(good()), path, value)
    assert (rule, severity) in rules_of(spec)


def test_every_rule_has_a_bad_fixture():
    assert {b[2] for b in BAD} | WS_RULES == set(RULES)


def test_lint_ignore_suppresses_rule():
    spec = _apply(good(), "structure.minutes_per_lesson", 25)
    spec["lint_ignore"] = ["SPEC-009"]
    assert "SPEC-009" not in {r for r, _ in rules_of(spec)}


def test_revise_mode_complete_is_clean():
    spec = good()
    spec["meta"]["mode"] = "revise"
    spec["revise"] = {"course_id": 37, "subtype": "fix", "scope": ["c01/l02"], "frozen": [],
                      "evidence": ["Metabase card 2917"], "hypothesis": "کاهش ریزش با اصلاح CC"}
    assert not [f for f in check(spec, CATALOG, CHARACTERS) if f.severity == "error"]


def test_persian_digits_count_as_numbers():
    spec = good()
    spec["narrative_engagement"]["theme"] = "یه داستان جذاب در ۳ قسمت"
    assert "SPEC-007" not in {r for r, _ in rules_of(spec)}


def test_template_parses_and_only_complains_about_placeholders():
    spec = yaml.safe_load((PLUGIN / "templates" / "spec.yaml").read_text(encoding="utf-8"))
    rules = {f.rule for f in check(spec, CATALOG, CHARACTERS)}
    assert "SPEC-014" in rules
    # structural rules must not fire on the shipped template
    assert not rules & {"SPEC-002", "SPEC-021", "SPEC-022", "SPEC-023"}


def test_render_gate0_page(tmp_path):
    import shutil
    from jcs.spec_lint import render_file
    shutil.copy(FIXTURES / "spec_good.yaml", tmp_path / "spec.yaml")
    (tmp_path / ".jcs").mkdir()
    (tmp_path / ".jcs" / "decisions.md").write_text(
        "# D\n- 2026-11-30 spec: سن ۹ تا ۱۳ (فرض)\n- 2026-11-30 gate blueprint: other\n",
        encoding="utf-8")
    md = render_file(tmp_path / "spec.yaml").read_text(encoding="utf-8")
    assert "استارتر آزمایشی پایتون" in md and "| O3 |" in md
    assert "0 خطا" in md and "0.7 تا 0.9" in md
    assert "سن ۹ تا ۱۳" in md and "gate blueprint" not in md   # only spec decisions are listed


def test_lint_file_reports_bad_yaml(tmp_path):
    p = tmp_path / "spec.yaml"
    p.write_text("meta: [unclosed", encoding="utf-8")
    assert spec_lint.lint_file(p)[0].rule == "SPEC-002"


def test_pilot_choice_is_valid_and_rendered():
    spec = good()
    spec["structure"]["pilot"] = ["درس اول", "c02/l01"]
    assert check(spec, CATALOG, CHARACTERS) == []
    assert "درس‌های pilot (گیت ۲): درس اول، c02/l01" in spec_lint.render_markdown(spec, [])


def test_no_next_course_is_clean_even_for_a_starter():
    spec = good()
    assert spec["meta"]["role"] == "starter"
    spec["narrative_engagement"]["conversion"] = {"target_course_slug": "", "cta": ""}
    assert check(spec, CATALOG, CHARACTERS) == []
    assert "دوره‌ی بعدی: پیشنهاد نمی‌شه" in spec_lint.render_markdown(spec, [])
