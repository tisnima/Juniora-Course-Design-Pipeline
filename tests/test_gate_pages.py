"""Gate pages for the human (0.12): plain Persian, questions first, and the phone preview."""
import re
import shutil

import pytest
import yaml

from conftest import FIXTURES


def load(name):
    return yaml.safe_load((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture
def ws(tmp_path):
    dst = tmp_path / "ws"
    shutil.copytree(FIXTURES / "ws_good", dst)
    return dst


def test_plan_page_starts_with_questions_and_hides_codes(tmp_path):
    from jcs.blueprint import render_plan
    (tmp_path / ".jcs").mkdir()
    (tmp_path / ".jcs" / "questions.yaml").write_text(yaml.safe_dump({"plan": [
        {"question": "۸ درس کافیه؟", "recommend": "آره", "why": "دوره‌های کوتاه‌تر بیشتر تموم می‌شن"}]},
        allow_unicode=True), encoding="utf-8")
    md = render_plan(load("blueprint_good.yaml"), load("spec_good.yaml"), [], tmp_path)
    assert md.index("چیزهایی که باید تو تصمیم بگیری") < md.index("دوره در یه نگاه")
    assert "۱. **۸ درس کافیه؟**" in md and "پیشنهاد من: آره (چون دوره‌های کوتاه‌تر" in md
    assert "«تأیید»" in md and "⭐ درس نمونه" in md
    # no internal ids, rule codes or the forbidden words on the page the human approves
    assert not re.search(r"\b(O\d|R\d+|SPEC-\d+|BP-\d+|c\d\d/l\d\d)\b", md)
    assert "گام" not in md and "فردا" not in md


def test_plan_page_without_questions_says_so(tmp_path):
    from jcs.blueprint import render_plan
    md = render_plan(load("blueprint_good.yaml"), load("spec_good.yaml"), [], tmp_path)
    assert "سؤال بازی نیست" in md


def test_publish_answer_needs_the_command(tmp_path):
    from jcs.gatepage import questions_block
    assert "`/jcs:approve publish`" in "\n".join(questions_block(tmp_path, "publish"))


def test_render_writes_plan_page_and_details(ws):
    from jcs.cli import main
    assert main(["blueprint", "render", str(ws / "blueprint.yaml")]) in (0, 1)
    assert (ws / "blueprint.md").read_text(encoding="utf-8").startswith("# طرح دوره:")
    assert "ماتریس هدف" in (ws / "reports" / "plan-details.md").read_text(encoding="utf-8")


def test_preview_is_interactive_and_self_contained(ws):
    from jcs.preview import build
    step = ws / "content" / "c01" / "l01" / "s1-01.md"
    step.write_text(step.read_text(encoding="utf-8") + "\n\nیه **متن** با `کد`.\n\n"
                    "[[IMAGE_PLACEHOLDER: یه ربات که دست تکون می‌ده]]\n", encoding="utf-8")
    index = build(ws)
    page = (ws / "reports" / "preview" / "c01-l01.html").read_text(encoding="utf-8")
    assert "c01-l01.html" in index.read_text(encoding="utf-8")
    assert 'class="q mcq"' in page and "data-correct=" in page       # MCQ with its key
    assert 'class="q cc"' in page and 'class="blank"' in page          # CC with blanks
    assert 'class="q completion"' in page and "data-regex=" in page    # typed answer + regexes
    assert "یه ربات که دست تکون می‌ده" in page and 'class="ph"' in page  # image not made yet
    assert "<strong>متن</strong>" in page and "<code>کد</code>" in page
    assert "--jk-" in page                                             # J-Kit tokens inlined
    assert "../" not in page                                           # nothing outside the folder


def test_preview_copies_web_previews_and_assets(ws):
    from jcs.preview import build, render_component
    wp = ws / "web-previews" / "demo"
    wp.mkdir(parents=True)
    (wp / "index.html").write_text("<p>hi</p>", encoding="utf-8")
    html = render_component({"type": "web_preview", "slug": "demo", "path": "web-previews/demo/index.html"},
                            lambda c: "files/web-previews/demo/index.html")
    assert "<iframe" in html and 'style="height:440px"' in html
    build(ws)
    assert not (ws / "reports" / "preview" / "files" / "web-previews" / "demo").exists()  # unused: not copied


def test_markdown_subset():
    from jcs.preview import markdown
    out = markdown("## سر\n\n- یک\n- دو\n\n```python\nprint('<b>')\n```\n\n> هوشا: سلام", lambda *a, **k: "")
    assert "<h3>سر</h3>" in out and "<ul><li>یک</li><li>دو</li></ul>" in out
    assert "print(&#x27;&lt;b&gt;&#x27;)" in out and "<blockquote>" in out


# --- preview by sections (0.12.1) ---------------------------------------------------

def test_preview_groups_subsections_into_sections(tmp_path):
    from jcs.preview import build
    from conftest import PLUGIN
    demo = tmp_path / "demo"
    shutil.copytree(PLUGIN / "examples" / "component-demo", demo, ignore=shutil.ignore_patterns("reports"))
    build(demo, embed_font=False)
    page = (demo / "reports" / "preview" / "c01-l01.html").read_text(encoding="utf-8")
    assert page.count('<section class="sec"') == 3            # three بخش, plus the end screen
    assert page.count('class="sub"') == 11 + 1                 # every زیربخش inside its بخش
    assert "بخش 2: حالا نوبت توئه" in page
    for kind in ("mcq", "cc", "completion", "interactive", "chatbot"):
        assert f'class="q {kind}"' in page
    assert 'class="wp"' in page and "data-html=" in page        # web preview + web CC result
    assert "جزئیات امتیاز" in page and 'class="ph video"' not in page


def test_font_css_prefers_copied_file_then_installed_names():
    from jcs.preview import _font_css
    css = _font_css({400: "files/fonts/Dana-FaNum-Regular.ttf"})
    assert 'url("files/fonts/Dana-FaNum-Regular.ttf") format("truetype")' in css
    assert 'local("Dana-FaNum-Bold")' in css and css.count("@font-face") == 6


# --- agent-playground ------------------------------------------------------------------

def _playground(ws):
    spec = ws / "spec.yaml"
    text = spec.read_text(encoding="utf-8") if spec.exists() else "meta:\n  track_slug: code-up\n"
    spec.write_text(re.sub(r"track_slug: *\S+", "track_slug: agent-playground", text), encoding="utf-8")
    bp = ws / "blueprint.yaml"
    if bp.exists():
        bp.write_text(re.sub(r"track_slug: *\S+", "track_slug: agent-playground", bp.read_text(encoding="utf-8")),
                      encoding="utf-8")


def test_playground_track_is_in_the_catalog():
    from jcs.snapshots import load_catalog
    assert any(t["id"] == 22 and t["slug"] == "agent-playground" for t in load_catalog()["tracks"])


def test_manual_steps_keep_a_playground_course_disabled(ws):
    from jcs.paths import is_playground
    from jcs.sync import write_manual_steps
    plan = {"ops": [{"op": "create", "kind": "course", "key": "course", "title": "دورهٔ آزمایشی", "blocked": []}], "manual": [], "orphans": []}
    (ws / "reports").mkdir(exist_ok=True)
    normal = write_manual_steps(ws, plan).read_text(encoding="utf-8")
    assert "فعال کردن" in normal
    _playground(ws)
    assert is_playground(ws)
    md = write_manual_steps(ws, plan).read_text(encoding="utf-8")
    assert "فعال نکن" in md and "غیرفعال بمونه" in md


def test_guard_blocks_enabling_in_playground(ws):
    import importlib.util
    from conftest import PLUGIN
    spec = importlib.util.spec_from_file_location("guard", PLUGIN / "hooks" / "guard_mcp_write.py")
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    ev = {"tool_name": "mcp__juniora-content-mcp__update-course-tool", "cwd": str(ws),
          "tool_input": {"id": 1, "is_enabled": True}}
    assert not any(e.startswith("G7") for e in guard.evaluate(ev))
    _playground(ws)
    assert any(e.startswith("G7") for e in guard.evaluate(ev))
