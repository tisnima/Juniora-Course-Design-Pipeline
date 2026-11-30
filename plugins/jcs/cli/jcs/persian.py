"""Mechanical Persian orthography checks from the Academy's «دستور خطّ فارسی».

Ported from skills/persian-style/scripts/check_persian.py (the user's
persian-writing-conventions skill) and adapted to Juniora house rules:
- the ezafe after a silent «ه» is «هٔ» (user decision 2026-11-30), so «ه‌ی» is flagged;
- tashdid is not required (only for ambiguous words; not machine-checkable);
- course text is spoken Persian, which the Academy text does not cover, so only
  orthography is checked here (register rules live in lint.py LL-007).
Each function returns a list of (rule, severity, message); lint.py adds the location.
"""
from __future__ import annotations

import re
from functools import lru_cache

from . import paths

ZWNJ = "‌"
LETTER = "[ء-غف-يٱ-ۓۺ-ۼپچژگکیۀ]"
HARAKAT = re.compile("[ً-ْٰ]")
WB_L = f"(?<!{LETTER})"
WB_R = f"(?!{LETTER})"
NON_JOINERS = "ادذرزژوآأؤ"  # ا د ذ ر ز ژ و آ أ ؤ

# called wrong explicitly by the source (hamza on its seat)
MISSPELLINGS = {
    "رییس": "رئیس", "ارایه": "ارائه", "جزیی": "جزئی", "قرایت": "قرائت",
    "مسیله": "مسئله", "مساله": "مسئله", "مسوول": "مسئول", "مسؤول": "مسئول",
    "مسوولیت": "مسئولیت", "مسؤولیت": "مسئولیت", "تیاتر": "تئاتر",
    "جرات": "جرئت", "رییسه": "رئیسه", "لییم": "لئیم",
}
ARABIC_DIGITS = "٠-٩"
SUFFIXES_AFTER_HE = ("ای", "ام", "ات", "اش", "ایم", "اید", "اند")


def _word_re(words) -> re.Pattern:
    alts = "|".join(sorted((re.escape(w) for w in words), key=len, reverse=True))
    return re.compile(f"{WB_L}({alts}){WB_R}")


@lru_cache(maxsize=1)
def variants() -> dict[str, tuple[str, str]]:
    """Non-preferred spelling -> (preferred, note), from knowledge/persian/variants.tsv."""
    out = {}
    path = paths.KNOWLEDGE / "persian" / "variants.tsv"
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        wrong, pref, _page, *note = line.split("\t")
        out[wrong] = (pref, (note or [""])[0])
    return out


@lru_cache(maxsize=1)
def _variant_re() -> re.Pattern:
    return _word_re(variants())


_MISS_RE = _word_re(MISSPELLINGS)
_EZAFE_RE = re.compile(f"{WB_L}({LETTER}*{LETTER}ه)[ {ZWNJ}]ی{WB_R}")
_HE_SPACE_RE = re.compile(f"{LETTER}ه ({'|'.join(SUFFIXES_AFTER_HE)}){WB_R}")
_HA_GLUED_RE = re.compile(f"{LETTER}*({LETTER})هها{WB_R}")
_ZWNJ_BAD_RE = re.compile(f"{ZWNJ}{{2,}}|{ZWNJ}(?= )|(?<= ){ZWNJ}")


def check(line: str) -> list[tuple[str, str, str]]:
    """Orthography findings for one line of (already masked) Persian prose."""
    out = []
    bare = HARAKAT.sub("", line)
    if "ى" in line:  # Arabic alef maqsura used as ی
        out.append(("LL-001", "error", "Arabic «ى» → Persian «ی»"))
    if re.search(f"[{ARABIC_DIGITS}]", line):
        out.append(("LL-001", "error", "Arabic-Indic digits → Persian «۰-۹»"))
    for m in _MISS_RE.finditer(bare):
        out.append(("LL-012", "error", f"«{m.group(1)}» → «{MISSPELLINGS[m.group(1)]}» (hamza on its seat)"))
    for m in _variant_re().finditer(bare):
        pref, note = variants()[m.group(1)]
        out.append(("LL-013", "warning", f"«{m.group(1)}» → «{pref}» (Academy preferred spelling)"
                    + (f"; {note}" if note else "")))
    for m in _EZAFE_RE.finditer(bare):
        word = m.group(1)
        out.append(("LL-014", "warning", f"ezafe after silent «ه» is «هٔ»: «{word}ٔ» not «{word}{ZWNJ}ی» "
                    "(house rule 2026-11-30; ignore if the ه is pronounced)"))
    for m in _HE_SPACE_RE.finditer(bare):
        out.append(("LL-015", "warning", f"after silent «ه» write a half-space: «…ه{ZWNJ}{m.group(1)}»"))
    for m in _HA_GLUED_RE.finditer(bare):
        if m.group(1) not in NON_JOINERS:
            out.append(("LL-015", "warning", f"«{m.group(0)}» → «{m.group(0)[:-2]}{ZWNJ}ها» (plural after «ه»)"))
    if _ZWNJ_BAD_RE.search(line):
        out.append(("LL-016", "error", "stray or doubled half-space (next to a space, or two in a row)"))
    return out
