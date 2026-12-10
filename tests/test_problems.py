import datetime as dt
from urllib.parse import parse_qs, urlparse

import pytest

from jcs import problems
from jcs.cli import main
from jcs.maint import retro_stats
from jcs.workspace import init_workspace


def test_add_outside_workspace_writes_in_cwd(tmp_path):
    e = problems.add(tmp_path, component="hook", what="G3 blocked typed blanks",
                     expected="write goes through", today=dt.date(2026, 12, 11))
    assert e["id"] == 1 and e["status"] == "open" and e["date"] == "2026-12-11"
    assert (tmp_path / ".jcs" / "plugin-problems.yaml").is_file()
    assert problems.add(tmp_path, component="cli", what="second")["id"] == 2


def test_add_inside_workspace_uses_workspace_root(tmp_path):
    ws = init_workspace(tmp_path / "course", title="t", git=False)
    sub = ws / "content"
    sub.mkdir(exist_ok=True)
    problems.add(sub, component="skill", what="missing rule")
    assert (ws / ".jcs" / "plugin-problems.yaml").is_file()
    assert not (sub / ".jcs").exists()


def test_bad_input_rejected(tmp_path):
    with pytest.raises(ValueError):
        problems.add(tmp_path, component="nope", what="x")
    with pytest.raises(ValueError):
        problems.add(tmp_path, component="hook", what="  ")


def test_private_data_is_scrubbed(tmp_path):
    e = problems.add(tmp_path, component="cli", what="mail me at a.b@example.com with ghp_abcdefghijklmnop12345")
    assert "example.com" not in e["what"] and "ghp_" not in e["what"]


def test_prefilled_link_roundtrips_and_is_short(tmp_path):
    e = problems.add(tmp_path, component="hook", what="G3 blocked & broke\nmore", steps="x" * 20000)
    url = problems.draft(tmp_path, e["id"])["url"]
    assert len(url) <= problems.URL_LIMIT
    q = parse_qs(urlparse(url).query)
    assert q["title"][0].startswith("hook: G3 blocked & broke")
    assert "Plugin version" in q["body"][0]


def test_link_and_open_filter(tmp_path):
    problems.add(tmp_path, component="hook", what="a")
    problems.add(tmp_path, component="hook", what="b")
    problems.link(tmp_path, 1, issue="#4")
    assert [i["id"] for i in problems.entries(tmp_path, only_unfiled=True)] == [2]
    assert problems.entries(tmp_path)[0]["status"] == "filed"
    with pytest.raises(ValueError):
        problems.link(tmp_path, 9, status="resolved")


def test_cli_roundtrip(tmp_path, capsys):
    assert main(["problem", "add", "--component", "lint-rule", "--what", "LL-002 wrong", "--path", str(tmp_path)]) == 0
    assert main(["problem", "list", "--open", "--path", str(tmp_path)]) == 0
    assert "LL-002 wrong" in capsys.readouterr().out
    assert main(["problem", "issue", "1", "--path", str(tmp_path)]) == 0
    assert "issues/new?title=" in capsys.readouterr().out
    assert main(["problem", "issue", "7", "--path", str(tmp_path)]) == 2


def test_retro_lists_unfiled_entries(tmp_path):
    ws = init_workspace(tmp_path / "course", title="t", git=False)
    problems.add(ws, component="hook", what="open one")
    problems.add(ws, component="hook", what="filed one")
    problems.link(ws, 2, issue="#9")
    text = retro_stats(ws).read_text(encoding="utf-8")
    assert "open one" in text and "filed one" not in text
