"""Design tokens → CSS, the web-preview kit, and media scripts."""
import json
import re
import subprocess
import sys

import pytest

from conftest import PLUGIN
from jcs import design, wp
from jcs.testrun import test_web_previews as check_previews
from jcs.workspace import init_workspace

KIT = PLUGIN / "web-preview-kit"


def test_tokens_css_is_in_sync_with_json():
    tokens = json.loads(design.TOKENS_JSON.read_text(encoding="utf-8"))
    assert design.TOKENS_CSS.read_text(encoding="utf-8") == design.build_css(tokens), \
        "run `cli/run.py design css` and commit tokens.css"


def test_tokens_css_has_semantic_light_and_dark():
    css = design.TOKENS_CSS.read_text(encoding="utf-8")
    assert "--jk-btn-primary-bg: #a0e747;" in css and "--jk-btn-primary-fg: #333333;" in css
    dark = css.split("prefers-color-scheme: dark")[1]
    assert "--jk-bg-main: #292929;" in dark
    assert "DanaFaNum" in css and "Vazirmatn" not in css
    assert '--jk-font-code: Consolas, "Courier Prime", "Courier New", monospace;' in css
    assert "--jk-button-radius-sm: 12px;" in css and "--jk-button-radius-xl: 22px;" in css


@pytest.mark.parametrize("tpl", sorted(p.name for p in (KIT / "templates").glob("*.html")))
def test_templates_have_markers_and_no_external_resources(tpl):
    html = (KIT / "templates" / tpl).read_text(encoding="utf-8")
    for marker in ("/*__BASE_CSS__*/", "/*__BASE_JS__*/", "__TITLE__"):
        assert marker in html, marker
    assert not re.search(r"""(src|href)\s*=\s*["']https?://|@import\s+url\(\s*["']?http""", html)
    assert "Vazirmatn" not in html
    assert 'name="viewport"' in html


def test_kit_has_no_external_fonts():
    for f in ("base.css", "base.js"):
        text = (KIT / f).read_text(encoding="utf-8")
        assert "googleapis" not in text and "Vazirmatn" not in text


def test_build_produces_clean_page(tmp_path):
    ws = init_workspace(tmp_path / "w", git=False)
    spec = tmp_path / "s.json"
    spec.write_text(json.dumps({"template": "match", "name": "t-match", "title": "جفت کن",
                                "data": {"intro": "جفت‌ها رو پیدا کن.",
                                         "pairs": [{"en": "App", "fa": "اپ"}, {"en": "Web", "fa": "وب"}]}},
                               ensure_ascii=False), encoding="utf-8")
    out, notes = wp.build(spec, ws)
    html = out.read_text(encoding="utf-8")
    assert "--jk-color-brand-primary-400" in html and "const DATA" in html and "جفت کن" in html
    hoosha = (PLUGIN / "assets" / "characters" / "hoosha.svg").read_text(encoding="utf-8")
    assert "const BOT_SVG = " + json.dumps(hoosha) in html
    assert (ws / "web-previews" / "t-match.zip").exists()
    findings = []
    check_previews(ws, findings)
    assert findings == []


def test_build_rejects_unknown_template(tmp_path):
    ws = init_workspace(tmp_path / "w", git=False)
    spec = tmp_path / "s.json"
    spec.write_text(json.dumps({"template": "nope", "name": "x", "data": {}}), encoding="utf-8")
    with pytest.raises(ValueError):
        wp.build(spec, ws)


def test_viewports_match_design_system():
    tokens = json.loads(design.TOKENS_JSON.read_text(encoding="utf-8"))
    assert list(wp.VIEWPORTS["full-mobile"]) == tokens["layout"]["breakpoint"]["mobile"]


def test_compress_script_runs_help():
    script = PLUGIN / "skills" / "media" / "scripts" / "compress_images.py"
    r = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0 and "ffmpeg" in r.stdout
