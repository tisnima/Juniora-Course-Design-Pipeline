> **Source:** copied from `Desktop/juniora-skill` (2026-11-30). Links like `references/platform/…` or `references/judges/…` point to that old skill; in jcs use skills `juniora-product`, `juniora-mcp-guide`, `comp-*` instead. `knowledge/house-rules.md` overrides anything here.

# قواعد نوشتاری فارسی جونیورا — Juniora Persian Writing Rules

The authoritative guide for any Persian prose produced for Juniora. Load this whenever you write or revise a درسنامه, تمرین, or component text.

> **The headline difference from Quera:** Juniora's audience is kids and teens (۸ تا ۱۶ سال). The tone is **محاوره‌ای و صمیمانه (conversational and warm)**, the learner is addressed as **«تو» (second-person singular)**, and verbs are **colloquial** (`می‌شه`, `می‌تونی`). This is the *opposite* of Quera's formal first-person-plural register. Do not slip into `می‌شود` / `می‌توانید`.

---

## 1. Terminology (use Juniora's names)

| Concept | Use | Don't use |
| :-- | :-- | :-- |
| Teaching item | **درسنامه** | `درس` |
| Graded item | **تمرین** | `درس` |
| Track / Course / Chapter | **مسیر / دوره / فصل** | — |
| Section / Subsection | **بخش / زیربخش** | — |
| Interactive widget | **کامپوننت (میکرولرنینگ)** | — |
| In-lesson AI | **جویا** | — |

Full hierarchy: `references/platform/terminology.md`. Juniora is a Quera product, so when you talk about **grading code exercises**, the words «جاج» / «کوئرا» legitimately appear (`references/judges/`).

---

## 2. Tone and register — conversational, «تو», colloquial

This is the heart of Juniora's voice. Document everything against these:

- **محاوره‌ای و صمیمانه.** Friendly, warm, like a fun mentor talking to a kid — never a dry textbook, never corporate.
- **Address the learner as «تو».** `یاد می‌گیری`, `می‌تونی`, `با فشردن دکمه ادامه وارد زیربخش بعد می‌شی`, `بنظرت ...`. **Never** the formal `یاد می‌گیرید` / `می‌توانید` / `شما`.
- **Use colloquial verb forms** in body prose:

  | Formal (Quera) | Colloquial (Juniora) |
  | :-- | :-- |
  | می‌شود | **می‌شه** |
  | می‌توانیم / می‌توانی | **می‌تونیم / می‌تونی** |
  | می‌کند / می‌کنیم | **می‌کنه / می‌کنیم** |
  | است | **هست** (or the joined `ـه`: «ساده‌ست») |
  | می‌خواهیم | **می‌خوایم** |
  | برویم | **بریم** |
  | آن‌ها | **اون‌ها** |
  | این‌طور / آن‌قدر | **این‌طور / اون‌قدر** |
  | نمی‌شود | **نمی‌شه** |

- **«ما» for shared actions is fine** in the warm register («بیا با هم ببینیم»، «حالا می‌سازیم») — but the *learner* is still «تو».
- **Keep it simple and concrete.** Pick the shortest correct word. Avoid abstract, decorative vocabulary.
- **Don't anthropomorphize lifeless things.** «خیابان‌ها از کثیفی رنج می‌برند» (wrong) → «خیابان‌ها کثیفه» (right). Avoid translation-flavored phrases like «در … زندگی کردن» for concepts/objects, or «شلیک شدن» — these are literal English calques that don't exist in natural Persian.

---

## 3. Sentence and paragraph structure

- **Short sentences.** Max ~۱۵ کلمه. Don't chain clauses with «و» into a long sentence.
- **Clear and unambiguous.** «سرقت خرگوش‌ها از باغ‌وحش افزایش یافت» is ambiguous — rewrite so there's one reading.
- **Paragraphs ۳ تا ۵ خط.** One idea per paragraph.
- Worked correction of a long, tangled sentence (split it):
  > **Bad:** «پدرش عبدالله از مردم بلخ در روزگار نوح پسر منصور سامانی که در آن عهد از شهرهای بزرگ بود، کار دیوانی در روستای خرمیثن … و با دختری به نام ستاره ازدواج کرد.»
  > **Good:** «پدرش عبدالله نام داشت. وی از مردم بلخ بود … . بلخ در آن عهد از شهرهای بزرگ بود. … عبدالله در روستای افشنه با دختری به نام ستاره ازدواج کرد.»

