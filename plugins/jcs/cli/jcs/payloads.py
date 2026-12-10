"""Local workspace → juniora-content-mcp payloads (one Record per site record).

Keys are local and stable: `course`, `c01`, `c01/l02`, `c01/l02/s1`, `c01/l02/s1/s1-03`,
`comp:<type>:<slug>`. A payload refers to its parent with "$ref:<key>"; `sync next`
replaces it with the parent's site id from the ledger. Field shapes follow the live tool
schemas read on 2026-11-30 (translatable fields are {"fa": …}).
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .content import load_lessons

# local component type -> MCP model name (tool = "<op>-<model>-tool"); None = no tool (manual)
MODEL = {
    "multi_choice": "assignment-item-multi-choice-question",
    "code_completion": "assignment-item-code-completion-question",
    "completion": "assignment-item-completion-question",
    "interactive": "assignment-item-interactive-question",
    "chatbot": "assignment-item-chatbot",
    "web_preview": None,            # mcp-gaps #3: built in the staff panel
    "dataset": None, "blockpy": None, "form": None, "problem": None,   # not mapped yet: manual
}
STRUCTURE_MODEL = {"course": "course", "chapter": "assignment", "lesson": "assignment-item",
                   "section": "assignment-item-section", "step": "assignment-item-subsection"}
CHATBOT_KEYS = ("model", "temperature", "messages_count_limit", "has_retrieval", "is_public", "use_threads",
                "show_instructions", "show_temperature", "is_instructions_editable", "is_temperature_editable")
PLACEHOLDER_RE = re.compile(r"\[\[IMAGE_PLACEHOLDER|(?<![A-Za-z])TODO(?![A-Za-z])")


def fa(text) -> dict:
    return {"fa": "" if text is None else str(text)}


def ref(key: str) -> str:
    return f"$ref:{key}"


@dataclass
class Record:
    key: str
    kind: str                      # course | chapter | lesson | section | step | component
    model: str | None              # MCP model name; None → manual step
    payload: dict
    title: str = ""
    blocked: list[str] = field(default_factory=list)
    manual: str = ""               # why this record is made by hand

    @property
    def hash(self) -> str:
        return content_hash(self.payload)


def content_hash(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def _codes_hash(codes: str) -> str:
    return hashlib.sha256(codes.encode("utf-8")).hexdigest()[:32]


def mcq_correct(answers) -> tuple[list[int], bool]:
    """(correct 0-based indices, broken) from the `answers` the site returns.

    The site is PHP: a map whose keys run 0..n comes back as a list, so {"0": true} is read
    as [true] and {"0": true, "1": true} as [true, true]. Those are healthy. Only a list of
    indices ([2]) is broken: the site marks the first choice correct (mcp-gaps #4).
    """
    if isinstance(answers, dict):
        return sorted(int(k) for k, v in answers.items() if v), False
    answers = answers or []
    if all(isinstance(x, bool) for x in answers):
        return [i for i, x in enumerate(answers) if x], False
    return [int(x) for x in answers], True


def component_payload(c: dict) -> tuple[dict, list[str]]:
    """(payload, blocking problems) for one local component YAML."""
    t, slug, blocked = c.get("type"), c.get("slug"), []
    feedback = {k: fa(c[k]) for k in ("correct_answer_text", "wrong_answer_text") if c.get(k)}
    if t == "multi_choice":
        multi = bool(c.get("is_multi"))
        data = {"is_multi": multi, "is_multiple": multi, "choices": c.get("choices") or [],
                "answers": {str(i): True for i in (c.get("correct") or [])}}   # map, never a list (mcp-gaps #4)
        p = {"slug": slug, "title": fa(c.get("title")), "description": fa(c.get("description")),
             "data": fa(json.dumps(data, ensure_ascii=False)), **feedback}
        if c.get("force_ltr_choices"):
            p["force_ltr_choices"] = True
        return p, blocked
    if t == "code_completion":
        codes = json.dumps(c.get("codes") or {}, ensure_ascii=False)
        buttons = [str(b) for b in (c.get("extra_buttons") or [])]
        if len(buttons) > 1:
            blocked.append("more than one trap button: the separator of extra_buttons is unconfirmed "
                           "(CHECKLIST); set them in the panel or confirm the format first")
        p = {"slug": slug, "type": c.get("cc_type") or "python", "codes": codes, "codes_hash": _codes_hash(codes),
             "extra_buttons": buttons[0] if buttons else "", "show_preview": bool(c.get("show_preview", True)),
             **feedback}
        if c.get("show_console_output") is not None:
            p["show_console_output"] = bool(c["show_console_output"])
        return p, blocked
    if t == "completion":
        answers = c.get("answers") or []
        p = {"slug": slug, "title": fa(c.get("title")), "content": fa(c.get("content")),
             "description": fa(c.get("description")), **feedback}
        if answers:
            p["first_answer_regex"] = answers[0].get("regex", "")
        if len(answers) > 1:
            p["second_answer_regex"] = answers[1].get("regex", "")
        return p, blocked
    if t == "interactive":
        data = {"choices": c.get("choices") or [], "contents": c.get("contents") or []}
        return {"slug": slug, "title": fa(c.get("title")), "data": fa(json.dumps(data, ensure_ascii=False))}, blocked
    if t == "chatbot":
        p = {"slug": slug, "title": fa(c.get("title")), "description": fa(c.get("description")),
             "instructions": fa(c.get("instructions"))}
        p.update({k: c[k] for k in CHATBOT_KEYS if c.get(k) is not None})
        if "initial_message" in c:
            blocked.append("initial_message breaks the server (mcp-gaps x-chatbot-initial-message); remove it")
        return p, blocked
    return {"slug": slug}, blocked


def _placeholders(text: str) -> list[str]:
    return sorted({m.group(0).strip("[") for m in PLACEHOLDER_RE.finditer(text or "")})


def build_records(ws: Path) -> list[Record]:
    """Every site record the workspace defines, parents before children, components first."""
    spec_path, bp_path = ws / "spec.yaml", ws / "blueprint.yaml"
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path.exists() else {}
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    spec, bp = spec or {}, bp or {}
    meta = spec.get("meta") or {}
    lessons = {le.key: le for le in load_lessons(ws)}
    comps: list[Record] = []
    structure: list[Record] = []

    # course
    from .snapshots import load_catalog
    tracks = {t.get("slug"): t.get("id") for t in load_catalog().get("tracks", [])}
    track_slug = meta.get("track_slug") or (bp.get("course") or {}).get("track_slug")
    course = {"track_id": tracks.get(track_slug), "slug": meta.get("slug") or (bp.get("course") or {}).get("slug"),
              "title": fa(meta.get("title") or (bp.get("course") or {}).get("title")),
              "tagline": fa(meta.get("tagline")), "description": fa(meta.get("description")),
              "use_microlearning": True, "is_starter": meta.get("role") == "starter",
              "level": meta.get("level"), "has_certificate": True}
    rec = Record("course", "course", "course", course, title=course["title"]["fa"])
    if not course["track_id"]:
        rec.blocked.append(f"track {track_slug!r} not in the catalog snapshot")
    for k in ("tagline", "description"):
        if not meta.get(k):
            rec.blocked.append(f"spec meta.{k} is empty (needed to create the course)")
    structure.append(rec)

    for ci, ch in enumerate(bp.get("chapters") or [], 1):
        cid = ch.get("id")
        structure.append(Record(cid, "chapter", "assignment",
                                {"assignmentable_type": "course", "assignmentable_id": ref("course"),
                                 "title": fa(ch.get("title")), "order": ci}, title=ch.get("title", "")))
        for li, le in enumerate(ch.get("lessons") or [], 1):
            lkey = f"{cid}/{le.get('id')}"
            local = lessons.get(lkey)
            meta_l = local.meta if local else {}
            lrec = Record(lkey, "lesson", "assignment-item",
                          {"assignment_id": ref(cid), "title": fa(meta_l.get("title") or le.get("title")),
                           "description": fa(meta_l.get("goal") or le.get("goal") or le.get("title")),
                           "icon": meta_l.get("icon") or ("b-command" if le.get("kind") == "exercise" else "b-book"),
                           "has_editor": bool(meta_l.get("has_editor", False)), "order": li},
                          title=le.get("title", ""))
            if local is None:
                lrec.blocked.append("lesson not written yet")
            if le.get("kind") == "exercise":
                lrec.manual = "exercise: the problem and its judge ZIP are uploaded in the panel (mcp-gaps #1)"
            structure.append(lrec)
            for si, se in enumerate(le.get("sections") or [], 1):
                skey = f"{lkey}/{se.get('id')}"
                structure.append(Record(skey, "section", "assignment-item-section",
                                        {"assignment_item_id": ref(lkey), "title": fa(se.get("title")), "order": si},
                                        title=se.get("title", "")))
                for ti, st in enumerate(se.get("steps") or [], 1):
                    tkey = f"{skey}/{st.get('id')}"
                    sf = local.steps.get(st.get("id")) if local else None
                    body = sf.body.strip("\n") + "\n" if sf else ""
                    srec = Record(tkey, "step", "assignment-item-subsection",
                                  {"assignment_item_section_id": ref(skey),
                                   "title": fa((sf.meta.get("title") if sf else None) or st.get("title")),
                                   "description": fa(body), "order": ti}, title=st.get("title", ""))
                    if sf is None:
                        srec.blocked.append("step file missing")
                    for ph in _placeholders(body):
                        srec.blocked.append(f"placeholder left: {ph}")
                    structure.append(srec)

    for lkey, le in sorted(lessons.items()):
        for slug, c in sorted(le.components.items()):
            data = {k: v for k, v in c.items() if not k.startswith("_")}
            t = data.get("type")
            model = MODEL.get(t)
            payload, blocked = component_payload(data)
            rec = Record(f"comp:{t}:{slug}", "component", model, payload, title=str(data.get("title") or slug),
                         blocked=blocked)
            if model is None:
                rec.manual = ("web preview: create it in the staff panel with this slug and upload "
                              f"web-previews/{slug}.zip (mcp-gaps #3)" if t == "web_preview"
                              else f"{t}: no payload mapping yet; build it in the panel")
            dump = json.dumps(payload, ensure_ascii=False)
            for ph in _placeholders(dump):
                rec.blocked.append(f"placeholder left: {ph}")
            comps.append(rec)
    return comps + structure

