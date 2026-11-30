> **Source:** copied from `Desktop/juniora-skill` (2026-11-30). Links like `references/platform/…` or `references/judges/…` point to that old skill; in jcs use skills `juniora-product`, `juniora-mcp-guide`, `comp-*` instead. `knowledge/house-rules.md` overrides anything here.

# Persian Spelling Dictionary — اشتباهات املایی و رسم‌الخطی رایج (جونیورا)

A concrete dictionary of the spelling, half-space, hamze, ezafe, and typography errors that creep through Persian programming-education drafts (especially LLM-generated ones). Walk it before declaring any درسنامه / تمرین / quiz / judge description done.

> **Why this file exists:** Persian spelling/typography issues slip through review constantly. `references/writing/persian-rules.md` covers the *rules* (including the conversational tone Juniora wants); this file covers the *mistakes*. Treat it as a hit-list — search for each forbidden form in your draft and replace.
>
> **Tone note (important):** Juniora is **conversational** — `می‌شه`, `می‌تونی`, `یاد می‌گیری`. So the half-space and letter rules below apply, but where this file flags "colloquial," that's the form Juniora **wants**, not one to remove. §1 and §9 below are written for Juniora's colloquial register (the opposite of Quera). Don't formalize Juniora prose.
>
> **How to use:** keep this file open while writing, run a final `grep` pass before shipping. For mechanical normalization, run `scripts/normalize_persian.py --check <file>`.

---

## ⭐ Juniora canonical spelling list (memorize these)

These are the exact spellings the Juniora content team standardized. Use them verbatim.

| ✓ Correct | ❌ Common wrong forms | Note |
| :-- | :-- | :-- |
| `این‌جا` | `اینجا`, `این جا` | نیم‌فاصله |
| `درس‌نامه` | `درسنامه` (one piece), `درس نامه` | The team writes it with نیم‌فاصله as `درس‌نامه`. (Still the *teaching* item — never `درس`.) |
| `یک بار` | `یکبار`, `یک‌بار` | Two words, regular space. |
| `این‌که` | `اینکه`, `این که` | نیم‌فاصله |
| `آن‌که` | `آنکه`, `آن که` | نیم‌فاصله |
| `پایپ‌لاین` | `پایپ لاین`, `پایپلاین` | نیم‌فاصله |
| `به‌عنوان` | `بعنوان`, `به عنوان` | نیم‌فاصله |
| `این‌طور` | `اینطور`, `این طور` | نیم‌فاصله |
| `آن‌قدر` | `آنقدر`, `آن قدر` | نیم‌فاصله |
| `جست‌وجو` | `جستجو`, `جست و جو` | نیم‌فاصله + و. (Not `جستوجو`.) |
| `فرانت‌متر` | `فرانت متر`, `فرانتمتر` | نیم‌فاصله |
| `درحالی‌که` | `در حالی که`, `درحالیکه` | نیم‌فاصله |
| `هم‌زمان` | `همزمان`, `هم زمان` | نیم‌فاصله |
| `نگهداری` (اسم) / `نگه داشتن` (فعل) | `نگه‌داری`, `نگهداشتن` | Noun joins; verb is two words. |

---

## ⭐ «، و» — never a comma before «و»

Platform-wide punctuation rule: **before «و», never put a comma (or a period, or any punctuation).** «، و» is wrong.

| ❌ | ✓ |
| :-- | :-- |
| `کدآپ، کدبات، و بلوک‌آپ` | `کدآپ، کدبات و بلوک‌آپ` |
| `نوشتیم، و سپس اجرا کردیم` | `نوشتیم و سپس اجرا کردیم` |

---

## 0. Quick reference — the most common slips

These show up in nearly every LLM-generated Persian draft. Search and fix on every artifact.