---

## 4. حشو and filler — cut it

Don't use spoken filler or redundant words; they bloat the text and make it harder to read.

- **تیکه‌کلام (verbal tics) to drop:** «عرض کنم»، «به‌عنوان»، «به‌قول‌معروف»، «خب حالا بریم».
- **حشو (redundant pairs) to drop:** «فینال آخر» → «فینال»، «پس در این صورت» → «در این صورت».

Prefer fewer, cleaner words.

---

## 5. Half-space (نیم‌فاصله, U+200C) — mandatory cases

Half-space joins parts of one logical word while keeping them visually separate. Required in:

| Case | Example (right) | Wrong |
| :-- | :-- | :-- |
| Two-part compound words | درست‌نویسی، تعیین‌کننده، دانش‌آموز، کتاب‌خونه | کتابخونه، کتاب خونه |
| Plural «ها» | بچه‌ها، کتاب‌ها، آن‌ها/اون‌ها | بچه ها، کتابها، آنها |
| `می` + verb (مضارع اخباری/ماضی نقلی/استمراری) | می‌نویسم، نوشته‌ام، دارم می‌نویسم | مینویسم، نوشته ام |
| نکره «ای» | خونه‌ای، پروژه‌ای | خونه ای |
| «تر»/«ترین» | سنگین‌ترین | سنگینترین، سنگین ترین (استثنا: بیشتر، کمتر، بهتر) |
| صفت مفعولی | شنیده‌شده، مصرف‌شده، ترجمه‌شده | — |
| اضافه بعد از «ه» بی‌صدا (فرهنگستان؛ house rule 2026-11-30) | گذشتهٔ تلخ، فاصلهٔ زمانی، آیندهٔ روشن | گذشتهٔ تلخ، گذشته ی تلخ، گذشته تلخ |

The character is U+200C (Shift+Space on the Persian keyboard).

---

## 6. Punctuation and spacing

- Persian punctuation: `،` (comma), `؛` (semicolon), `؟` (question mark), `.` (full stop).
- **Punctuation hugs the word before it; one space after.** «جونیورا ۳ مسیر آموزشی کدآپ، بلوک‌آپ و کدبات داره.»
- **Parentheses** stick to their inner content; a space before and after the pair. «گودزیلا در سرزمین اسرارآمیز جونیورا (که با نام جونیورلند هم شناخته می‌شه) زندگی می‌کنه.»
- **Three dots «…» stick to the previous word.** «برات متاسفم…» / «و …». **Wrong:** «و غیره…» با فاصله.
- **«، و» is forbidden.** Never put a comma (or any punctuation) **before «و»**. Write «کدآپ، بلوک‌آپ و کدبات» — no comma before «و».

---

## 7. Quotes

