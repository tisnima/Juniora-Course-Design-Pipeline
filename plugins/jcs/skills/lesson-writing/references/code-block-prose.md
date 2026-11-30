> **Source:** copied from `Desktop/juniora-skill` (2026-11-30). Links like `references/platform/…` or `references/judges/…` point to that old skill; in jcs use skills `juniora-product`, `juniora-mcp-guide`, `comp-*` instead. `knowledge/house-rules.md` overrides anything here.

# Code-Block Prose Pattern (Juniora)

When you show a code block in a Juniora درسنامه or تمرین, you explain it **after** the block with a couple of **short, kid-readable bullets**؛ not Persian comments inside the code, and not the heavy 4–5-sentence paragraphs Quera uses. The audience is ۹ تا ۱۶ ساله, so keep it light and friendly.

> **Difference from Quera:** Quera writes 1–2 bullet groups of 4–5 sentences each. **Juniora bullets are lighter**؛ usually 1–2 short sentences per bullet, plain words, خطاب «تو». Don't over-explain; a kid loses patience with a wall of text.

## The pattern at a glance

1. **Inside the code block:** کامنت فارسی نذار. Keep comments to the absolute minimum.
   - از `<mark class="…" title="…">` برای یه نکتهٔ کوتاه روی یه توکن استفاده کن.
   - کامنت فقط برای نشون‌دادن **خروجی**، اون هم یک خط: `# Output: 89`.
   - توضیح طولانی‌تر می‌ره توی یه `> block quote` **زیر** کد.
   - `<mark>` فقط داخل کد بلاک، تک‌خطی، با بسته‌شدن روی همون خط.
   - **تورفتگی حداکثر یک مرحله**؛ کد عمیقاً تودرتو نذار.
2. **بعد از کد:** چندتا بولت کوتاه و ساده.
   - یکی دو بولت که **خط‌های مهم** رو به زبون ساده بگه.
   - یه بولت که بگه **خروجی چی می‌شه**.
3. **هر بولت کوتاهه** (۱ تا ۲ جمله) و با خطاب «تو» یا توصیف ساده.

## Inline code vs fenced block؛ when to pick which

Long error messages or multi-line content go in a fenced block, never inline code.

| Content | Inline `` `…` `` | Fenced block ` ```lang ` |
| :-- | :-: | :-: |
| اسم متغیر / تابع | ✓ |؛ |
| یه دستور کوتاه | ✓ |؛ |
| اسم فایل (`main.py`) | ✓ |؛ |
| مقدار کوتاه (`"سلام"`, `42`) | ✓ |؛ |
| دستور چندخطی |؛ | ✓ |
| پیام خطا |؛ | ✓ |
| هر چیز بلندتر از ~۵۰ کاراکتر |؛ | ✓ |
| هر چیزی که توی صفحه می‌شکنه |؛ | ✓ |

اگه شک داری «این مرزیه؟»؛ ببرش توی کد بلاک.

## Worked example (kid-friendly)

````markdown
```python main.py python
stars = [3, 5, 2, 8, 1]

total = <mark class="green" title="همهٔ ستاره‌ها رو با هم جمع می‌کنه">sum(stars)</mark>

print(total)
# Output: 19
```

- این کد یه لیست از تعداد ستاره‌های هر مرحله داره و با `sum` همه رو با هم جمع می‌کنه.
- خروجی می‌شه `19`؛ یعنی ربات جونیورا روی هم ۱۹ تا ستاره جمع کرده. 🤖⭐
````

اگه یه نکتهٔ بلندتر داری، به‌جای کامنت داخل کد، زیرش بنویس:

````markdown
```python main.py python
print("سلام جونیورا!")
```

> اگه متن رو توی `" "` نذاری، پایتون فکر می‌کنه اسم یه متغیره و خطا می‌گیره.
````

## Rule of thumb

- **یه بولت برای کدهای خیلی ساده کافیه** (یه قطعهٔ سه‌خطی). برای کد بزرگ‌تر (تابع، حلقه، چند خط) دو سه بولت کوتاه.
- **توکن مهم رو بولد کن** یا توی `<mark>` بذار؛ ولی یه چیز رو دوبار توضیح نده.
- **کلمه‌های ساده.** به‌جای «این تابع یک شیء برمی‌گرداند» بگو «این کد بهت جواب رو می‌ده».
- خروجی رو همیشه نشون بده؛ بچه‌ها دوست دارن ببینن کد چی چاپ می‌کنه.

## Anti-patterns

- ❌ کامنت فارسی داخل کد بلاک.
- ❌ یه پاراگراف بلند و سنگین به‌جای چندتا بولت کوتاه.
- ❌ بولتی که فقط چیزی که `<mark>` گفته رو تکرار کنه.
- ❌ بولت انگلیسی (فارسیش کن).
- ❌ لحن رسمی (`برمی‌گرداند`, `می‌شود`)؛ محاوره‌ای بنویس (`می‌ده`, `می‌شه`).
- ❌ تورفتگی بیش از یک مرحله توی کد.
- ❌ em-dash (—) توی بولت‌ها (از `،` / `:` استفاده کن).

## Checklist before declaring a code block "described"

- [ ] کامنت فارسی داخل کد نیست (کامنت خروجی اوکیه).
- [ ] `<mark>` تک‌خطی و بسته‌شده روی همون خط.
- [ ] پیام خطای طولانی و محتوای چندخطی توی کد بلاک‌ان، نه inline.
- [ ] تورفتگی حداکثر یک مرحله.
- [ ] چندتا بولت کوتاه بعد از کد (نه پاراگراف سنگین).
- [ ] خروجی نشون داده شده.
- [ ] لحن محاوره‌ای و ساده، خطاب «تو».
- [ ] بولت‌ها `<mark>` رو تکرار نمی‌کنن.
- [ ] بدون em-dash (—) توی بولت‌ها.
