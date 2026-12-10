"""Shared pieces of the pages a human reads at a gate (plan, pilot, publish).

Rules for every gate page (decided with the human, 0.12):
- Plain Persian. No rule codes (R17, SPEC-016), ids (O1, c01/l03) or slugs in the main part;
  lessons are «فصل ۱، درس ۳: <title>».
- It starts with what the human has to decide: the open questions in `.jcs/questions.yaml`,
  each with the agent's recommendation, then how to answer.
- One screen of summary; everything else goes to a details file the human does not have to read.
"""
from __future__ import annotations

from pathlib import Path

import yaml

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

TYPE_FA = {"multi_choice": "چندگزینه‌ای", "code_completion": "تکمیل کد", "completion": "جای خالی",
           "interactive": "نظرسنجی", "chatbot": "چت‌بات", "web_preview": "وب‌پریوی",
           "dataset": "دیتاست", "blockpy": "بلاک‌پای", "problem": "تمرین کدی", "form": "فرم"}
ROLE_FA = {"starter": "دورهٔ شروع (استارتر)", "main": "دورهٔ اصلی", "side": "دورهٔ جانبی"}

HOW_TO_ANSWER = {
    "plan": ["اگه همه‌چی درسته، فقط بنویس «تأیید». اگه چیزی رو می‌خوای عوض کنی، همون رو با زبون خودت "
             "بنویس (مثلاً «سن رو ۱۰ تا ۱۴ کن» یا «درس ۳ رو حذف کن»)؛ اصلاح می‌شه و دوباره همین صفحه رو می‌بینی.",
             "بعد از تأیید، درس نمونه ساخته می‌شه. هر وقت خواستی می‌شه برگشت و طرح رو عوض کرد."],
    "pilot": ["پیش‌نمایش رو باز کن و درس رو مثل یه یادگیرنده بخون و سؤال‌هاش رو جواب بده.",
              "اگه خوبه بنویس «تأیید»؛ بقیهٔ درس‌ها با همین لحن و همین شکل ساخته می‌شن. هر نظری دربارهٔ "
              "لحن، طول یا سؤال‌ها بدی، برای همهٔ درس‌های بعدی هم قاعده می‌شه."],
    "publish": ["این تنها مرحله‌ایه که روی سایت چیزی نوشته می‌شه. همه‌چی غیرفعال ساخته می‌شه و تا خودت "
                "از پنل فعالش نکنی، کسی نمی‌بینه.",
                "برای تأیید باید دقیقاً این دستور رو تایپ کنی: `/jcs:approve publish` (جواب معمولی کافی نیست)."],
}


def fa(x) -> str:
    """Persian digits for numbers shown to the human."""
    return str(x).translate(FA_DIGITS)


def load_questions(ws: Path, gate: str) -> list[dict]:
    """Open questions for a gate from `.jcs/questions.yaml`:

        plan:
          - question: «دوره ۸ درس ۱۲ دقیقه‌ای باشه؟»
            recommend: «آره»
            why: «دوره‌های کوتاه‌تر بیشتر تموم می‌شن»
    """
    p = ws / ".jcs" / "questions.yaml"
    if not p.exists():
        return []
    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return []
    items = data.get(gate) if isinstance(data, dict) else None
    return [q for q in (items or []) if isinstance(q, dict) and q.get("question")]


def questions_block(ws: Path, gate: str) -> list[str]:
    qs = load_questions(ws, gate)
    out = ["## چیزهایی که باید تو تصمیم بگیری", ""]
    if not qs:
        out += ["سؤال بازی نیست. فقط خلاصهٔ پایین رو نگاه کن و اگه چیزی با چیزی که تو ذهنته فرق داره، بگو.", ""]
    for i, q in enumerate(qs, 1):
        line = f"{fa(i)}. **{q['question']}**"
        if q.get("recommend"):
            line += f"  \n   پیشنهاد من: {q['recommend']}"
            if q.get("why"):
                line += f" (چون {q['why']})"
        out.append(line)
    if qs:
        out.append("")
    out += ["## چطور جواب بدی", ""] + [f"- {t}" for t in HOW_TO_ANSWER[gate]] + [""]
    return out