| ❌ Forbidden | ✓ Correct | Why |
| :-- | :-- | :-- |
| `درس` (as the teaching item) | `درس‌نامه` | Juniora terminology. The teaching item is a درس‌نامه, never `درس`. |
| `، و` (comma before و) | `و` (no comma) | Persian punctuation — never a comma before و. |
| `اینجا` / `اینطور` / `اینکه` | `این‌جا` / `این‌طور` / `این‌که` | Juniora spelling list (above). |
| `جستجو` | `جست‌وجو` | Juniora spelling list. |
| `بعنوان` / `به عنوان` | `به‌عنوان` | Juniora spelling list. |
| `همزمان` / `هم زمان` | `هم‌زمان` | Juniora spelling list. |
| `می‌شود` / `می‌کند` in body prose | `می‌شه` / `می‌کنه` | **Juniora is colloquial** — formal forms are the slip here (opposite of Quera). |
| `می کنیم` (space) | `می‌کنیم` (نیم‌فاصله) | Half-space mandatory for `می`/`نمی` + verb. |
| `"رشته"` (ASCII quotes in Persian) | `«رشته»` | Persian guillemets in prose. |
| `--` or `—` in Persian sentence | `،` or `:` or rephrase | Em-dash forbidden everywhere in Persian content. |
| `ي` (Arabic ya, U+064A) | `ی` (Persian ya, U+06CC) | Persian standard keyboard letter. |
| `ك` (Arabic kaf, U+0643) | `ک` (Persian kaf, U+06A9) | Persian standard keyboard letter. |
| `هي` / `هء` / `ه ی` for ezafe | `هٔ` (`ه` + U+0654) | Ezafe on `ه`-ending words: `صفحهٔ اول`, `خانهٔ علی`. |
| Heading that is bold (`## **عنوان**`) | `## عنوان` | Juniora headings are not bold (opposite of Quera). |

---

## 1. Verb forms — Juniora keeps the colloquial form (with half-spaces)

درسنامه‌ها and تمرین‌ها in Juniora use **conversational Persian** addressed to the learner as «تو». So the colloquial verb is the *target*, not something to formalize. The only job here is to spell it with the correct **half-space**.

| ✓ Juniora (colloquial) | Spelled with نیم‌فاصله | Don't formalize to |
| :-- | :-- | :-- |
| `می‌شه` | `می` + نیم‌فاصله + `شه` | ~~`می‌شود`~~ |
| `می‌کنه` | | ~~`می‌کند`~~ |
| `می‌تونی` | | ~~`می‌توانی`~~ |
| `می‌تونیم` | | ~~`می‌توانیم`~~ |
| `می‌خوایم` | | ~~`می‌خواهیم`~~ |
| `می‌ری` / `می‌رن` | | ~~`می‌روی` / `می‌روند`~~ |
| `بریم` | | ~~`برویم`~~ |
| `یاد می‌گیری` | | ~~`یاد می‌گیرید`~~ |
| `داره` | | ~~`دارد`~~ |
| `هست` / `ـه` (copula in prose) | | ~~`است` in body prose~~ |

Still spell loanword/discourse words correctly: `یه` is fine in very casual lines but prefer `یک` in writing; `اون` → write `اون` only in dialogue, otherwise `آن`; `اونا` → `اون‌ها` / `آن‌ها` with نیم‌فاصله. The full conversational verb table lives in `references/writing/persian-rules.md`.

---

## 2. نیم‌فاصله (Half-space, ZWNJ U+200C) — required cases

The half-space is mandatory between certain stems and suffixes. Forgetting it (either a normal space or zero space) is the single most common Persian-typography mistake.

### 2.1 — Verbs

| ❌ Wrong | ✓ Right | Pattern |
| :-- | :-- | :-- |
| `می کنیم` | `می‌کنیم` | `می` + verb |
| `می رویم` | `می‌رویم` | |
| `می آموزیم` | `می‌آموزیم` | |
| `می‌توان` (single ZWNJ) | `می‌توان` ✓ | Already correct. |
| `نمی توان` | `نمی‌توان` | `نمی` + verb |
| `نمی‌شود` ✓ | — | |
| `می‌بینیم` ✓ | — | |
| `می‌نوشتیم` ✓ | — | ماضی استمراری |

### 2.2 — ماضی نقلی (perfect tense) endings

| ❌ Wrong | ✓ Right |
| :-- | :-- |
| `نوشته ام` | `نوشته‌ام` |
| `نوشته اید` | `نوشته‌اید` |
| `دیده است` | `دیده است` (space ok if `است` is a separate copula) **or** `دیده‌ست` (rare) |
| `شده اند` | `شده‌اند` |

> Note: ماضی نقلی attaches `ام/ای/است/ایم/اید/اند` with a half-space *when written as a single perfect-tense word*. When `است` is a separate copula, a regular space is fine.

### 2.3 — Plural `ها`

`ها` is attached with **half-space** when the preceding letter visually joins the next letter:

| ❌ Wrong | ✓ Right | Note |
| :-- | :-- | :-- |
| `کتاب ها` | `کتاب‌ها` | `ب` joins. |
| `قسمت ها` | `قسمت‌ها` | |
| `روش ها` | `روش‌ها` | |
| `دفترها` ✓ | — | `ر` doesn't join; half-space optional. Both forms read fine; pick one and be consistent in a file. |

### 2.4 — Compound words

| ❌ Wrong | ✓ Right |
| :-- | :-- |
| `پیش فرض` | `پیش‌فرض` |
| `زیر ساخت` | `زیرساخت` (joined, no ZWNJ — historical compound) |
| `هم زمان` | `هم‌زمان` |
| `قابل قبول` | `قابل‌قبول` |
| `صرف نظر` | `صرف‌نظر` |
| `این جا` | `این‌جا` |
| `آن جا` | `آن‌جا` |
| `آن ها` | `آن‌ها` |
| `آن گاه` | `آن‌گاه` |
| `این که` | `این‌که` |
| `چنان که` | `چنان‌که` |
| `آن چه` | `آنچه` (joined, no ZWNJ — historic compound) |
| `هم کاری` | `همکاری` (joined) |
| `خوش آمد` | `خوشامد` (joined) |
| `خوش آمدید` | `خوش‌آمدید` |
| `بی نظیر` | `بی‌نظیر` *(also: cliché — avoid)* |
| `هم‌اکنون` ✓ | — | |
| `بی شک` | `بی‌شک` |
| `بدون شک` ✓ | — | Regular space here. |

### 2.5 — Possessive suffixes

| ❌ Wrong | ✓ Right | Pattern |
| :-- | :-- | :-- |
| `کتاب ام` | `کتابم` (joined) | Direct suffix to consonant-final stems. |
| `کتاب های ام` | `کتاب‌هایم` | After `ها`. |
| `آبی ‌شان` (zero-width on its own) | `آبی‌شان` | ZWNJ between `ی` stem and `شان`. |
| `چشمان من` ✓ | — | Two words is also fine, just less compact. |

---

## 3. هٔ (ezafe on words ending in `ه`)

When ezafe attaches to a Persian word that already ends in `ه`, write it as `هٔ` (`ه` + U+0654 combining hamze above) — never as `هء`, `ه ی`, `ه‌ی`, or bare `ی`.

| ❌ Wrong | ✓ Right |
| :-- | :-- |
| `خانه‌ای ما` | `خانهٔ ما` |
| `خانه ی ما` | `خانهٔ ما` |
| `صفحه‌ی اول` | `صفحهٔ اول` |
| `پروژه ی اولیه` | `پروژهٔ اولیه` |
| `نسخه ی اول` | `نسخهٔ اول` |
| `قطعه کد` (when ezafe needed) | `قطعهٔ کد` |
| `جمله ای` (when ezafe needed) | `جمله‌ای` (this is the indefinite ی) — different from ezafe. Compare: `جملهٔ اول` = "the first sentence", `جمله‌ای` = "a sentence". |

---

## 4. Arabic vs Persian letters

Search for and replace every occurrence. Copy-pasted text from Arabic websites or older Persian PDFs frequently smuggles these in.

| Arabic (forbidden) | Persian (required) | Codepoints |
| :-- | :-- | :-- |
| `ي` | `ی` | U+064A → U+06CC |
| `ك` | `ک` | U+0643 → U+06A9 |
| `ة` | `ت` or `ه` (context-dependent) | U+0629 |
| `ٱ` (alef wasla) | `ا` | U+0671 → U+0627 |
| `إ` / `أ` / `ؤ` / `ئ` | usually keep, but check — sometimes copied incorrectly | — |

The `scripts/normalize_persian.py` script auto-fixes the first two; the rest need a human pass.

---

## 5. Confused homophones and near-homophones

These trip up even native writers. Pick the right one based on meaning.

| Word A | Meaning | Word B | Meaning |
| :-- | :-- | :-- | :-- |
| **خوار** | despised, lowly | **خار** | thorn |
| **گذاشتن** | to put, to place; to establish | **گزاردن** | to perform (a duty, prayer, report) |
| **خواست** | wanted | **خاست** | rose, stood up |
| **حیات** | life | **حیاط** | courtyard |
| **ارز** | currency, foreign exchange | **عرض** | width; complaint; presentation |
| **پنام** | shelter | **بنام** | by the name of |
| **مزیت** | advantage | **مذیت** | (not a word — usually misspelling of مزیت) |
| **زاد** | offspring; born | **ذاد** | (not standard) |
| **رای** | vote; opinion | **رأی** | same — `رأی` is the formal spelling |
| **اساسی** | fundamental | **اساس** | foundation |
| **آزمایش** | experiment, test | **آزمائش** | older spelling — prefer `آزمایش` |
| **صحیح** | correct | **سحیح** | (typo — not a word) |

