#!/usr/bin/env python3
"""(Copied unchanged from the user's persian-writing-conventions skill, 2026-11-30;
`jcs lint` runs the same checks as LL-001/012-016 through cli/jcs/persian.py.)

Lint Persian text against the Farhangestan «دستور خطّ فارسی» conventions.

    python3 check_persian.py FILE [FILE ...]      # or pipe text on stdin
    python3 check_persian.py --fix FILE           # apply only the unambiguous fixes in place
    python3 check_persian.py --no-typo FILE       # skip general punctuation checks

Only mechanically decidable rules are checked; the checker cannot see meaning
(e.g. «می» the prefix vs. «می» = wine, silent vs. pronounced final «ه»), so
warnings need human/LLM judgement. Levels:
  error  – wrong by the rules, safe to auto-fix with --fix
  warn   – almost always wrong; check context
  info   – style / typography worth a look
Exit status: 1 if any error or warn was reported, else 0. Stdlib only.
"""
import argparse
import re
import sys
from pathlib import Path

ZWNJ = "‌"
LETTER = r"[ء-غف-يٱ-ۓۺ-ۼپچژگکیۀ]"
HARAKAT = re.compile(r"[ً-ْٰ]")
WB_L = rf"(?<!{LETTER})"   # a word boundary for Persian: not preceded by a letter
WB_R = rf"(?!{LETTER})"    # ZWNJ, space, punctuation all count as boundaries
NON_JOINERS = "ادذرزژوآأؤ"

# Explicitly called wrong in the source (p. 42 footnote; hamza rules pp. 49–50).
MISSPELLINGS = {
    "رییس": "رئیس", "ارایه": "ارائه", "جزیی": "جزئی", "قرایت": "قرائت",
    "مسیله": "مسئله", "مساله": "مسئله", "مسوول": "مسئول", "مسؤول": "مسئول",
    "مسوولیت": "مسئولیت", "مسؤولیت": "مسئولیت", "تیاتر": "تئاتر",
    "جرات": "جرئت", "رییسه": "رئیسه", "لییم": "لئیم",
}
ARABIC_LETTERS = {"ي": "ی", "ك": "ک", "ى": "ی"}
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹")


def load_variants():
    path = Path(__file__).with_name("variants.tsv")
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        wrong, pref, page, *note = line.split("\t")
        out[wrong] = (pref, page, (note or [""])[0])
    return out


def word_re(words):
    alts = "|".join(sorted((re.escape(w) for w in words), key=len, reverse=True))
    return re.compile(rf"{WB_L}({alts}){WB_R}")