def lesson_label(bp: dict, key: str) -> str:
    """«فصل ۱، درس ۳: دست تو کد» for `c01/l03` (the key itself if it is not in the blueprint)."""
    for ci, ch in enumerate(bp.get("chapters") or [], 1):
        if not isinstance(ch, dict):
            continue
        for li, le in enumerate(ch.get("lessons") or [], 1):
            if isinstance(le, dict) and f"{ch.get('id')}/{le.get('id')}" == key:
                return f"فصل {fa(ci)}، درس {fa(li)}: {le.get('title', '')}".rstrip(": ")
    return key


def track_label(slug: str | None) -> str:
    if not slug:
        return "-"
    from .snapshots import load_catalog
    for t in load_catalog().get("tracks", []):
        if t.get("slug") == slug:
            return t.get("title_fa") or slug
    return f"{slug} (مسیر تازه)"


def count_types(types: list[str]) -> str:
    """«۳ چندگزینه‌ای، ۱ وب‌پریوی»"""
    return "، ".join(f"{fa(types.count(t))} {TYPE_FA.get(t, t)}" for t in sorted(set(types))) or "بدون سؤال"


def findings_line(findings) -> str:
    errors = [f for f in findings if f.severity == "error"]
    warns = [f for f in findings if f.severity == "warning"]
    if not errors and not warns:
        return "بررسی خودکار: همه سبز ✅"
    parts = []
    if errors:
        parts.append(f"{fa(len(errors))} خطا")
    if warns:
        parts.append(f"{fa(len(warns))} هشدار")
    return "بررسی خودکار: " + " و ".join(parts) + " (فهرستش در فایل جزئیات؛ ایجنت باید خطاها رو قبل از تأیید رفع کنه)"


STEP_RE = __import__("re").compile(r"^(c\d+/l\d+)/(s\d+)/s(\d+)-(\d+)$")


def key_label(bp: dict, key: str) -> str:
    """Plain Persian place for a sync/lint key: «فصل ۱، درس ۲: …، زیربخش ۳» (key itself if unknown)."""
    if key == "course":
        return "خود دوره"
    if key.startswith("comp:"):
        parts = key.split(":")
        return TYPE_FA.get(parts[1], parts[1]) if len(parts) >= 3 else key
    m = STEP_RE.match(key)
    if m:
        return f"{lesson_label(bp, m.group(1))}، بخش {fa(int(m.group(3)))}، زیربخش {fa(int(m.group(4)))}"
    if key.count("/") == 2:                     # c01/l01/s1: a section
        lesson, sec = key.rsplit("/", 1)
        return f"{lesson_label(bp, lesson)}، بخش {fa(sec.lstrip('s'))}"
    if "/" in key:
        return lesson_label(bp, key)
    for ci, ch in enumerate(bp.get("chapters") or [], 1):
        if isinstance(ch, dict) and ch.get("id") == key:
            return f"فصل {fa(ci)}: {ch.get('title', '')}".rstrip(": ")
    return key


# machine messages the human sees at a gate, in plain Persian (rule id goes last, in parentheses)
MSG_FA = [
    ("IMAGE_PLACEHOLDER", "جای تصویر خالیه: اول تصویر رو تو J-Box آپلود کن و لینکش رو بذار"),
    ("VIDEO_PLACEHOLDER", "جای ویدیو خالیه: اول ویدیو رو آپلود کن و لینکش رو بذار"),
    ("placeholder left", "یه جای خالی (تصویر یا ویدیو) هنوز پر نشده"),
    ("trap button", "دکمه‌های تلهٔ چندتایی رو باید دستی تو پنل گذاشت"),
]


def msg_fa(message: str) -> str:
    for needle, text in MSG_FA:
        if needle in message:
            return text
    return message
