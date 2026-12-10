"""Sync the workspace to the Juniora site through the MCP tools, deterministically.

The CLI never talks to the site (OAuth MCP only). It plans; the `publisher` agent calls
the tools one at a time:

  sync plan     → .jcs/sync/plan.json + reports/sync-plan.md + reports/manual-steps.md
  sync next     → the next op: tool name + arguments with parent ids resolved
                  (refuses until gate 3 `publish` is approved)
  (publisher calls the tool)
  sync done N --response '<tool result JSON>'   → ledger key → site id, op marked done
  sync fetch-list → the get-*-full calls to make after apply (saved to .jcs/sync/remote/)
  sync verify   → compares the remote copies with the local payloads → reports/sync-verify.md

Ledger (.jcs/ledger.json): {"records": [hook log…], "keys": {key: {id, model, hash, version}}}.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import yaml

from . import paths, payloads
from .spec_lint import Finding
from .workspace import StateError, load_state

SYNC_DIR = Path(".jcs") / "sync"


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def load_ledger(ws: Path) -> dict:
    p = ws / ".jcs" / "ledger.json"
    try:
        led = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        led = {}
    led.setdefault("records", [])
    led.setdefault("keys", {})
    return led


def save_ledger(ws: Path, led: dict) -> None:
    (ws / ".jcs" / "ledger.json").write_text(json.dumps(led, ensure_ascii=False, indent=2), encoding="utf-8")


def _plan_path(ws: Path) -> Path:
    return ws / SYNC_DIR / "plan.json"


def load_plan(ws: Path) -> dict:
    p = _plan_path(ws)
    if not p.exists():
        raise StateError("no sync plan: run `sync plan` first")
    return json.loads(p.read_text(encoding="utf-8"))


def _save_plan(ws: Path, plan: dict) -> None:
    p = _plan_path(ws)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------- plan
def make_plan(ws: Path, machine_findings: list[Finding] | None = None) -> dict:
    led = load_ledger(ws)
    keys = led["keys"]
    records = payloads.build_records(ws)
    ops, manual, unchanged = [], [], 0
    for rec in records:
        have = keys.get(rec.key)
        if rec.model is None:
            manual.append({"key": rec.key, "title": rec.title, "why": rec.manual or "no MCP tool"})
            continue
        if rec.manual:
            manual.append({"key": rec.key, "title": rec.title, "why": rec.manual})
        if have and have.get("hash") == rec.hash:
            unchanged += 1
            continue
        op = "update" if have else "create"
        ops.append({"n": len(ops) + 1, "op": op, "key": rec.key, "kind": rec.kind, "model": rec.model,
                    "tool": f"{op}-{rec.model}-tool", "title": rec.title, "payload": rec.payload,
                    "hash": rec.hash, "id": (have or {}).get("id"), "blocked": rec.blocked, "done": False})
    local_keys = {r.key for r in records}
    orphans = sorted(k for k in keys if k not in local_keys)
    errors = [f for f in (machine_findings or []) if f.severity == "error"]
    plan = {"made_at": _now(), "ops": ops, "manual": manual, "unchanged": unchanged, "orphans": orphans,
            "machine_errors": [f"{f.rule} {f.path}: {f.message}" for f in errors]}
    _save_plan(ws, plan)
    write_plan_report(ws, plan)
    write_manual_steps(ws, plan)
    return plan


def write_plan_report(ws: Path, plan: dict) -> Path:
    ops = plan["ops"]
    creates = sum(o["op"] == "create" for o in ops)
    updates = sum(o["op"] == "update" for o in ops)
    blocked = [o for o in ops if o["blocked"]]
    from . import gatepage as gp
    bp_path = ws / "blueprint.yaml"
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    out = ["# انتشار روی سایت", "",
           f"قراره {gp.fa(creates)} چیز روی سایت ساخته و {gp.fa(updates)} چیز به‌روز بشه"
           + (f"؛ **{gp.fa(len(blocked) + len(plan['machine_errors']))} مشکل جلوی انتشار رو گرفته** (پایین)"
              if blocked or plan["machine_errors"] else "")
           + f". بعدش {gp.fa(len(plan['manual']))} کار دستی در پنل می‌مونه (`reports/manual-steps.md`).", ""]
    if paths.is_playground(ws):
        out += ["این دوره توی مسیر آزمایشی ایجنت (`agent-playground`) است و **غیرفعال می‌مونه**: "
                "یادگیرنده‌ها نمی‌بیننش، ولی تو با حساب ادمین می‌تونی ببینیش.", ""]
    out += gp.questions_block(ws, "publish")
    out += _escalated_block(ws, bp)
    out += ["## جزئیات", "",
           f"- ساختنی: {gp.fa(creates)} · به‌روزرسانی: {gp.fa(updates)} · بدون تغییر: {gp.fa(plan['unchanged'])} · "
           f"کار دستی: {gp.fa(len(plan['manual']))}",
           f"- مسدود: {gp.fa(len(blocked))} · خطای بررسی خودکار: {gp.fa(len(plan['machine_errors']))}", "",
           "همهٔ رکوردهای تازه روی سایت **غیرفعال** ساخته می‌شن. هر به‌روزرسانی یه نسخه می‌سازه که از "
           "پنل قابل برگشته. ابزار جونیورا چیزی رو حذف نمی‌کنه.", ""]
    if plan["machine_errors"] or blocked:
        out += ["## باید قبل از انتشار رفع بشه", ""]
        out += [f"- {e}" for e in plan["machine_errors"]]
        out += [f"- {gp.key_label(bp, o['key'])}: {'؛ '.join(dict.fromkeys(gp.msg_fa(b) for b in o['blocked']))}"
                for o in blocked]
        out.append("")
    cc_updates = [o for o in ops if o["op"] == "update" and o["model"].endswith("code-completion-question")]
    if cc_updates:
        out += ["## هشدار", "", "به‌روزرسانی این سؤال‌های تکمیل کد `codes_hash` رو عوض می‌کنه و جواب‌های قبلی "
                "شاگردها باطل می‌شه:", ""] + [f"- `{o['key']}`" for o in cc_updates] + [""]
    out += ["## ترتیب کارها", "", "| # | کار | کجا | عنوان |", "|---|---|---|---|"]
    op_fa = {"create": "ساختن", "update": "به‌روزرسانی"}
    for o in ops:
        out.append(f"| {gp.fa(o['n'])} | {op_fa.get(o['op'], o['op'])} | {gp.key_label(bp, o['key'])} | {o['title']} |")
    if plan["orphans"]:
        out += ["", "## روی سایت هست ولی دیگه در دوره نیست", ""]
        out += [f"- `{k}` (حذف با MCP ممکن نیست؛ در manual-steps.md)" for k in plan["orphans"]]
    p = ws / "reports" / "sync-plan.md"
    p.parent.mkdir(exist_ok=True)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return p


def _escalated_block(ws: Path, bp: dict) -> list[str]:
    """Lessons whose review loop stopped after the last round with issues still open (the human decides)."""
    try:
        from .report import lesson_statuses
        sts = [s for s in lesson_statuses(ws) if s.verdict == "ESCALATE"]
    except Exception:                                    # no reviews yet, or a broken review file
        return []
    if not sts:
        return []
    from . import gatepage as gp
    sev = {"blocker": "جدی", "major": "متوسط", "minor": "ریز"}
    out = ["## ایرادهایی که بعد از بازبینی مونده", "",
           "بازبینی خودکار این درس‌ها رو بعد از آخرین دور کامل قبول نکرد. اگه با همین ایرادها منتشر بشه اشکال "
           "نداره، تأیید کن؛ وگرنه بگو کدومش درست بشه. جزئیات: `reports/qa.md`.", ""]
    for s in sts:
        counts = {}
        for i in s.open_issues:
            counts[i["severity"]] = counts.get(i["severity"], 0) + 1
        what = "، ".join(f"{gp.fa(n)} ایراد {sev.get(k, k)}" for k, n in counts.items()) or "امتیاز پایین"
        out.append(f"- {gp.lesson_label(bp, s.lesson)}: {what}")
    return out + [""]


def write_manual_steps(ws: Path, plan: dict) -> Path:
    from . import gatepage as gp
    led = load_ledger(ws)
    bp_path = ws / "blueprint.yaml"
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    def where(o: dict) -> str:
        label = gp.key_label(bp, o["key"])
        return label if o.get("kind") in ("chapter", "lesson") and label != o["key"] else f"{label}: {o['title']}"
    out = ["# کارهای دستی در پنل جونیورا", "",
           "ابزار جونیورا این کارها رو نمی‌تونه انجام بده. بعد از هر کار تیکش رو بزن.", ""]
    struct = [o for o in plan["ops"] if o["op"] == "create" and o["kind"] in ("course", "chapter", "lesson")]
    if paths.is_playground(ws):
        out += ["## {N}فعال نکن: دورهٔ مسیر آزمایشی", "",
                f"این دوره توی مسیر `{paths.PLAYGROUND_TRACK}` است و **خود دوره باید غیرفعال بمونه**. "
                "غیرفعال یعنی یادگیرنده‌ها نمی‌بیننش، ولی ادمین‌ها می‌بیننش و آمارش توی Metabase هست.", "",
                "- [ ] دوره رو با حساب ادمین باز کن و ببین (روی گوشی هم).",
                "- [ ] فقط اگه برای دیدن لازم شد، فصل‌ها و درس‌های داخلش رو فعال کن؛ خود دوره هرگز.", ""]
        out += [f"- {where(o)}" + (" ← **غیرفعال بمونه**" if o["kind"] == "course" else "")
                for o in struct] or ["- (چیز تازه‌ای ساخته نمی‌شه)"]
    else:
        out += ["## {N}فعال کردن", "",
                "هر چیزی که ابزار جونیورا می‌سازه غیرفعاله. بعد از بررسی نهایی، این‌ها رو در پنل فعال کن:", ""]
        out += [f"- [ ] {where(o)}" for o in struct] or ["- (چیز تازه‌ای ساخته نمی‌شه)"]
    groups: dict[str, list[dict]] = {}
    for m in plan["manual"]:
        kind = "web" if "web preview" in m["why"] else ("ex" if m["why"].startswith("exercise") else "other")
        groups.setdefault(kind, []).append(m)
    if groups.get("web"):
        out += ["", "## {N}ساختن وب‌پریوی‌ها", ""]
        for m in groups["web"]:
            slug = m["key"].split(":")[-1]
            out.append(f"- [ ] «{m['title']}»: تو پنل یه وب‌پریوی با شناسهٔ `{slug}` بساز و فایل "
                       f"`web-previews/{slug}.zip` رو براش آپلود کن.")
    if groups.get("ex"):
        out += ["", "## {N}تمرین‌ها و جاج", ""] + [f"- [ ] «{m['title']}»: {m['why']}" for m in groups["ex"]]
    if groups.get("other"):
        out += ["", "## {N}کامپوننت‌هایی که ابزار جونیورا نمی‌سازه", ""]
        out += [f"- [ ] «{m['title']}» (`{m['key']}`): {m['why']}" for m in groups["other"]]
    uploads = [o for o in plan["ops"] for b in o["blocked"] if "IMAGE_PLACEHOLDER" in b]
    out += ["", "## {N}آپلود تصویر و ویدیو در J-Box", ""]
    out += [f"- [ ] {gp.key_label(bp, o['key'])}: فایل رو آپلود کن و لینکش رو جای تصویر خالی بذار"
            for o in dict((o["key"], o) for o in uploads).values()] or ["- (جای خالی‌ای نمونده)"]
    multi = [o for o in plan["ops"] for b in o["blocked"] if "trap button" in b]
    if multi:
        out += ["", "## {N}دکمه‌های تلهٔ چندتایی", ""] + [f"- [ ] {where(o)}: دکمه‌های تله رو در پنل بذار"
                                                       for o in multi]
    if plan["orphans"]:
        out += ["", "## {N}رکوردهای قدیمی (ابزار جونیورا حذف نداره)", ""]
        for k in plan["orphans"]:
            out.append(f"- [ ] `{k}` (id {led['keys'][k].get('id')}): در پنل غیرفعال یا حذفش کن")
    n = 0
    for i, line in enumerate(out):
        if line.startswith("## {N}"):
            n += 1
            out[i] = f"## {gp.fa(n)}. " + line[len("## {N}"):]
    p = ws / "reports" / "manual-steps.md"
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return p


# ---------------------------------------------------------------------------- apply
def _resolve(value, keys: dict):
    if isinstance(value, str) and value.startswith("$ref:"):
        k = value[5:]
        if k not in keys or not keys[k].get("id"):
            raise StateError(f"parent {k!r} has no site id yet; its create op must run first")
        return keys[k]["id"]
    if isinstance(value, dict):
        return {k: _resolve(v, keys) for k, v in value.items()}
    return value


def next_op(ws: Path) -> dict | None:
    st = load_state(ws)
    if not st["gates"]["publish"]["approved"]:
        raise StateError("gate 3 (publish) is not approved: the human runs /jcs:approve publish first")
    plan = load_plan(ws)
    if plan.get("machine_errors"):
        raise StateError("the plan has lint/test errors; fix them and run `sync plan` again")
    keys = load_ledger(ws)["keys"]
    for o in plan["ops"]:
        if o["done"] or o["blocked"]:
            continue
        args = _resolve(o["payload"], keys)
        if o["op"] == "update":
            args = {"id": o["id"], **args}
        return {"n": o["n"], "tool": o["tool"], "key": o["key"], "arguments": args,
                "remaining": sum(not x["done"] and not x["blocked"] for x in plan["ops"])}
    return None


def _parse_response(text: str) -> dict:
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return {}
    if isinstance(data, list):
        for block in data:
            if isinstance(block, dict) and "text" in block:
                return _parse_response(block["text"])
        return {}
    if isinstance(data, dict) and isinstance(data.get("content"), list):
        return _parse_response(json.dumps(data["content"]))
    return data if isinstance(data, dict) else {}


def _find(d, *names):
    if isinstance(d, dict):
        for n in names:
            if n in d and not isinstance(d[n], (dict, list)):
                return d[n]
        for v in d.values():
            got = _find(v, *names)
            if got is not None:
                return got
    return None


def mark_done(ws: Path, n: int, response: str | None = None, site_id: int | None = None) -> dict:
    plan = load_plan(ws)
    op = next((o for o in plan["ops"] if o["n"] == n), None)
    if op is None:
        raise StateError(f"no op #{n} in the plan")
    resp = _parse_response(response) if response else {}
    rid = site_id or op.get("id") or _find(resp, "id")
    if not rid:
        raise StateError("no site id: pass --id or the tool response with --response")
    led = load_ledger(ws)
    led["keys"][op["key"]] = {"id": int(rid), "model": op["model"], "hash": op["hash"],
                              "version": _find(resp, "version", "current_version"), "at": _now()}
    save_ledger(ws, led)
    op["done"] = True
    _save_plan(ws, plan)
    return op


# ---------------------------------------------------------------------------- verify
def _safe(key: str) -> str:
    return key.replace("/", "__").replace(":", "_")


def fetch_list(ws: Path) -> list[dict]:
    keys = load_ledger(ws)["keys"]
    remote = ws / SYNC_DIR / "remote"
    return [{"key": k, "tool": f"get-{v['model']}-full-tool", "arguments": {"id": v["id"]},
             "save_as": (remote / f"{_safe(k)}.json").relative_to(ws).as_posix()}
            for k, v in sorted(keys.items()) if v.get("model")]


def _norm_json(text):
    try:
        return json.loads(text) if isinstance(text, str) else text
    except json.JSONDecodeError:
        return text


def compare(local: dict, remote: dict) -> list[str]:
    """Differences between a local payload and a get-*-full result (fields we sent only)."""
    attrs = remote.get("attributes") or {}
    trans = remote.get("translations") or {}
    diffs = []
    for k, v in local.items():
        if isinstance(v, str) and v.startswith("$ref:"):
            continue
        if k == "order":
            continue                # the site renumbers; verify checks sibling order instead
        if isinstance(v, dict) and "fa" in v:
            got = (trans.get(k) or {}).get("fa")
            if got is None:
                got = (_norm_json(attrs.get(k)) or {}).get("fa") if isinstance(_norm_json(attrs.get(k)), dict) else None
            want = v["fa"]
            if k == "data":
                want_j, got_j = _norm_json(want), _norm_json(got)
                if isinstance(want_j, dict) and isinstance(got_j, dict):
                    for sub in ("choices", "answers", "contents"):
                        if sub == "answers" and sub in want_j and sub in got_j \
                                and payloads.mcq_correct(want_j[sub]) == payloads.mcq_correct(got_j[sub]):
                            continue        # the site returns {"0": true} as [true]
                        if sub in want_j and want_j.get(sub) != got_j.get(sub):
                            diffs.append(f"data.{sub}: site {got_j.get(sub)!r} ≠ local {want_j.get(sub)!r}")
                    continue
            if (got or "").strip() != (want or "").strip():
                diffs.append(f"{k}: site text differs ({len(got or '')} vs {len(want or '')} chars)")
        elif k == "codes":
            if _norm_json(attrs.get(k)) != _norm_json(v):
                diffs.append("codes differ")
        elif k in attrs:
            got = attrs[k]
            if isinstance(v, bool):
                got = bool(got)
            if got != v and str(got) != str(v):
                diffs.append(f"{k}: site {got!r} ≠ local {v!r}")
    return diffs


def _order_findings(siblings: dict[str, list[tuple]]) -> list[Finding]:
    """The site gives new records its own running order numbers, so only the
    relative order of siblings (same parent) has to match the local order."""
    out = []
    for group in siblings.values():
        group.sort(key=lambda x: x[0])
        for (_, a, ka), (_, b, kb) in zip(group, group[1:]):
            try:
                ok = a is not None and b is not None and float(a) < float(b)
            except (TypeError, ValueError):
                ok = False
            if not ok:
                out.append(Finding("SV-003", "error", kb,
                                   f"order: on the site it does not come after `{ka}` (site {a!r} then {b!r})"))
    return out


def verify(ws: Path) -> tuple[list[Finding], Path]:
    records = {r.key: r for r in payloads.build_records(ws)}
    findings: list[Finding] = []
    siblings: dict[str, list[tuple]] = {}
    for item in fetch_list(ws):
        path = ws / item["save_as"]
        rec = records.get(item["key"])
        if rec is None:
            continue
        if not path.exists():
            findings.append(Finding("SV-001", "error", item["key"], f"remote copy missing: {item['save_as']}"))
            continue
        remote = json.loads(path.read_text(encoding="utf-8"))
        for d in compare(rec.payload, remote):
            findings.append(Finding("SV-002", "error", item["key"], d))
        if "order" in rec.payload:
            parent = next((v for v in rec.payload.values() if isinstance(v, str) and v.startswith("$ref:")), "")
            got = (remote.get("attributes") or {}).get("order")
            siblings.setdefault(parent, []).append((rec.payload["order"], got, item["key"]))
    findings += _order_findings(siblings)
    out = ["# بررسی بعد از انتشار (sync verify)", "",
           f"- رکوردهای بررسی‌شده: {len(fetch_list(ws))} · اختلاف: {len(findings)}", ""]
    out += [f"- `{f.path}`: {f.message}" for f in findings] or ["- همه با نسخهٔ محلی یکی‌ان ✅"]
    p = ws / "reports" / "sync-verify.md"
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return findings, p


def plan_summary(plan: dict) -> str:
    ops = plan["ops"]
    return (f"{sum(o['op'] == 'create' for o in ops)} create, {sum(o['op'] == 'update' for o in ops)} update, "
            f"{plan['unchanged']} unchanged, {len(plan['manual'])} manual, "
            f"{sum(bool(o['blocked']) for o in ops)} blocked, {len(plan['machine_errors'])} lint/test errors")