class Checker:
    def __init__(self, typo=True):
        self.typo = typo
        self.variants = load_variants()
        self.variant_re = word_re(self.variants)
        self.miss_re = word_re(MISSPELLINGS)

    def check_line(self, line):
        """Yield (col, level, rule, message). Matching ignores harakat."""
        # Strip harakat for matching but keep a column map back to the original.
        idx = [i for i, ch in enumerate(line) if not HARAKAT.match(ch)]
        bare = "".join(line[i] for i in idx)
        col = lambda m: idx[m.start()] + 1 if m.start() < len(idx) else len(line)

        for ch, rep in ARABIC_LETTERS.items():
            for m in re.finditer(ch, line):
                yield m.start() + 1, "error", "arabic-letter", f"Arabic «{ch}» → Persian «{rep}»"
        for m in re.finditer(r"[٠-٩]+", line):
            yield m.start() + 1, "error", "arabic-digit", f"Arabic-Indic digits «{m.group()}» → «{m.group().translate(ARABIC_DIGITS)}»"
        for m in self.miss_re.finditer(bare):
            yield col(m), "error", "hamza", f"«{m.group(1)}» → «{MISSPELLINGS[m.group(1)]}» (hamza on its seat)"
        for m in self.variant_re.finditer(bare):
            pref, page, note = self.variants[m.group(1)]
            extra = f" — {note}" if note else ""
            yield col(m), "warn", "variant", f"«{m.group(1)}»: Farhangestan prefers «{pref}» (source p. {page}){extra}"

        # می/نمی/همی + space before a verb stem → ZWNJ
        for m in re.finditer(rf"{WB_L}((?:ن|ب)?می|همی) (?={LETTER})", bare):
            yield col(m), "warn", "mi-zwnj", f"«{m.group(1)} …» — verbal prefix takes a half-space: «{m.group(1)}{ZWNJ}…» (unless «همی» is emphatic or «می» = wine)"
        # silent ه + space + ای/ام/… → ZWNJ, not a space
        for m in re.finditer(rf"{LETTER}ه (ای|ام|ات|اش|ایم|اید|اند){WB_R}", bare):
            yield col(m) + 1, "warn", "he-suffix", f"«…ه {m.group(1)}» — after silent «ه» write «…ه{ZWNJ}{m.group(1)}» (half-space)"
        # ezafe after silent ه written «ه ی» / «ه‌ی»
        for m in re.finditer(rf"{LETTER}ه[ {ZWNJ}]ی{WB_R}", bare):
            yield col(m) + 1, "warn", "he-ezafe", "ezafe after silent «ه» is written «هٔ» (e.g. «خانهٔ من»), not «ه ی» / «ه‌ی»"
        # plural ها glued to a final ه. After a joining letter (خانه، فقیه) it must be «…ه‌ها»;
        # after a non-joiner it may join only if the ه is pronounced (کوهها، گرهها، but دره‌ها).
        for m in re.finditer(rf"{LETTER}*({LETTER})هها{WB_R}", bare):
            if m.group(1) in NON_JOINERS:
                yield col(m), "info", "ha-plural", f"«{m.group()}» — fine if the final «ه» is pronounced (کوهها); if silent write «…ه{ZWNJ}ها»"
            else:
                yield col(m), "warn", "ha-plural", f"«{m.group()}» — after «ه» preceded by a joining letter the plural is «…ه{ZWNJ}ها» (خانه‌ها، فقیه‌ها)"
        # ZWNJ hygiene
        for m in re.finditer(f"{ZWNJ}{{2,}}|{ZWNJ}(?= )|(?<= ){ZWNJ}|^{ZWNJ}|{ZWNJ}$", line):
            yield m.start() + 1, "error", "zwnj", "stray/doubled half-space (ZWNJ next to a space, doubled, or at a line edge)"
        for m in re.finditer(f"[{NON_JOINERS}]{ZWNJ}", line):
            yield m.start() + 1, "info", "zwnj-nonjoiner", f"half-space after non-joining «{m.group()[0]}» is redundant («بی‌فاصله» rule: nothing needed)"
        if "ـ" in line:
            yield line.index("ـ") + 1, "info", "kashida", "kashida/tatweel «ـ» in running text"

        if self.typo and re.search(LETTER, line):
            for m in re.finditer(rf"(?<={LETTER})\s*([,;?])", line):
                rep = {",": "،", ";": "؛", "?": "؟"}[m.group(1)]
                yield m.start(1) + 1, "info", "punct", f"Latin «{m.group(1)}» in Persian text → «{rep}»"
            for m in re.finditer(r" +([،؛؟.!:»)])", line):
                yield m.start() + 1, "info", "punct-space", f"no space before «{m.group(1)}»"
            for m in re.finditer(r"([«(]) +", line):
                yield m.start() + 1, "info", "punct-space", f"no space after «{m.group(1)}»"

    def fix_line(self, line):
        for ch, rep in ARABIC_LETTERS.items():
            line = line.replace(ch, rep)
        line = line.translate(ARABIC_DIGITS)
        line = self.miss_re.sub(lambda m: MISSPELLINGS[m.group(1)], line)  # harakat-free forms only
        line = re.sub(f"{ZWNJ}{{2,}}", ZWNJ, line)
        line = re.sub(f" {ZWNJ}|{ZWNJ} ", " ", line)
        return line


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--fix", action="store_true", help="apply unambiguous (error-level) fixes in place")
    ap.add_argument("--no-typo", action="store_true", help="skip general punctuation checks")
    args = ap.parse_args()
    ck = Checker(typo=not args.no_typo)
    sources = [(f, Path(f).read_text(encoding="utf-8")) for f in args.files] or [("<stdin>", sys.stdin.read())]
    bad = 0
    for name, text in sources:
        if args.fix and name != "<stdin>":
            fixed = "\n".join(ck.fix_line(l) for l in text.split("\n"))
            if fixed != text:
                Path(name).write_text(fixed, encoding="utf-8")
                text = fixed
        for n, line in enumerate(text.splitlines(), 1):
            for c, level, rule, msg in sorted(ck.check_line(line)):
                print(f"{name}:{n}:{c}: {level} [{rule}] {msg}")
                bad += level in ("error", "warn")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
