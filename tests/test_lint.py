"""jcs lint / jcs test / scaffold / pilot report on a small, fully valid lesson (fixtures/ws_good)."""
import shutil

import pytest
import yaml

from conftest import FIXTURES
from jcs.lint import RULES as LINT_RULES, lint_workspace
from jcs.testrun import RULES as TEST_RULES, check_cc, test_workspace as run_tests

Z = "‌"
LESSON = "content/c01/l01"


@pytest.fixture
def ws(tmp_path):
    dst = tmp_path / "ws"
    shutil.copytree(FIXTURES / "ws_good", dst)
    return dst


def step(ws, sid):
    return ws / LESSON / f"{sid}.md"


def edit_step(ws, sid, old, new):
    p = step(ws, sid)
    text = p.read_text(encoding="utf-8")
    assert old in text, (sid, old)
    p.write_text(text.replace(old, new, 1), encoding="utf-8")


def comp(ws, slug):
    return ws / LESSON / "components" / f"{slug}.yaml"


def edit_comp(ws, slug, **changes):
    p = comp(ws, slug)
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    for k, v in changes.items():
        if v is None:
            data.pop(k, None)
        else:
            data[k] = v
    p.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


def rules(ws):
    return {(f.rule, f.severity) for f in lint_workspace(ws)}


def test_fixture_is_clean(ws):
    assert lint_workspace(ws) == []
    assert run_tests(ws) == []


# ---- one bad case per lint rule ------------------------------------------------
def b_ls001(ws): step(ws, "s1-04").unlink()
def b_ls002(ws): edit_step(ws, "s1-02", "id: s1-02", "id: s9-99")
def b_ls003(ws): edit_step(ws, "s1-02", "\n\n%multi_choice_question_t-q1%", "\n%multi_choice_question_t-q1%")
def b_ls004(ws): edit_step(ws, "s1-02", "%multi_choice_question_t-q1%\n", "%multi_choice_question_t-q1%\n\nیه جملهٔ دیگه.\n")
def b_ls005(ws): edit_step(ws, "s1-02", "t-q1%", "t-q9%")
def b_ls006(ws): edit_step(ws, "s1-03", "%code_completion_question_t-cc1%", "")
def b_ls007(ws): edit_step(ws, "s1-02", "## کدوم درسته؟", "# کدوم درسته؟")
def b_ls008(ws): edit_step(ws, "s1-02", "## کدوم درسته؟", "## کدوم درسته؟\n\n<details><summary>راهنما</summary>")
def b_ls009(ws): edit_step(ws, "s1-02", "حالا ببینیم", "۵۰ % بچه‌ها حالا ببینیم")
def b_ls010(ws): edit_step(ws, "s1-02", "حالا ببینیم", "[[IMAGE_PLACEHOLDER: ربات]] حالا ببینیم")
def b_ls011(ws): edit_step(ws, "s1-01", "```python-editor", "```pyhton")
def b_ls012(ws):
    d = ws / "content/c01/l02/components"
    d.mkdir(parents=True)
    shutil.copy(comp(ws, "t-q1"), d / "t-q1.yaml")
