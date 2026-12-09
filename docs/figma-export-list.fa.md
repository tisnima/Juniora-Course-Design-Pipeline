# خروجی‌های فیگما

## وضعیت ۲۰۲۶-۱۲-۰۹

- هفت خروجی PNG از Courses در [پوشهٔ مرجع](figma-reference/courses/) ذخیره شده‌اند. خروجی پایان استارتر نسخهٔ تاریک است.
- [نمای کاراکترها و مجموعهٔ آیکون‌ها](figma-reference/jkit/) مرجع طراحی‌اند. نسخه‌های تاریک کدبات، بلاکی، پایتون، JB و وب و همین‌طور In The Making به [دارایی‌های افزونه](../plugins/jcs/assets/characters/) اضافه شده‌اند.
- [لوگوهای SVG](../plugins/jcs/assets/brand/) شامل نسخهٔ فارسی، انگلیسی، نشان جونیورا و نشان‌های Codecamp، Codebattle و Gym هستند. صفحهٔ Logo نسخهٔ دوزبانهٔ SVG نداشت.
- لینک قدیمی هوشا به صفحهٔ آغاز J-Kit برگشت و جست‌وجوی «Hoosha» و «هوشا» در همهٔ صفحه‌های J-Kit نتیجه‌ای نداشت. SVG موجود هوشا در افزونه هست.
- اسکن کامل و خروجی جداگانهٔ همهٔ فریم‌ها از اولویت خارج شد.

## فهرست اولیهٔ نودها

خروجی‌های اولیه با Chrome و گزینهٔ Export فیگما گرفته شدند. نسخهٔ محلی فایل‌ها در
`Desktop/Juniora assets/figma-export/` هم هست.

## ۱. اول این‌ها (لازم‌ترین)

| چی | فایل | نود | فرمت | اسم فایل |
|---|---|---|---|---|
| حالت‌های تکمیلی هوشا و تم تاریک، اگه وجود دارن | J-Kit | [13760:50](https://www.figma.com/design/uHlbUN4rei1NwpaOiH2iTK/?node-id=13760-50) | SVG | `hoosha-<حالت>-light.svg` / `-dark.svg` |
| کل صفحهٔ Character | J-Kit | [1603:13624](https://www.figma.com/design/uHlbUN4rei1NwpaOiH2iTK/?node-id=1603-13624) | همهٔ فریم‌های کاراکترها، SVG، هر دو تم Light و Dark | همون اسم فیگما |
| لوگو | J-Kit (یا هر جا که منبع لوگوئه) | — | SVG، نسخه‌های فارسی، انگلیسی و دوزبانه | `logo-fa.svg`، `logo-en.svg`، `logo-fa-en.svg` |
| آیکون‌ها | J-Kit | صفحهٔ آیکون‌ها | SVG، کل مجموعه | همون اسم فیگما |

از صفحهٔ Character مخصوصاً این‌ها رو نداریم: نسخهٔ Dark کاراکترهای مسیرها (CodeBot، Blocky،
Python، JB، Web)، «In The Making»، و نسخهٔ PD/اینکو اگه توی J-Kit به‌روز شده.

## ۲. فایل Courses (رابط صفحهٔ درس)

این‌ها رو PNG با مقیاس 2x بگیر (برای این‌که ببینم درس روی سایت دقیقاً چه شکلیه):

| چی | نود |
|---|---|
| صفحهٔ درس | [2162:37740](https://www.figma.com/design/pefoVgbsgPOQdMDgq2GKxB/?node-id=2162-37740) |
| سؤال چندگزینه‌ای | [1:68](https://www.figma.com/design/pefoVgbsgPOQdMDgq2GKxB/?node-id=1-68) |
| سؤال تکمیلی | [21:1030](https://www.figma.com/design/pefoVgbsgPOQdMDgq2GKxB/?node-id=21-1030) |
| بازخورد (Feedback Provider) | [5589:91169](https://www.figma.com/design/pefoVgbsgPOQdMDgq2GKxB/?node-id=5589-91169) |
| پایان فصل | [3977:10](https://www.figma.com/design/pefoVgbsgPOQdMDgq2GKxB/?node-id=3977-10) |
| پایان استارتر | [9143:1006](https://www.figma.com/design/pefoVgbsgPOQdMDgq2GKxB/?node-id=9143-1006) |
| Web Preview | [8515:17899](https://www.figma.com/design/pefoVgbsgPOQdMDgq2GKxB/?node-id=8515-17899) |

## ۳. اسکن کامل (بقیهٔ صفحه‌ها)

قبلاً فقط چند نود از J-Kit خونده شده بود. برای این‌که هیچ صفحه‌ای جا نمونه:

1. توی هر دو فایل، برای **هر صفحه** (Page) همهٔ فریم‌های سطح اول رو انتخاب کن
   (روی صفحه کلیک کن و `Ctrl+A`) و PNG با مقیاس 1x بگیر، توی یه زیرپوشه به اسم همون صفحه.
2. یه فایل `pages.txt` توی هر پوشه بذار با اسم همهٔ صفحه‌ها و لینکشون
   (راست‌کلیک روی اسم صفحه ← Copy link).
3. کامپوننت‌هایی که توی درس دیده می‌شن (دکمه، کارت، برچسب، نوار پیشرفت، مودال) رو
   اگه صفحهٔ جدا دارن، SVG هم بگیر.

صفحه‌های بزرگ رو اگه خروجی سنگینی داد، 0.5x هم کافیه؛ فقط باید متن‌ها خوانا باشن.

## چی ازش درمیاد

- پیش‌نمایش وب از SVG فعلی هوشا استفاده می‌کنه. می‌شه حالت‌های تکمیلی رو بعد از خروجی گرفتن به مجموعه اضافه کرد.
- کاراکترهای Dark و «In The Making» به `assets/characters/` و `characters.yaml` اضافه می‌شن.
- از صفحه‌های Courses قواعد ظاهری درس (فاصله‌ها، بازخورد، پایان فصل) به
  `juniora-design-system` و `comp-*` اضافه می‌شه، و اگه رنگ یا تایپی با `tokens.json` فرق داشت،
  توکن‌ها به‌روز می‌شن.
