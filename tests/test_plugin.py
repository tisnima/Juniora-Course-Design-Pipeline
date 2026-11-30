"""Plugin packaging: manifests, skill frontmatter, and examples inside skills stay valid."""
import json
import re

import yaml

from conftest import PLUGIN, ROOT
import guard_mcp_write as guard

SKILLS = sorted(p for p in (PLUGIN / "skills").iterdir() if p.is_dir())


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, f"{path} has no YAML frontmatter"
    return yaml.safe_load(m.group(1)), text[m.end():]


def test_manifests():
    plugin = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert plugin["name"] == "jcs"
    entry = next(p for p in market["plugins"] if p["name"] == "jcs")
    assert (ROOT / entry["source"]).resolve() == PLUGIN.resolve()
    assert entry["version"] == plugin["version"]
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{plugin["version"]}"' in pyproject
    from jcs import __version__
    assert __version__ == plugin["version"]


def test_skills_have_valid_frontmatter():
    assert SKILLS
    for d in SKILLS:
        meta, body = frontmatter(d / "SKILL.md")
        assert meta["name"] == d.name
        assert 80 <= len(meta["description"]) <= 1024, d.name
        assert body.strip()


def test_agents_and_commands_frontmatter():
    agents = sorted((PLUGIN / "agents").glob("*.md"))
    assert {a.stem for a in agents} >= {"spec-author", "course-architect"}
    for a in agents:
        meta, body = frontmatter(a)
        assert meta["name"] == a.stem and meta["description"] and body.strip()
        tools = [t.strip() for t in meta.get("tools", "").split(",") if t.strip()]
        # subagents may read the site but never write it: only the publisher writes
        writes = [t for t in tools if re.search(r"juniora-content-mcp__(create|update)-", t)]
        assert (a.stem == "publisher") == bool(writes), a.stem
        known = set(json.loads((PLUGIN / "knowledge" / "mcp-tools.snapshot.json").read_text(encoding="utf-8"))["tools"])
        for t in tools:
            if t.startswith("mcp__juniora-content-mcp__"):
                assert t.split("__")[-1] in known, (a.stem, t)
    commands = {c.stem: frontmatter(c) for c in (PLUGIN / "commands").glob("*.md")}
    assert {"new", "continue", "status", "approve"} <= set(commands)
    for name, (meta, body) in commands.items():
        assert meta["description"], name
    assert commands["approve"][0].get("disable-model-invocation") is True  # only humans pass gates


def test_skill_file_references_exist():
    """Paths a skill tells the agent to read must exist (relative to the plugin or the skill)."""
    for d in SKILLS:
        _, body = frontmatter(d / "SKILL.md")
        for ref in re.findall(r"`((?:references|knowledge|templates|hooks|cli)/[^`*<>{} ]+)`", body):
            ref = ref.rstrip(".,")
            if "#" in ref:
                ref = ref.split("#")[0]
            target = d / ref if (d / ref).exists() else PLUGIN / ref
            assert target.exists(), f"{d.name}: {ref}"
            if target.is_dir():  # git does not keep empty folders: a referenced dir must have files
                assert any(target.iterdir()), f"{d.name}: {ref} is empty"


def test_design_tokens_semantic_modes_match():
    tokens = json.loads((PLUGIN / "knowledge" / "design-system" / "tokens.json").read_text(encoding="utf-8"))
    assert set(tokens["semantic"]["light"]) == set(tokens["semantic"]["dark"])
    hexes = [v for mode in tokens["semantic"].values() for v in mode.values()]
    assert all(re.fullmatch(r"#[0-9a-f]{6}([0-9a-f]{2})?", h) for h in hexes)
    assert tokens["primitive"]["brand-primary"]["400"] == "#a0e747"
    assert tokens["layout"]["breakpoint"]["mobile"] == [360, 772]


def test_mcq_skill_example_passes_guard(tmp_path):
    _, body = frontmatter(PLUGIN / "skills" / "comp-multi-choice" / "SKILL.md")
    block = re.search(r"Full create payload:\n```json\n(.*?)\n```", body, re.S).group(1)
    payload = json.loads(block)
    event = {"tool_name": "mcp__juniora-content-mcp__create-assignment-item-multi-choice-question-tool",
             "tool_input": payload, "cwd": str(tmp_path)}
    assert guard.evaluate(event) == []
    inner = json.loads(payload["data"]["fa"])
    assert inner["answers"] == {"1": True}


def test_spec_lint_rules_documented():
    from jcs.spec_lint import RULES
    doc = (PLUGIN / "skills" / "course-spec" / "references" / "fields.md").read_text(encoding="utf-8")
    for rule in RULES:
        assert f"| {rule} |" in doc, rule


def test_component_examples_in_skills_pass_lint(tmp_path):
    """The YAML examples a skill teaches must themselves be lint-clean (no rotting docs)."""
    from jcs.lint import _Ctx, check_component
    checked = 0
    for name in ("comp-multi-choice", "comp-code-completion", "comp-other"):
        _, body = frontmatter(PLUGIN / "skills" / name / "SKILL.md")
        for block in re.findall(r"```yaml\n(.*?)```", body, re.S):
            data = yaml.safe_load(block)
            if not isinstance(data, dict) or data.get("type") not in ("multi_choice", "code_completion",
                                                                       "completion", "interactive"):
                continue
            if any("…" in str(v) for v in data.values()):  # abbreviated example
                continue
            data["_path"] = tmp_path / f"{data['slug']}.yaml"
            ctx = _Ctx(set())
            check_component(ctx, tmp_path, data["slug"], data)
            errors = [f for f in ctx.findings if f.severity == "error"]
            assert not errors, (name, [f.as_dict() for f in errors])
            checked += 1
    assert checked >= 3


def test_command_and_agent_file_references_exist():
    for f in sorted((PLUGIN / "commands").glob("*.md")) + sorted((PLUGIN / "agents").glob("*.md")):
        _, body = frontmatter(f)
        for ref in re.findall(r"`((?:knowledge|templates|skills)/[^`*<>{} ]+)`", body):
            assert (PLUGIN / ref.rstrip(".,")).exists(), f"{f.name}: {ref}"


def test_brief_template_covers_the_spec_sections():
    text = (PLUGIN / "templates" / "brief.md").read_text(encoding="utf-8")
    heads = re.findall(r"(?m)^## (.+)$", text)
    assert heads[0].startswith("موضوع") and len(heads) >= 8
    for word in ("برای کی", "بعد از دوره", "اندازه", "نباید"):
        assert any(word in h for h in heads), word


def test_eval_cases_are_well_formed():
    cases = sorted(p for p in (PLUGIN / "evals").iterdir() if p.is_dir() and p.name != "results")
    assert len(cases) >= 5
    for c in cases:
        meta, body = frontmatter(c / "prompt.md")
        assert meta["max_turns"] and "Skill" in meta["allowed_tools"] and body.strip(), c.name
        graders = list((c / "graders").glob("*.md"))
        assert graders, c.name
        for g in graders:
            gm, gb = frontmatter(g)
            assert gm["type"] == "llm" and gb.strip(), g


def test_every_command_mentioned_in_the_guides_exists():
    text = "".join((ROOT / f).read_text(encoding="utf-8") for f in ("README.md", "CONTRIBUTING.md"))
    for name in re.findall(r"`/jcs:([a-z-]+)", text):
        assert (PLUGIN / "commands" / f"{name}.md").exists(), name