def b_ll001(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا ببينيم")
def b_ll002(ws): edit_step(ws, "s1-02", "ببینیم یادت", "ببینیم میتونی یادت")
def b_ll003(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا — ببینیم")
def b_ll004(ws): edit_step(ws, "s1-02", "حالا ببینیم", 'حالا "ببینیم"')
def b_ll005(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا، و ببینیم")
def b_ll006(ws): edit_comp(ws, "t-q1", correct_answer_text="آفرین! 🎉")
def b_ll007(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا می‌توانید ببینیم")
def b_ll008(ws): edit_step(ws, "s1-02", "حالا ببینیم", "در این دنیای شگفت‌انگیز حالا ببینیم")
def b_ll009(ws): edit_step(ws, "s1-02", "حالا ببینیم", " ".join(["کلمه"] * 35) + " حالا ببینیم")
def b_ll010(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا 3 بار ببینیم")
def b_ll011(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا https://juniora.org رو ببینیم")
def b_ll012(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا مساله رو ببینیم")
def b_ll013(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا بلیط رو ببینیم")
def b_ll014(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا برنامه‌ی ربات رو ببینیم")
def b_ll015(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا خانهها رو ببینیم")
def b_ll016(ws): edit_step(ws, "s1-02", "حالا ببینیم", "حالا ‌ ببینیم")
def b_lx001(ws):
    bp = ws / "blueprint.yaml"
    data = yaml.safe_load(bp.read_text(encoding="utf-8"))
    data["chapters"][0]["lessons"].append({"id": "l02", "title": "دوم", "sections": []})
    bp.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
def b_lx002(ws):
    for s in ("x1", "x2"):
        data = {"type": "interactive", "slug": s, "title": "t", "choices": ["a", "b"], "contents": ["a", "b"]}
        (ws / LESSON / "components" / f"{s}.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
def b_lx003(ws):
    (ws / "spec.yaml").write_text(yaml.safe_dump({"components": {"max": {"completion": 0}}}), encoding="utf-8")
def b_lc001(ws): edit_comp(ws, "t-q1", title=None)
def b_lc002(ws): edit_comp(ws, "t-q1", correct=[0, 1])
def b_lc003(ws):
    for i in range(2, 6):
        d = ws / f"content/c01/l0{i}/components"
        d.mkdir(parents=True)
        data = yaml.safe_load(comp(ws, "t-q1").read_text(encoding="utf-8"))
        data["slug"] = f"t-q{i}"
        (d / f"t-q{i}.yaml").write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
def b_lc004(ws): edit_comp(ws, "t-cc1", extra_buttons=[])
def b_lc005(ws): edit_comp(ws, "t-c1", answers=[{"regex": "^2$", "positive": ["2"], "negative": []}])
def b_lc006(ws):
    data = {"type": "chatbot", "slug": "t-bot", "title": "ربات", "model": "m", "instructions": "سلام کن",
            "initial_message": "سلام", "messages_count_limit": 30}
    comp(ws, "t-bot").write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
def b_lc007(ws):
    data = {"type": "interactive", "slug": "t-int", "title": "چی فکر می‌کنی؟", "choices": ["الف", "ب", "ج"],
            "contents": ["یک"]}
    comp(ws, "t-int").write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
def b_lc008(ws):
    data = {"type": "web_preview", "slug": "t-wp", "title": "پیش‌نمایش", "path": "web-previews/t-wp/index.html"}
    comp(ws, "t-wp").write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")


LINT_CASES = [
    ("LS-001", "error", b_ls001), ("LS-002", "error", b_ls002), ("LS-003", "error", b_ls003),
    ("LS-004", "error", b_ls004), ("LS-005", "error", b_ls005), ("LS-006", "error", b_ls006),
    ("LS-007", "error", b_ls007), ("LS-008", "error", b_ls008), ("LS-009", "warning", b_ls009),
    ("LS-010", "warning", b_ls010), ("LS-011", "warning", b_ls011), ("LS-012", "error", b_ls012),
    ("LL-001", "error", b_ll001), ("LL-002", "error", b_ll002), ("LL-003", "error", b_ll003),
    ("LL-004", "warning", b_ll004), ("LL-005", "error", b_ll005), ("LL-006", "error", b_ll006),
    ("LL-007", "warning", b_ll007), ("LL-008", "warning", b_ll008), ("LL-009", "warning", b_ll009),
    ("LL-010", "warning", b_ll010), ("LL-011", "warning", b_ll011), ("LL-012", "error", b_ll012),
    ("LL-013", "warning", b_ll013), ("LL-014", "warning", b_ll014), ("LL-015", "warning", b_ll015),
    ("LL-016", "error", b_ll016),
    ("LC-001", "error", b_lc001), ("LC-002", "error", b_lc002), ("LC-003", "warning", b_lc003),
    ("LC-004", "error", b_lc004), ("LC-005", "error", b_lc005), ("LC-006", "error", b_lc006),
    ("LC-007", "error", b_lc007), ("LC-008", "error", b_lc008),
    ("LX-001", "error", b_lx001), ("LX-002", "warning", b_lx002), ("LX-003", "error", b_lx003),
]


@pytest.mark.parametrize("rule,severity,breaker", LINT_CASES, ids=[c[0] for c in LINT_CASES])
def test_each_lint_rule_fires(ws, rule, severity, breaker):
    breaker(ws)
    assert (rule, severity) in rules(ws)


def test_every_lint_rule_has_a_case():
    assert {c[0] for c in LINT_CASES} == set(LINT_RULES)


@pytest.mark.parametrize("word", ["میز", "میوه", "میانگین", "میلیون", "میکروسکوپ"])
def test_mi_nouns_are_not_flagged(ws, word):
    edit_step(ws, "s1-02", "حالا ببینیم", f"حالا {word} رو ببینیم")
    assert ("LL-002", "error") not in rules(ws)


def test_inline_code_and_tokens_are_masked(ws):
    edit_step(ws, "s1-02", "حالا ببینیم", 'حالا `print("سلام")` و `x = 3` رو ببینیم')
    assert not {r for r, _ in rules(ws)} & {"LL-004", "LL-010", "LS-009"}


# ---- jcs test ----------------------------------------------------------------------
def test_t001_broken_code_block(ws):
    edit_step(ws, "s1-01", 'print("سلام!")', 'print("سلام!"')
    assert any(f.rule == "T-001" and f.severity == "error" for f in run_tests(ws))


def test_t001_input_needs_stdin_comment(ws):
    edit_step(ws, "s1-01", 'print("سلام!")', 'name = input()\nprint(name)')
    assert any(f.rule == "T-001" and f.severity == "warning" for f in run_tests(ws))
    edit_step(ws, "s1-01", "```python-editor", "<!-- stdin: نیما -->\n```python-editor")
    assert not [f for f in run_tests(ws) if f.rule == "T-001"]


def test_t002_expected_output_mismatch(ws):
    edit_comp(ws, "t-cc1", expected_output="خداحافظ\n")
    assert any(f.rule == "T-002" for f in run_tests(ws))


def test_t003_swappable_blanks():
    c = {"cc_type": "python", "codes": {"main.py": "a = [[1]]\nb = [[1]]\nprint(a + b)"}, "extra_buttons": []}
    assert check_cc(c) == []  # identical buttons are not a second answer
    c = {"cc_type": "python", "codes": {"main.py": "print([[2]] + [[3]])"}, "extra_buttons": []}
    assert any("same result" in p for p in check_cc(c))   # 3 + 2 == 2 + 3: blanks are swappable (R19)


def test_t003_harmless_trap():
    c = {"cc_type": "python", "codes": {"main.py": "print([[abs]](3))"}, "extra_buttons": ["int"]}
    assert any("same result" in p or "changes nothing" in p for p in check_cc(c))


def test_t004_judge_two_test_rule(ws):
    j = ws / "judges" / "j1"
    (j / "test").mkdir(parents=True)
    (j / "solution.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    (j / "main.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")  # starter already solved: bad
    (j / "test" / "__init__.py").write_text("", encoding="utf-8")
    (j / "test" / "test_add.py").write_text(
        "import unittest\nfrom main import add\n\nclass T(unittest.TestCase):\n"
        "    def test_add(self):\n        self.assertEqual(add(2, 3), 5)\n", encoding="utf-8")
    found = [f for f in run_tests(ws) if f.rule == "T-004"]
    assert found and "already passes" in found[0].message
    (j / "main.py").write_text("def add(a, b):\n    pass\n", encoding="utf-8")
    assert not [f for f in run_tests(ws) if f.rule == "T-004"]


def test_t005_web_preview_static_checks(ws):
    d = ws / "web-previews" / "wp1"
    d.mkdir(parents=True)
    (d / "index.html").write_text('<html><script src="https://cdn.x/y.js"></script></html>', encoding="utf-8")
    msgs = [f.message for f in run_tests(ws) if f.rule == "T-005"]
    assert any("external" in m for m in msgs) and any("viewport" in m for m in msgs)


def test_every_test_rule_has_a_case():
    assert set(TEST_RULES) == {"T-001", "T-002", "T-003", "T-004", "T-005"}


# ---- scaffold + pilot report -----------------------------------------------------------
def test_scaffold_from_blueprint(tmp_path):
    from jcs.content import scaffold_lesson
    from jcs.workspace import init_workspace
    ws = init_workspace(tmp_path / "w", git=False)
    bp = yaml.safe_load((FIXTURES / "blueprint_good.yaml").read_text(encoding="utf-8"))
    written = scaffold_lesson(ws, bp, "c01", "l01")
    assert len(list((ws / "content/c01/l01").glob("s*-*.md"))) == 12
    assert (ws / "content/c01/l01/components/t-l01-multichoice-2.yaml").exists()
    assert scaffold_lesson(ws, bp, "c01", "l01") == []           # never overwrites by default
    assert written
    first = (ws / "content/c01/l01/s1-01.md").read_text(encoding="utf-8")
    assert "\n# " in first                                           # lesson title heading
    found = {f.rule for f in lint_workspace(ws, "c01/l01")}
    assert "LS-010" in found and "LS-001" not in found and "LS-006" not in found


def test_pilot_report_defaults_to_blueprint_pilot_and_takes_several(ws):
    import yaml
    from jcs.report import pilot_report
    md = pilot_report(ws).read_text(encoding="utf-8")                            # default: first lesson
    assert md.startswith("# درس نمونه") and "reports/preview/index.html" in md
    assert (ws / "reports" / "preview" / "c01-l01.html").exists()
    bp = yaml.safe_load((ws / "blueprint.yaml").read_text(encoding="utf-8"))
    bp["pilot"] = ["c01/l01", "c01/l01"]
    (ws / "blueprint.yaml").write_text(yaml.safe_dump(bp, allow_unicode=True), encoding="utf-8")
    md = pilot_report(ws).read_text(encoding="utf-8")
    assert md.count("## فصل ۱، درس ۱") == 2
    assert "| ۰ | ۰ |" in md


def test_pilot_report(ws):
    from jcs.report import pilot_report
    md = pilot_report(ws, "c01/l01").read_text(encoding="utf-8")
    assert "همه سبز" in md
    assert '✅ print("سلام")' in md                     # MCQ rendered with the correct choice marked
    assert "⟦____⟧" in md and "`show`" in md             # CC rendered with blanks and trap
    assert "دکمهٔ **اجرا**" in md                        # lesson text included


def test_academy_checks_leave_good_forms_alone():
    from jcs.persian import check
    good = ["برنامهٔ ربات", "خانه‌ای بزرگ", "خانه‌ها", "کوهها", "یه کلاس تازه", "اتاق و بلیت",
            "رئیس و مسئول", "میز", "`print(\"خانه ی\")`"]
    for text in good[:-1]:
        assert check(text) == [], text
    found = {r for r, _, _ in check("مسوول اطاق خانه‌ی ما خانه ای خانهها")}
    assert found == {"LL-012", "LL-013", "LL-014", "LL-015"}
    assert "«برنامهٔ»" in check(f"برنامه‌ی ربات")[0][2]


def test_code_runs_in_utf8_mode_whatever_the_windows_code_page():
    """CI's Windows runner uses cp1252: without -X utf8 a child's print("سلام") raises
    UnicodeEncodeError (-I ignores PYTHONIOENCODING). This must hold on any machine."""
    from jcs.testrun import run_python
    ok, out, err = run_python('import sys; print(sys.flags.utf8_mode); print(input())', stdin="نیما\n")
    assert ok, err
    assert out.split() == ["1", "نیما"]
