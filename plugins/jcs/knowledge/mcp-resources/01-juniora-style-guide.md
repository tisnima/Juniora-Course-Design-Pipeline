# Juniora Content Style Guide

Apply every rule below to every piece of content you write for Juniora.

## Markdown headings

- `#` (H1): use ONLY at the start of a lesson/exercise OR the start of the first subsection of a microlearning section. Never mid-content. The H1 represents the start of a new topic.
- `##` (H2): use at the start of each subsequent subsection in a microlearning lesson. Also use for input/output labels in coding lessons.
- `###` (H3): for sub-headings inside a subsection. Use sparingly. Also for input/output sub-titles inside code exercises.

Worked example: a course on Machine Learning with 3 sections and 4 subsections. The first subsection of section 1 uses `# Machine Learning`. Subsequent subsections start with `## Supervised Learning`, `## Unsupervised Learning`, `## Reinforcement Learning`. Inside the Supervised Learning subsection, sub-headings are `### Classification` and `### Regression`.

## Other markdown features

- **Bold** and *italic*: use for emphasis only; do not stack and do not overuse.
- Strikethrough: very limited, only when comparing changes.
- Bullet lists and numbered lists are fine. Nested lists only in specific cases.
- Quote blocks (`>`) for highlighting a key statement.
- Tables: first row is always the header. Minimum 3 columns. Each cell short and clear.
- Use markdown table layout to caption images.
- Inline code (`like_this`) for programming identifiers (variable names, function names, command words).
- Avoid raw URLs. Always wrap external links in hyperlink markdown: `[label](url)`.

## Persian writing tone

- Conversational and intimate. Always address the reader in second person (singular).
- Sentences are short and flowing.
- Avoid passive constructions.
  - WRONG: «خیابان‌ها از کثیفی رنج می‌برند.» (streets suffer from filthiness)
  - RIGHT: «خیابان‌ها کثیف است.» (streets are dirty)
- Sentence length: max ~15 words preferred. Paragraphs: 3–5 lines.
- Split run-on sentences into multiple shorter ones. Each sentence one clear idea.

## Half-space (نیم‌فاصله) rules

Half-space (ZWNJ, U+200C) is **mandatory** between:

- The two parts of a compound word. Right: درست‌نویسی، تعیین‌کننده، دانش‌آموز، کتاب‌خونه. Wrong: کتابخونه، کتاب خونه.
- The «ها» plural marker and its noun. Right: بچه‌ها، کتاب‌ها، آن‌ها. Wrong: بچه ها، کتاب ها، آنها.
- The «می» prefix and present-tense verbs (مضارع اخباری، التزامی، استمراری). Right: می‌نویسد، می‌نویسم. Wrong: مینویسد، می نویسد.
- The «ای» nakara (indefinite) suffix. Right: خانه‌ای، پروژه‌ای.
- The «تر» / «ترین» comparative/superlative suffixes. Right: سنگین‌ترین. Exceptions (no half-space): بیشتر، کمتر، بهتر.
- Passive verbs formed with «شدن». Right: شنیده‌شده، منتشر‌شده، ترجمه‌شده.
- The extra «ی» between noun and modifier or مضاف/مضاف‌الیه. Right: گذشته‌ی تلخ، حاصل‌ی زندگی، آینده‌ی روشن.

## Punctuation spacing

- Punctuation marks (، . : ؛ ؟ !) attach to the preceding word with NO space, and have ONE space after them.
  - Right: «جونیورا ۳ مسیر آموزشی کداپ، بلاک‌آپ و کدبات داره.»
- Parentheses attach to inner content with no inside space, but have a space before and after the parens themselves.
  - Right: «گوزدینا در سرزمین اسرارآمیز جونیورا (که با نام جونیورلند هم شناخته می‌شه) زندگی می‌کنه.»
- The ellipsis `…` attaches to the preceding word.
  - Right: «براش متاسفم… ، و …»
  - Wrong: «و غیره…»

## Filler words to avoid

- Spoken-tic phrases: عرض کنم، به عنوان، به همین معروف، خب حالا بریم.
- Filler/throw-away words: میدان آخر، پس در این صورت.

These add length and make reading harder. Cut them.

## Emoji usage

**Do:**

- Use 2–3 emojis per paragraph, max.
- Place at the END of a sentence, paragraph, or bullet point — NEVER mid-sentence.
- Use a related emoji at the end of the final paragraph of a lesson when it's a summary.
- Use ChatGPT or EmojiPedia for selection; pick emojis whose meaning matches the surrounding topic.

**Don't:**

- Stuff emojis into mathematical formulas or technical/scientific discussions — it destroys credibility.
- Use emojis in titles or markdown headings.
- Place emojis mid-sentence.

**Good example:** «علم فیزیک به مطالعه‌ی ماده و انرژی و برهم‌کنش‌های میان آن‌ها می‌پردازد. یکی از مهم‌ترین شاخه‌های فیزیک، مکانیک است که حرکت اجسام و نیروهای وارد بر آن‌ها را بررسی می‌کند. ⚙️📚»

**Bad example (emoji-stuffed):** «🌌 علم فیزیک ✨ به مطالعه‌ی ماده ⚛️🌍 و انرژی 💡 و برهم‌کنش‌های میان آن‌ها می‌پردازد 🔍🔎. …»

## Tables — rules

- First row is the header.
- Minimum 3 columns.
- Each cell short and gloss-able (no full sentences).
- Use markdown table layout to caption an image too.

## Inline code & external links

- `inline code` for: variable names, function names, command words, output literals.
- Hyperlinks for external resources: `[ApexCharts.js docs](https://apexcharts.com)`. Never paste raw URLs into prose.

## Final checklist before submitting content

- [ ] Headings follow the `#`/`##`/`###` convention above.
- [ ] All compound words and «ها»/«می»/«تر»/«ای»/«شده» constructions use half-space.
- [ ] No sentence exceeds 15 words; no paragraph exceeds 5 lines.
- [ ] No filler/spoken-tic phrases.
- [ ] Emojis at end of paragraphs only, 2–3 max, contextually relevant, never in headings or formulas.
- [ ] External links wrapped in `[label](url)`.
- [ ] Inline code for technical identifiers.