### Programming-context homophones

| Word A | Used for | Word B | Used for |
| :-- | :-- | :-- | :-- |
| **پیاده‌سازی** | implementation | **پیاده سازی** (with space) | (wrong — needs نیم‌فاصله or no space) |
| **پایگاه داده** | database | **پایگاهِ‌داده** | (over-formalized — avoid the ezafe diacritic) |
| **کاربری** | user-related | **کارهای** | works of |
| **پردازش** | processing | **پردازنده** | processor |
| **متغیر** | variable | **متغییر** | (very common typo — wrong) |
| **مسئله** | issue, problem | **مساله** / `مسأله` | both archaic — prefer `مسئله` |

---

## 6. Common typos

These are mistakes that look "almost right" and slip past visual review.

| ❌ Typo | ✓ Correct |
| :-- | :-- |
| `متغییر` | `متغیر` |
| `هیچوقت` | `هیچ‌وقت` |
| `بهرحال` | `به‌هرحال` or `به هر حال` |
| `بطوریکه` | `به‌طوری‌که` |
| `همینطور` | `همین‌طور` |
| `اینطور` | `این‌طور` |
| `آنطور` | `آن‌طور` |
| `بدینوسیله` | `بدین‌وسیله` |
| `بهم` (where `به هم` is meant) | `به هم` |
| `ضمنا` | `ضمناً` (Arabic tanwin needed) |
| `لطفا` | `لطفاً` |
| `اصولا` | `اصولاً` |
| `تقریبا` | `تقریباً` |
| `نهایتا` | `نهایتاً` |
| `طبیعتا` | `طبیعتاً` |
| `اصلا` | `اصلاً` |
| `موقتا` | `موقتاً` |
| `قبلا` | `قبلاً` |
| `بعضا` | `بعضاً` |
| `همچنین` ✓ | — | |
| `همچنان` ✓ | — | |
| `کاملا` | `کاملاً` |
| `حتما` | `حتماً` |
| `مشخصا` | `مشخصاً` |
| `معمولا` | `معمولاً` |
| `موقعی که` | `موقعی که` ✓ — or `هنگامی که` for higher register |
| `بنابراین` ✓ | — | |
| `بنا براین` | `بنابراین` |
| `چنانچه` ✓ | — | Means "if". Don't confuse with `چنان‌که` ("as"). |
| `چونکه` | `چون که` or just `چون` / `زیرا` |
| `زیرا که` | `زیرا` (sufficient on its own) |

---

## 7. ZWNJ in compound prefixes (`بی`, `با`, `هم`, …)

These prefixes usually take a half-space when prefixing another word:

| ❌ Wrong | ✓ Right |
| :-- | :-- |
| `بی نظیر` | `بی‌نظیر` *(also cliché — avoid)* |
| `بی نهایت` | `بی‌نهایت` |
| `بی نقص` | `بی‌نقص` |
| `با ارزش` | `باارزش` (historically joined) OR `با ارزش` (regular space, also acceptable in modern usage) |
| `با خبر` | `باخبر` (joined) |
| `هم چنین` | `همچنین` (joined) |
| `هم چنان` | `همچنان` (joined) |
| `هم اکنون` | `هم‌اکنون` |
| `هم زمان` | `هم‌زمان` |
| `هم کاری` | `همکاری` (joined) |
| `پیش رفته` (when meaning "advanced") | `پیشرفته` (joined) |
| `پیش گفتار` | `پیش‌گفتار` |
| `پس زمینه` | `پس‌زمینه` |

**Rule of thumb:** if the compound is a *new word with its own meaning* (همکاری = collaboration), join with no space. If it's a *transparent two-part word* (هم‌زمان = simultaneous), use half-space.

---

## 8. Programming terms — Persian rendering

When a Persian rendering exists and is in normal use, prefer it. When the English term is dominant working vocabulary, italicize the English. See `persian-rules.md` §8 for the broader rule; here is the canonical spelling for each.