- **No ASCII `"` or `'` in Persian prose.** Use Persian guillemets «...» (U+00AB / U+00BB; Shift+K / Shift+L on the Persian keyboard).
- Inside code blocks, ASCII quotes are correct (they're part of the code).

---

## 8. Em-dash (—) is forbidden everywhere in Persian content

Not only in prose — also in **headings, `<summary>` titles, list items, table cells, and image captions**. Use a comma, a new sentence, parentheses, or `:`. Em-dash is acceptable **only inside code blocks** (literal code). The render-lint flags em-dash in `#`-lines and `<summary>` — don't silence it, fix the source.

---

## 9. Numbers

- **Persian digits (`۰–۹`) in prose**, especially in tables, percentages, versions, and for emphasis: «۵۶٪ از کاربران»، «۳ مسیر».
- **ASCII digits in code, math (`$x^{2}$`), version strings, URLs.** `count = ۵` is never correct; `count = 5`.

---

## 10. English terms in Persian prose

Juniora teaches programming, so some English terms are unavoidable. Balance two pulls:

1. **Use the more common form** — sometimes English (`API`, `function`), sometimes Persian. Don't force odd Persian translations.
2. **Don't flood the text with italic English.** If half a sentence is English, the kid is translating instead of learning.

Rules:
- **When you do use English, italicize it** (`*…*`). Fully-naturalized loanwords are **not** italicized — they're Persian now: `پایتون`, `اسکرچ`, `بلوک`, `کامپیوتر`, `ربات`.
- **Introduction pattern (first mention, body prose only):** Persian term + English in italic parens, both bold: «به این کار **یادگیری ماشین (*Machine Learning*)** می‌گن.» After the first time, use one form alone.
- **Mixed English+Persian compound words are italicized as a whole** so they render right: `*UIهای*`, `*agentی*` — not `UI` + `های`.
- **Expand an acronym on first use** for a young audience (`HTML`, `AI`, …), then use the short form.
- **Explain a niche tool/service on first mention** in a sentence (don't assume a kid has used it).

> Keep the English load **lower** than you would for Quera — the reader is a child, not a senior engineer.

---

## 11. Words and clichés to avoid

These read as ad copy, not teaching. Avoid: قلب تپنده، مغز متفکر، منحصربه‌فرد/بی‌نظیر، چالش‌برانگیز، چشمگیر، حیاتی/اساسی، هوشمندانه، راهکار عملی. (Warm, playful praise to a kid — «آفرین!»، «ایول!»، «حالا یه قدم جلوتری» — is good; empty marketing adjectives are not.)

---

## 12. Bold and italic

### In body prose
- **Bold** (`**…**`) for a new term or genuine emphasis. Be bold where it helps a kid scan, but don't paint whole paragraphs bold.
- *Italic* (`*…*`) for English terms.
- New Persian+English pair → both bold, English also italic: «**حلقه (*Loop*)**».
- A comma right after italic English goes inside the italic: «در *Python*، …».
- Italic text can **also** be bold without breaking the bold region: «**بیشتر بدانید: *audit trail* در سیستم‌های جدی**» — one bold span, not «**…** *audit trail* **…**».

### In headings (`#`, `##`, `###`, `<summary>`) — Juniora rule
- **Headings are NOT bold** (Juniora's renderer styles them; this is opposite of Quera).
- **English inside a heading is NOT italicized** (also opposite of Quera).
- Keep headings clean: just the text at the right level.

---

## 13. Right-alignment

- A line starting with a Persian character is right-aligned automatically.
- **Paragraphs that start with an English word do NOT get RTL tags** in Juniora — leave them as-is (don't wrap in `%align_right_start%`). (This differs from Quera, which wraps them.)
- Use `%align_right_start% … %align_end%` only for the rare case where you genuinely need to force alignment on mixed-direction content (e.g. aligning formulas) and the default looks wrong.

---

## 14. Worked example — bad vs good (Juniora voice)

**Bad** (formal, ASCII quotes, em-dash, English without italic, missing half-space):
> در پایتون ما "list" داریم — این یه آرایه است که می‌تواند هر چیزی بگیرد. وقتی می‌خواهید اضافه کنید، append می‌کنید.

**Good** (conversational, «تو», colloquial, italic English, guillemets, half-space):
> توی پایتون چیزی به اسم *list* داریم که یه جور آرایه‌ست و می‌تونه هر مقداری رو نگه داره. هر وقت خواستی یه عنصر جدید اضافه کنی، از متد `append` استفاده می‌کنی. 🐍✨

---

## 15. Checklist before declaring prose "done"

- [ ] Tone is **conversational**, learner addressed as **«تو»**, verbs **colloquial** (`می‌شه/می‌تونی`), no `می‌شود/می‌توانید` slips.
- [ ] Terminology: درسنامه (not `درس`), تمرین, بخش/زیربخش, جویا.
- [ ] Sentences ≤ ~۱۵ words; paragraphs ۳–۵ lines; no «و»-chained long sentences.
- [ ] No حشو / تیکه‌کلام.
- [ ] No `ي`/`ك` (Arabic). No ASCII quotes (use «...»). **No em-dash anywhere.**
- [ ] Half-space in every `می`-verb, plural «ها», نکره «ای», «تر/ترین», مفعولی, «هٔ» for ezafe after silent «ه», compounds.
- [ ] **No «، و»** (comma before «و»).
- [ ] Persian digits in prose; ASCII digits only in code/math/URLs.
- [ ] English terms italicized; mixed En+Fa words fully italic (`*UIهای*`); English load kept low for kids.
- [ ] **Headings not bold; English in headings not italic.**
- [ ] No clichés from §11.
- [ ] Emoji discipline (`references/writing/emoji-rules.md`): ۲–۳ at end of select paragraphs/bullets, none in headings/mid-text.
- [ ] Walked `references/writing/persian-spelling.md`; `scripts/normalize_persian.py --check` clean.
