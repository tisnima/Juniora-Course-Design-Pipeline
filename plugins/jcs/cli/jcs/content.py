"""Course content on disk (the local source of truth that `sync` later pushes).

    content/<chapter>/<lesson>/lesson.yaml          lesson meta + section titles
    content/<chapter>/<lesson>/<step-id>.md         one file per step (= subsection)
    content/<chapter>/<lesson>/components/<slug>.yaml   one file per component
    content/<chapter>/<lesson>/media.md             briefs for images / video

Step files start with YAML front matter:

    ---
    id: s1-02
    title: "عنوان زیربخش"
    ---
    Markdown body … the component token, if any, is the last line:

    %multi_choice_question_<slug>%
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from . import blueprint as bpmod

FRONT_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?(.*)\Z", re.S)
TOKEN_LINE_RE = re.compile(r"^%([A-Za-z][A-Za-z0-9_.\-]*)%\s*$")

# component type (blueprint / local yaml)  ->  embed prefix on the site
TOKEN_PREFIX = {
    "multi_choice": "multi_choice_question",
    "code_completion": "code_completion_question",
    "completion": "completion_question",
    "interactive": "interactive_question",
    "chatbot": "chatbot",
    "web_preview": "web_preview",
    "dataset": "dataset",
    "blockpy": "blockpy",
    "form": "form",
}
PREFIX_TYPE = {v: k for k, v in TOKEN_PREFIX.items()}
QUESTION_TYPES = {"multi_choice", "code_completion", "completion", "interactive"}


def token_for(ctype: str, slug: str) -> str:
    return f"%{TOKEN_PREFIX[ctype]}_{slug}%"


def split_token(token: str) -> tuple[str, str] | None:
    """'multi_choice_question_q1' -> ('multi_choice', 'q1'); longest prefix wins."""
    for prefix in sorted(PREFIX_TYPE, key=len, reverse=True):
        if token.startswith(prefix + "_") and len(token) > len(prefix) + 1:
            return PREFIX_TYPE[prefix], token[len(prefix) + 1:]
    return None


@dataclass
class StepFile:
    path: Path
    meta: dict
    body: str
    error: str | None = None


@dataclass
class Lesson:
    chapter: str
    id: str
    dir: Path
    meta: dict
    steps: dict[str, StepFile] = field(default_factory=dict)
    components: dict[str, dict] = field(default_factory=dict)   # slug -> data (with _path)

    @property
    def key(self) -> str:
        return f"{self.chapter}/{self.id}"


def read_step(path: Path) -> StepFile:
    text = path.read_text(encoding="utf-8")
    m = FRONT_RE.match(text)
    if not m:
        return StepFile(path, {}, text, "missing YAML front matter (--- id/title ---)")
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        return StepFile(path, {}, m.group(2), f"front matter is not valid YAML: {e}")
    if not isinstance(meta, dict):
        return StepFile(path, {}, m.group(2), "front matter must be a mapping")
    return StepFile(path, meta, m.group(2))


def read_lesson(d: Path) -> Lesson:
    meta_path = d / "lesson.yaml"
    meta = yaml.safe_load(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    lesson = Lesson(d.parent.name, d.name, d, meta or {})
    for f in sorted(d.glob("s*-*.md")):
        lesson.steps[f.stem] = read_step(f)
    for f in sorted((d / "components").glob("*.yaml")) if (d / "components").is_dir() else []:
        try:
            data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            data = {"_error": f"invalid YAML: {e}"}
        if not isinstance(data, dict):
            data = {"_error": "component file must be a mapping"}
        data["_path"] = f
        lesson.components[f.stem] = data
    return lesson


def load_lessons(ws: Path, only: str | None = None) -> list[Lesson]:
    """All lessons under content/, or one ('c01/l01')."""
    root = ws / "content"
    if not root.is_dir():
        return []
    out = []
    for ch in sorted(p for p in root.iterdir() if p.is_dir()):
        for le in sorted(p for p in ch.iterdir() if p.is_dir()):
            if only and f"{ch.name}/{le.name}" != only:
                continue
            out.append(read_lesson(le))
    return out


def body_lines_outside_code(body: str):
    """Yield (line_no, line, in_fence) for each line; line_no is 1-based within the body."""
    in_fence = False
    for i, line in enumerate(body.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            yield i, line, True
            in_fence = not in_fence
            continue
        yield i, line, in_fence


def code_blocks(body: str) -> list[tuple[str, str, int]]:
    """[(lang, code, start_line)] for fenced blocks."""
    blocks, lang, buf, start = [], None, [], 0
    for i, line in enumerate(body.splitlines(), 1):
        s = line.strip()
        if s.startswith("```"):
            if lang is None:
                lang, buf, start = s[3:].strip(), [], i
            else:
                blocks.append((lang, "\n".join(buf), start))
                lang = None
            continue
        if lang is not None:
            buf.append(line)
    return blocks


# ---------------------------------------------------------------------------
# scaffold: blueprint -> lesson folder with stub files the writer fills in
STEP_STUB = """---
id: {id}
title: "{title}"
---
{heading}TODO: متن این زیربخش ({teaches}).
{token}"""

COMPONENT_STUBS = {
    "multi_choice": {"title": "TODO", "choices": ["TODO", "TODO", "TODO"], "correct": [0], "is_multi": False,
                     "force_ltr_choices": False, "description": "TODO", "correct_answer_text": "TODO",
                     "wrong_answer_text": "TODO"},
    "code_completion": {"cc_type": "python", "codes": {"main.py": "TODO [[print]]"}, "extra_buttons": [],
                        "show_preview": True, "expected_output": "TODO", "correct_answer_text": "TODO",
                        "wrong_answer_text": "TODO", "common_mistakes": []},
    "completion": {"title": "TODO", "content": "TODO ____", "answers": [{"regex": "TODO",
                   "positive": [], "negative": []}], "description": "TODO",
                   "correct_answer_text": "TODO", "wrong_answer_text": "TODO"},
    "interactive": {"title": "TODO", "choices": ["TODO", "TODO"], "contents": ["TODO", "TODO"]},
    "chatbot": {"title": "TODO", "description": "TODO", "model": "TODO", "instructions": "TODO",
                "temperature": 0.7, "messages_count_limit": 30},
    "web_preview": {"title": "TODO", "path": "web-previews/{slug}/index.html"},
}


def scaffold_lesson(ws: Path, bp: dict, chapter: str, lesson: str, overwrite: bool = False) -> list[Path]:
    ch = next((c for c in bp.get("chapters", []) if c.get("id") == chapter), None)
    le = next((x for x in (ch or {}).get("lessons", []) if x.get("id") == lesson), None)
    if le is None:
        raise ValueError(f"{chapter}/{lesson} is not in the blueprint")
    d = ws / "content" / chapter / lesson
    (d / "components").mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    def put(path: Path, text: str):
        if path.exists() and not overwrite:
            return
        path.write_text(text, encoding="utf-8")
        written.append(path)

    meta = {"id": lesson, "title": le.get("title"), "kind": le.get("kind", "lesson"),
            "icon": {"lesson": "b-book", "exercise": "b-command", "project": "b-project"}.get(le.get("kind"), "b-book"),
            "has_editor": False, "goal": le.get("goal"), "next_hook": le.get("next_hook") or le.get("tomorrow_hook"),
            "sections": [{"id": s.get("id"), "title": s.get("title")} for s in le.get("sections", [])]}
    put(d / "lesson.yaml", yaml.safe_dump(meta, allow_unicode=True, sort_keys=False))
    first = True
    for se in le.get("sections", []):
        for st in se.get("steps", []):
            comp = st.get("component") if isinstance(st.get("component"), dict) else None
            token = ""
            if comp and comp.get("type") in TOKEN_PREFIX:
                token = "\n" + token_for(comp["type"], comp["slug"]) + "\n"
                stub = dict(COMPONENT_STUBS.get(comp["type"], {}))
                if "path" in stub:
                    stub["path"] = stub["path"].format(slug=comp["slug"])
                data = {"type": comp["type"], "slug": comp["slug"], "outcome": comp.get("outcome"),
                        "assesses": comp.get("assesses", []), **stub}
                put(d / "components" / f"{comp['slug']}.yaml",
                    yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
            heading = f"# {le.get('title')}\n\n" if first else f"## {st.get('title')}\n\n"
            first = False
            put(d / f"{st.get('id')}.md", STEP_STUB.format(
                id=st.get("id"), title=str(st.get("title", "")).replace('"', "'"), heading=heading,
                teaches=", ".join(st.get("teaches", [])) or "-", token=token))
    media = [f"- `{s.path}`: {s.data['media'].get('type')}: {s.data['media'].get('brief', 'TODO')}"
             for s in bpmod.walk({"chapters": [{"id": chapter, "lessons": [le]}]})
             if isinstance(s.data.get("media"), dict)]
    put(d / "media.md", "# Media briefs\n\n" + ("\n".join(media) or "- (none in blueprint)") + "\n")
    return written