| English | Persian (preferred) | Alternative | Notes |
| :-- | :-- | :-- | :-- |
| variable | متغیر | — | NOT `متغییر`. |
| function | تابع | — | |
| class | کلاس | — | Don't write `طبقه`. |
| object | شیء (or شی in modern usage) | — | Plural: `اشیا`. |
| string | رشته | استرینگ | Both fine; prefer `رشته` in lessons, `استرینگ` only when speaking of the JS/TS literal. |
| array | آرایه | — | |
| list | فهرست or لیست | — | `لیست` in Python contexts; `فهرست` in general prose. |
| dictionary (Python) | دیکشنری | لغت‌نامه | Use `دیکشنری` in Python lessons. |
| set (Python) | مجموعه | — | |
| tuple | تاپل | چندتایی | Use `تاپل` in Python lessons; `چندتایی` if writing a math/CS theory piece. |
| iterator | اشاره‌گر، iterator | تکرارگر | The English term is dominant; italicize. |
| loop | حلقه | — | |
| condition | شرط | — | |
| recursive | بازگشتی | — | |
| inheritance | وراثت | — | |
| dependency | وابستگی | — | |
| database | پایگاه داده | پایگاه‌داده | Both spellings are accepted. |
| encryption | رمزنگاری | — | |
| authentication | احراز هویت | — | |
| authorization | مجوز / مجوزدهی | — | |
| package | پکیج | بسته | Both fine; `پکیج` in JS/Python contexts. |
| framework | چارچوب | فریم‌ورک | Both fine; `فریم‌ورک` is more common in modern usage. |
| library | کتابخانه | لایبرری | `کتابخانه` is the cleaner choice. |
| API | *API* | — | Always English, italicized. |
| endpoint | endpoint | نقطهٔ پایانی | English is dominant — italicize. |
| middleware | میدل‌ور | میان‌افزار | Both fine; `میدل‌ور` more common. |
| migration | مهاجرت / migration | — | |
| query | کوئری | پرس‌وجو | Both fine. |
| schema | اسکیما | طرح | English dominant. |
| build | ساخت / build | — | |
| deploy | استقرار / deploy | دیپلوی | `استقرار` formal, `دیپلوی` colloquial-but-accepted. |
| container | کانتینر | محفظه | Always `کانتینر`. |
| image (Docker) | ایمیج | تصویر | Always `ایمیج` when in Docker context. |

Frequently mis-spelled in technical Persian:

| ❌ Wrong | ✓ Right |
| :-- | :-- |
| `کلیئنت` | `کلاینت` |
| `ایمج` | `ایمیج` |
| `سیستم عامل` | `سیستم‌عامل` (with نیم‌فاصله) |
| `پایتون۳` | `پایتون ۳` |
| `جنگو ۴` | `جنگو ۴` ✓ |
| `داکر` ✓ | — | (Loanword — not italicized.) |

---

## 9. Sentence-level register — Juniora conversational voice

Juniora's voice is **conversational, second-person «تو»**, the way a friendly mentor talks to a kid. The slip to watch for here is the *opposite* of Quera: drifting into formal/translated Persian. Keep it colloquial and warm.

| ❌ Too formal / translated | ✓ Juniora register |
| :-- | :-- |
| `این کار را انجام می‌دهیم.` | `این کارو با هم انجام می‌دیم.` |
| `اکنون می‌خواهیم بیان کنیم …` | `حالا می‌خوایم بگیم …` |
| `می‌توانید این مورد را امتحان کنید.` | `می‌تونی این رو امتحان کنی.` |
| `این رویکرد چند مشکل دارد.` | `این روش چندتا مشکل داره.` |
| `زیرا به این صورت است.` | `چون این‌طوریه.` |
| `این بهترین راه است.` | `این بهترین راهه.` |
| `توجه کنید که …` | `حواست باشه که …` |
| `در درس‌نامهٔ پیشِ‌رو خواهید آموخت …` | `توی این درس‌نامه یاد می‌گیری …` |

