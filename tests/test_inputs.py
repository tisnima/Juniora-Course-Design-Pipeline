"""The course inputs/ folder: scan, init, import, spec rules that need the folder."""
import yaml

from conftest import FIXTURES
from jcs import inputs
from jcs.cli import main
from jcs.spec_lint import check, lint_file, load_context, render_markdown
from jcs.workspace import init_workspace

CATALOG, CHARACTERS = load_context()


def _good_spec():
    return yaml.safe_load((FIXTURES / "spec_good.yaml").read_text(encoding="utf-8"))


def test_classify():
    for name, kind in [("a.MP4", "video"), ("b.jpeg", "image"), ("c.m4a", "audio"), ("d.pdf", "document"),
                       ("brief.md", "text"), ("spec.yaml", "spec"), ("e.csv", "data"), ("f.py", "code"),
                       ("g.zip", "archive"), ("h.xyz", "other")]:
        assert inputs.classify(__import__("pathlib").Path(name)) == kind, name


def test_init_dir_has_guide_and_brief_and_never_overwrites(tmp_path):
    d = tmp_path / "my-inputs"
    made = inputs.init_dir(d)
    assert {p.name for p in made} == {"README.md", "brief.md"}
    (d / "brief.md").write_text("موضوع: دوره‌ی من", encoding="utf-8")
    assert inputs.init_dir(d) == []
    assert (d / "brief.md").read_text(encoding="utf-8") == "موضوع: دوره‌ی من"


def test_workspace_has_inputs_guide_and_ignores_heavy_files(tmp_path):
    ws = init_workspace(tmp_path / "c", title="t", git=False)
    assert (ws / "inputs" / "README.md").exists()
    gi = (ws / ".gitignore").read_text(encoding="utf-8")
    assert "inputs/**/*.mp4" in gi and "inputs/**/*.mp3" in gi
    assert inputs.scan(ws / "inputs", rel_to=ws) == []      # the guide is not an input


def test_import_copies_folder_verbatim_and_scan_lists_it(tmp_path):
    src = tmp_path / "given"
    (src / "media").mkdir(parents=True)
    inputs.init_dir(src)                                     # guide + brief template
    (src / "brief.md").write_text("# بریف", encoding="utf-8")
    (src / "media" / "intro.mp4").write_bytes(b"\0" * 2048)
    (src / "media" / "README.md").write_text("یادداشت من درباره‌ی ویدیوها", encoding="utf-8")
    (src / ".hidden").write_text("x", encoding="utf-8")
    ws = init_workspace(tmp_path / "c", title="t", git=False)
    copied = inputs.import_into(src, ws)
    assert sorted(copied) == ["inputs/.hidden", "inputs/brief.md", "inputs/media/README.md",
                              "inputs/media/intro.mp4"]      # the unchanged guide is not copied
    items = {i["file"]: i for i in inputs.scan(ws / "inputs", rel_to=ws, probe=False)}
    assert set(items) == {"inputs/brief.md", "inputs/media/README.md", "inputs/media/intro.mp4"}
    assert items["inputs/media/intro.mp4"]["kind"] == "video"
    (ws / "inputs" / "brief.md").write_text("ویرایش‌شده", encoding="utf-8")
    assert inputs.import_into(src, ws) == []                 # never overwrites
    assert (ws / "inputs" / "brief.md").read_text(encoding="utf-8") == "ویرایش‌شده"


def test_single_file_import(tmp_path):
    f = tmp_path / "note.txt"
    f.write_text("x", encoding="utf-8")
    ws = init_workspace(tmp_path / "c", title="t", git=False)
    assert inputs.import_into(f, ws) == ["inputs/note.txt"]


def _ws_with_inputs(tmp_path):
    ws = init_workspace(tmp_path / "c", title="t", git=False)
    (ws / "inputs" / "brief.md").write_text("# بریف", encoding="utf-8")
    (ws / "inputs" / "logo.png").write_bytes(b"\x89PNG")
    return ws


def test_unlisted_and_missing_inputs(tmp_path):
    ws = _ws_with_inputs(tmp_path)
    spec = _good_spec()
    spec["inputs"] = [
        {"file": "inputs/brief.md", "kind": "text", "use": "reference", "about": "بریف نویسنده"},
        {"file": "inputs/gone.mp4", "kind": "video", "use": "embed", "about": "x", "duration_sec": 60},
    ]
    found = {(f.rule, f.severity, f.message.split(" ")[0]) for f in check(spec, CATALOG, CHARACTERS, ws=ws)}
    assert ("SPEC-026", "warning", "inputs/logo.png") in found
    assert ("SPEC-025", "error", "inputs/gone.mp4") in found
    spec["inputs"][1]["url"] = "https://aparat.com/v/abc"     # already uploaded: no file needed
    spec["inputs"].append({"file": "inputs/logo.png", "kind": "image", "use": "ignore", "about": "فقط رنگ"})
    assert check(spec, CATALOG, CHARACTERS, ws=ws) == []


def test_lint_file_uses_the_spec_folder_and_render_lists_inputs(tmp_path):
    ws = _ws_with_inputs(tmp_path)
    spec = _good_spec()
    spec["inputs"] = [{"file": "inputs/logo.png", "kind": "image", "use": "embed", "about": "لوگوی دوره"}]
    (ws / "spec.yaml").write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    findings = lint_file(ws / "spec.yaml")
    assert [f.rule for f in findings] == ["SPEC-026"]           # brief.md not listed
    md = render_markdown(spec, findings)
    assert "## فایل‌های ورودی (1)" in md and "`inputs/logo.png`" in md and "در دوره" in md


def test_cli_inputs_add_and_scan(tmp_path, capsys):
    ws = init_workspace(tmp_path / "c", title="t", git=False)
    f = tmp_path / "pic.jpg"
    f.write_bytes(b"\xff\xd8")
    assert main(["inputs", "add", str(f), "--path", str(ws)]) == 0
    assert main(["inputs", "scan", "--path", str(ws)]) == 0
    out = capsys.readouterr().out
    assert "inputs/pic.jpg" in out and "image" in out
    assert main(["inputs", "init", str(tmp_path / "new-in")]) == 0
    assert (tmp_path / "new-in" / "brief.md").exists()


def test_humans_own_top_readme_is_kept_beside_the_guide(tmp_path):
    src = tmp_path / "given"
    src.mkdir()
    (src / "README.md").write_text("توضیحات من", encoding="utf-8")
    ws = init_workspace(tmp_path / "c", title="t", git=False)
    assert inputs.import_into(src, ws) == ["inputs/README-yours.md"]
    assert inputs.is_guide(ws / "inputs" / "README.md")
