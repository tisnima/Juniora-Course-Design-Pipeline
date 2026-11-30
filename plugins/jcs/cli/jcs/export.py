"""Export a live course into the workspace format (revise mode), without a token.

The `exporter` agent makes the MCP read calls; the CLI decides what to read and builds
the files:
  export next --course <id>  → the reads still missing (tool, arguments, save_as), in batches
  (agent calls each tool and writes the raw JSON result to save_as)
  export build --course <id> → content/, blueprint.yaml (structure), ledger keys with site
                               ids and hashes (so `sync plan` right after shows no change),
                               reports/export.md
Raw responses live in .jcs/export/raw/ and are the audit trail of what the site held.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from .spec_lint import Finding

RAW = Path(".jcs") / "export" / "raw"
TOKEN_RE = re.compile(r"%(multi_choice_question|code_completion_question|completion_question|interactive_question"
                      r"|chatbot|dataset|blockpy|form)_([^%\s]+)%")
LIST_TOOL = {
    "multi_choice_question": ("list-assignment-item-multi-choice-questions-tool", "assignment-item-multi-choice-question"),
    "code_completion_question": ("list-assignment-item-code-completion-questions-tool",
                                 "assignment-item-code-completion-question"),
    "completion_question": ("list-assignment-item-completion-questions-tool", "assignment-item-completion-question"),
    "interactive_question": ("list-assignment-item-interactive-questions-tool", "assignment-item-interactive-question"),
    "chatbot": ("list-assignment-item-chatbots-tool", "assignment-item-chatbot"),
    "dataset": ("list-assignment-item-datasets-tool", "assignment-item-dataset"),
    "blockpy": ("list-block-py-editors-tool", "block-py-editor"),
    "form": ("list-form-problems-tool", "form-problem"),
}
LOCAL_TYPE = {"multi_choice_question": "multi_choice", "code_completion_question": "code_completion",
              "completion_question": "completion", "interactive_question": "interactive", "chatbot": "chatbot",
              "dataset": "dataset", "blockpy": "blockpy", "form": "form"}


def _raw(ws: Path) -> Path:
    return ws / RAW


def _load(ws: Path, name: str):
    p = _raw(ws) / f"{name}.json"
    if not p.exists():
        return None
    data = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(data, list):            # MCP content blocks
        for block in data:
            if isinstance(block, dict) and "text" in block:
                return json.loads(block["text"])
    return data


def _need(name: str, tool: str, args: dict) -> dict:
    return {"tool": tool, "arguments": args, "save_as": (RAW / f"{name}.json").as_posix()}


def _order(rec: dict) -> int:
    try:
        return int((rec.get("attributes") or {}).get("order") or 0)
    except (TypeError, ValueError):
        return 0


def tr(rec: dict, field: str) -> str:
    """The fa translation of a field (translations, or the JSON string in attributes)."""
    t = ((rec.get("translations") or {}).get(field) or {}).get("fa")
    if t is not None:
        return t
    raw = (rec.get("attributes") or {}).get(field)
    try:
        val = json.loads(raw) if isinstance(raw, str) else raw
    except json.JSONDecodeError:
        return raw or ""
    return (val or {}).get("fa", "") if isinstance(val, dict) else (raw or "")


def walk(ws: Path, course_id: int) -> tuple[list[dict], dict]:
    """(reads still missing, tree of what is already there)."""
    need: list[dict] = []
    tree = {"course": _load(ws, f"course-{course_id}"), "chapters": []}
    rel = _load(ws, f"course-rel-{course_id}")
    if tree["course"] is None:
        need.append(_need(f"course-{course_id}", "get-course-full-tool", {"id": course_id}))
    if rel is None:
        need.append(_need(f"course-rel-{course_id}", "get-course-relations-tool", {"id": course_id}))
        return need, tree
    tokens: dict[tuple[str, str], None] = {}
    for aid in rel["relations"].get("assignments") or []:
        a, arel = _load(ws, f"assignment-{aid}"), _load(ws, f"assignment-rel-{aid}")
        if a is None:
            need.append(_need(f"assignment-{aid}", "get-assignment-full-tool", {"id": aid}))
        if arel is None:
            need.append(_need(f"assignment-rel-{aid}", "get-assignment-relations-tool", {"id": aid}))
            continue
        chapter = {"rec": a, "lessons": []}
        for iid in arel["relations"].get("assignmentItems") or []:
            it, irel = _load(ws, f"item-{iid}"), _load(ws, f"item-rel-{iid}")
            if it is None:
                need.append(_need(f"item-{iid}", "get-assignment-item-full-tool", {"id": iid}))
            if irel is None:
                need.append(_need(f"item-rel-{iid}", "get-assignment-item-relations-tool", {"id": iid}))
                continue
            lesson = {"rec": it, "sections": []}
            for sid in irel["relations"].get("assignmentItemSections") or []:
                se, srel = _load(ws, f"section-{sid}"), _load(ws, f"section-rel-{sid}")
                if se is None:
                    need.append(_need(f"section-{sid}", "get-assignment-item-section-full-tool", {"id": sid}))
                if srel is None:
                    need.append(_need(f"section-rel-{sid}", "get-assignment-item-section-relations-tool", {"id": sid}))
                    continue
                section = {"rec": se, "steps": []}
                for tid in srel["relations"].get("assignmentItemSubsections") or []:
                    sub = _load(ws, f"subsection-{tid}")
                    if sub is None:
                        need.append(_need(f"subsection-{tid}", "get-assignment-item-subsection-full-tool", {"id": tid}))
                        continue
                    section["steps"].append(sub)
                    for m in TOKEN_RE.finditer(tr(sub, "description")):
                        tokens[(m.group(1), m.group(2))] = None
                lesson["sections"].append(section)
            chapter["lessons"].append(lesson)
        tree["chapters"].append(chapter)
    tree["components"] = {}
    for ttype, slug in tokens:
        lst = _load(ws, f"list-{ttype}-{slug}")
        tool, model = LIST_TOOL[ttype]
        if lst is None:
            need.append(_need(f"list-{ttype}-{slug}", tool, {"search": slug, "limit": 100}))
            continue
        hit = next((x for x in lst.get("items") or [] if x.get("slug") == slug), None)
        if hit is None:
            tree["components"][(ttype, slug)] = None
            continue
        full = _load(ws, f"comp-{ttype}-{hit['id']}")
        if full is None:
            need.append(_need(f"comp-{ttype}-{hit['id']}", f"get-{model}-full-tool", {"id": hit["id"]}))
            continue
        tree["components"][(ttype, slug)] = full
    return need, tree


def component_from_site(ttype: str, slug: str, rec: dict) -> dict:
    """Site record → local component YAML (the inverse of payloads.component_payload)."""
    a = rec.get("attributes") or {}
    t = LOCAL_TYPE[ttype]
    out: dict = {"type": t, "slug": slug}
    fb = {k: tr(rec, k) for k in ("correct_answer_text", "wrong_answer_text") if tr(rec, k)}
    if t == "multi_choice":
        data = json.loads(tr(rec, "data") or "{}")
        answers = data.get("answers") or {}
        correct = sorted(int(k) for k, v in answers.items() if v) if isinstance(answers, dict) \
            else [int(x) for x in answers]
        out |= {"title": tr(rec, "title"), "choices": data.get("choices") or [], "correct": correct,
                "is_multi": bool(data.get("is_multi", data.get("is_multiple", False))),
                "force_ltr_choices": bool(a.get("force_ltr_choices")), "description": tr(rec, "description"), **fb}
        if isinstance(answers, list):
            out["_site_answers_was_list"] = True        # the mcp-gaps #4 bug on the live site
    elif t == "code_completion":
        codes = a.get("codes")
        out |= {"cc_type": a.get("type") or "python", "codes": json.loads(codes) if isinstance(codes, str) else codes,
                "extra_buttons": [b for b in [a.get("extra_buttons")] if b], "show_preview": bool(a.get("show_preview")),
                **fb}
        if a.get("show_console_output") is not None:
            out["show_console_output"] = bool(a.get("show_console_output"))
    elif t == "completion":
        answers = [{"regex": a[k], "positive": [], "negative": []}
                   for k in ("first_answer_regex", "second_answer_regex") if a.get(k)]
        out |= {"title": tr(rec, "title"), "content": tr(rec, "content"), "answers": answers,
                "description": tr(rec, "description"), **fb}
    elif t == "interactive":
        data = json.loads(tr(rec, "data") or "{}")
        out |= {"title": tr(rec, "title"), "choices": data.get("choices") or [], "contents": data.get("contents") or []}
    elif t == "chatbot":
        from .payloads import CHATBOT_KEYS
        out |= {"title": tr(rec, "title"), "description": tr(rec, "description"),
                "instructions": tr(rec, "instructions")}
        out |= {k: a[k] for k in CHATBOT_KEYS if a.get(k) is not None}
    else:
        out["_site"] = rec
    return out


def build(ws: Path, course_id: int) -> tuple[list[Finding], Path]:
    from . import payloads, sync
    need, tree = walk(ws, course_id)
    if need:
        raise ValueError(f"{len(need)} reads still missing: run `export next` and fetch them first")
    findings: list[Finding] = []
    course = tree["course"]
    ids: dict[str, int] = {"course": course_id}
    bp = {"blueprint_version": 1, "course": {"slug": (course.get("attributes") or {}).get("slug"),
                                             "title": tr(course, "title")},
          "fit": {"position": "(exported from the site)"}, "concepts": [], "chapters": []}
    content = ws / "content"
    for ci, ch in enumerate(sorted(tree["chapters"], key=lambda c: _order(c["rec"] or {})), 1):
        cid = f"c{ci:02d}"
        ids[cid] = ch["rec"]["id"]
        bch = {"id": cid, "title": tr(ch["rec"], "title"), "lessons": []}
        for li, le in enumerate(sorted(ch["lessons"], key=lambda x: _order(x["rec"] or {})), 1):
            lid = f"l{li:02d}"
            lkey = f"{cid}/{lid}"
            ids[lkey] = le["rec"]["id"]
            la = le["rec"].get("attributes") or {}
            d = content / cid / lid
            (d / "components").mkdir(parents=True, exist_ok=True)
            ble = {"id": lid, "title": tr(le["rec"], "title"),
                   "kind": "exercise" if la.get("itemable_type") == "problem" else "lesson",
                   "minutes": 12, "goal": tr(le["rec"], "description"), "sections": []}
            if not le["sections"] and tr(le["rec"], "description").strip():
                findings.append(Finding("EX-003", "warning", lkey, "classic lesson page (no sections): its body is "
                                        "in the item description; R3 says convert it to microlearning"))
            lmeta = {"id": lid, "title": ble["title"], "kind": ble["kind"], "icon": la.get("icon") or "b-book",
                     "has_editor": bool(la.get("has_editor")), "goal": ble["goal"], "sections": [],
                     "site_id": le["rec"]["id"]}
            for si, se in enumerate(sorted(le["sections"], key=lambda x: _order(x["rec"] or {})), 1):
                sid = f"s{si}"
                skey = f"{lkey}/{sid}"
                ids[skey] = se["rec"]["id"]
                bse = {"id": sid, "title": tr(se["rec"], "title"), "steps": []}
                lmeta["sections"].append({"id": sid, "title": bse["title"]})
                for ti, sub in enumerate(sorted(se["steps"], key=_order), 1):
                    stid = f"{sid}-{ti:02d}"
                    ids[f"{skey}/{stid}"] = sub["id"]
                    body = tr(sub, "description")
                    title = tr(sub, "title")
                    bst = {"id": stid, "title": title, "teaches": []}
                    for m in TOKEN_RE.finditer(body):
                        ttype, slug = m.group(1), m.group(2)
                        rec = tree["components"].get((ttype, slug))
                        local_t = LOCAL_TYPE[ttype]
                        bst["component"] = {"type": local_t, "slug": slug}
                        if rec is None:
                            findings.append(Finding("EX-001", "error", f"{lkey}/{stid}",
                                                    f"component {ttype} {slug!r} not found on the site"))
                            continue
                        ids[f"comp:{local_t}:{slug}"] = rec["id"]
                        comp = component_from_site(ttype, slug, rec)
                        if comp.pop("_site_answers_was_list", False):
                            findings.append(Finding("EX-002", "error", f"comp:{slug}",
                                                    "MCQ answers stored as a list on the site: the site marks the "
                                                    "first choice correct (mcp-gaps #4)"))
                        (d / "components" / f"{slug}.yaml").write_text(
                            yaml.safe_dump(comp, allow_unicode=True, sort_keys=False), encoding="utf-8")
                    front = yaml.safe_dump({"id": stid, "title": title, "site_id": sub["id"]},
                                           allow_unicode=True, sort_keys=False)
                    (d / f"{stid}.md").write_text(f"---\n{front}---\n{body.rstrip()}\n", encoding="utf-8")
                    bse["steps"].append(bst)
                ble["sections"].append(bse)
            (d / "lesson.yaml").write_text(yaml.safe_dump(lmeta, allow_unicode=True, sort_keys=False),
                                           encoding="utf-8")
            bch["lessons"].append(ble)
        bp["chapters"].append(bch)
    (ws / "blueprint.yaml").write_text(yaml.safe_dump(bp, allow_unicode=True, sort_keys=False), encoding="utf-8")
    # ledger: every exported record with its site id and the hash of what is now local
    led = sync.load_ledger(ws)
    for rec in payloads.build_records(ws):
        if rec.key in ids and rec.model:
            led["keys"][rec.key] = {"id": ids[rec.key], "model": rec.model, "hash": rec.hash,
                                    "version": None, "at": "export"}
    sync.save_ledger(ws, led)
    out = ["# خروجی دوره از سایت (export)", "",
           f"- دوره: {tr(course, 'title')} (id {course_id})",
           f"- فصل: {len(bp['chapters'])} · درس‌نامه: {sum(len(c['lessons']) for c in bp['chapters'])} · "
           f"زیربخش: {sum(len(s['steps']) for c in bp['chapters'] for le in c['lessons'] for s in le['sections'])} · "
           f"کامپوننت: {sum(1 for v in tree['components'].values() if v)}", ""]
    out += [f"- `{f.rule}` `{f.path}`: {f.message}" for f in findings] or ["- همهٔ کامپوننت‌ها پیدا شدن ✅"]
    out += ["", "blueprint.yaml فقط ساختار رو داره (بدون `teaches`/`assesses`)؛ در مرحلهٔ audit و change-spec کامل می‌شه."]
    (ws / ".jcs" / "export" / "findings.json").write_text(
        json.dumps([f.as_dict() for f in findings], ensure_ascii=False, indent=1), encoding="utf-8")
    p = ws / "reports" / "export.md"
    p.parent.mkdir(exist_ok=True)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return findings, p