> **Rule:** Juniora uses **second-person singular «تو»** and colloquial verbs (`می‌شه`, `می‌تونی`, `یاد می‌گیری`). First-person plural is fine for shared actions («با هم می‌سازیم»). Never the formal `می‌کنید` / `می‌شود` in body prose. (This is the exact opposite of Quera's register — see `references/writing/persian-rules.md`.)

---

## 10. Punctuation — Persian-specific cheatsheet

| Character | Persian Unicode | Common ASCII mistake |
| :-: | :-: | :-: |
| ، (Persian comma) | U+060C | `,` |
| ؛ (Persian semicolon) | U+061B | `;` |
| ؟ (Persian question mark) | U+061F | `?` |
| « » (guillemets) | U+00AB / U+00BB | `"` `"` |
| ـ (kashida — only for typography, never for spacing) | U+0640 | — |
| `.` (full stop — same as ASCII) | U+002E | — |
| `:` (colon — same as ASCII) | U+003A | — |
| `()` (parentheses — same as ASCII) | U+0028 / U+0029 | — |

**Spacing:**
- Zero space *before* punctuation, one space *after*: `این درست است. آن غلط است.`
- Paired punctuation (parens, guillemets, brackets) hugs content: `(مثال)`, `«نقل قول»`.

---

## 11. Numbers and units

| ❌ Wrong | ✓ Right | Pattern |
| :-- | :-- | :-- |
| `5 درصد از کاربران` | `۵٪ از کاربران` | Persian digit + `٪` for percent. |
| `5%` in Persian sentence | `۵٪` | The percent sign is `٪` (U+066A), not `%`. |
| `2 ساعت` | `۲ ساعت` or `دو ساعت` | Persian digits or words. |
| `2024/05/28` | `۲۰۲۶/۰۵/۲۸` (Persian digits) or `۸ خرداد ۱۴۰۵` (Jalali) | |
| `5 KB` | `۵ کیلوبایت` or `5 KB` italicized in code/units context | |
| `version 1.2.3` | `version 1.2.3` (English; version strings stay ASCII) | |
| `Go 1.22` ✓ | — | Version strings stay ASCII; the language name italicized. |

---

## 12. Headings and title-case slips

Juniora headings are **not bold**, and English inside a heading is **not italic** (opposite of Quera).

| ❌ Wrong | ✓ Right |
| :-- | :-- |
| `## **حلقه‌ها**` (bold) | `## حلقه‌ها` |
| `## حلقه‌ها (*Loops*)` (italic English + translation) | `## حلقه‌ها` |
| `### چگونه *Python* را نصب کنیم` (italic English in heading) | `### چگونه Python را نصب کنیم` |
| `# **مدیریت بسته**` | `# مدیریت بسته` |
| `## یادگیری ماشین 🤖` (emoji in heading) | `## یادگیری ماشین` |

Heading levels still carry meaning (`#` at starts, `##` per زیربخش / ورودی-خروجی, `###` sub-headings / نمونه‌ها) — see `references/writing/markdown-rules.md` §4.

---

## 13. Final spelling-pass checklist

Before declaring any prose done, do all of these:

- [ ] Search the file for `ي` and `ك` — replace all with `ی` and `ک`.
- [ ] Search for `می ` (with space) and `نمی ` — replace with `می‌` / `نمی‌`.
- [ ] Search for ` ها ` and check each — apply نیم‌فاصله where the preceding letter joins.
- [ ] Search for `"` and `'` in Persian sentences — replace with `«»`.
- [ ] Search for `—` and `--` in Persian sentences — replace with `،` / `:` / split sentence.
- [ ] Search for `، و` (comma before و) — remove the comma.
- [ ] Search the Juniora spelling list forms (`اینجا`, `جستجو`, `بعنوان`, `همزمان`, …) — replace with the canonical `این‌جا`, `جست‌وجو`, `به‌عنوان`, `هم‌زمان`, …
- [ ] Search for known typo words (`متغییر`, `هیچوقت`, `لطفا` without tanwin, …) — fix.
- [ ] Search for **formal** verbs in body prose (`می‌شود`, `می‌کند`, `می‌توانید`) — **rewrite to colloquial** (`می‌شه`, `می‌کنه`, `می‌تونی`). Juniora is conversational.
- [ ] Search for `درس ` used as the teaching item — replace with `درس‌نامه`.
- [ ] Search for bold headings (`## **`) and italic-English-in-heading — remove the bold/italics.
- [ ] Run `scripts/normalize_persian.py --check <file>` and address every diagnostic.
- [ ] Read the file aloud — it should sound like a friendly mentor talking to a kid, second-person «تو». If a sentence sounds like a formal textbook or a machine translation, rewrite.

---

## 14. Add-as-you-go

When you find a new common error during a review, append it here (under the right section) so the next session catches it without rediscovery. Keep the table format: ❌ wrong → ✓ right → short explanation.

Last updated: 2026-05-28.
