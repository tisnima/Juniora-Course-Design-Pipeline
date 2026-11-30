# Juniora Course Studio (jcs)

یه پلاگین Claude Code برای نوشتن، بررسی، تست و انتشار دوره‌های جونیورا با `juniora-content-mcp`.

روش کار spec-محوره:
- اول یه `spec.yaml` بی‌ابهام نوشته می‌شه.
- بعد دوره مرحله‌به‌مرحله ساخته می‌شه.
- انسان فقط در چهار گیت دخالت می‌کنه: گیت ۰ (spec)، گیت ۱ (blueprint)، گیت ۲ (درس pilot)، گیت ۳ (قبل از انتشار).

پلن کامل در فایل `docs/plan.md` است.
پیشرفت کار و کارهای باز: `docs/CHECKLIST.fa.md`.

## وضعیت (نسخهٔ 0.10.0، M1 تا M5 کامل)
| بخش | وضعیت |
|---|---|
| اسکلت پلاگین و marketplace | ✅ |
| CLI: `init`، `state`، `spec lint`، `catalog import` | ✅ |
| hook گارد (MCQ، چت‌بات، CC، توکن‌ها، گیت ۳) و hook ثبت ledger | ✅ |
| skillها: `juniora-mcp-guide`، `juniora-product`، `course-spec`، `comp-multi-choice`، `comp-code-exercise-judge` | ✅ |
| knowledge: فهرست نقص‌های MCP، کاتالوگ ۲۱ مسیر و ۱۸۶ دوره، ۱۹ resource، کاراکترها، توکن‌های J-Kit | ✅ |
| M2: `/jcs:new`، `/jcs:continue`، `/jcs:status`، `/jcs:approve`؛ ایجنت‌های `spec-author` و `course-architect`؛ skillهای `jcs-pipeline`، `course-design`، `retention-playbook`؛ `blueprint lint/render` (BP-001…020) و `status` | ✅ |
| M3a: `scaffold`، `lint`، `test`، `report pilot`؛ skillهای نوشتن درس، نگارش فارسی، درستی علمی، CC و کامپوننت‌های دیگه؛ ایجنت‌های `lesson-writer` و `component-builder`؛ گیت ۲ | ✅ |
| M3b: `design css`، `wp build/measure`، کیت وب‌پریوی (۱۷ قالب)؛ skillهای وب‌پریوی، چت‌بات، رسانه، دیزاین‌سیستم؛ ایجنت `media-designer` | ✅ |
| M4a: حلقهٔ منتقدها (۷ منتقد + داور)، چک‌لیست‌ها، `review`، `report qa`، `/jcs:qa` | ✅ |
| M4b: `export`، `sync plan/next/done/verify`، ایجنت‌های `publisher` و `exporter`، `/jcs:publish`، گیت ۳ | ✅ |
| M5: `/jcs:revise`، `/jcs:analyze` (Metabase)، `/jcs:retro`، `/jcs:mcp-changed`، `/jcs:calibrate`، `/jcs:refresh-catalog`، evalهای skill | ✅ |
| آزمایش انتها‌به‌انتها روی دوره‌های واقعی | بعدی (`docs/CHECKLIST.fa.md`) |

همهٔ فرمان‌ها و روال کار نفر دوم: `CONTRIBUTING.fa.md`.

## نصب (برای هر دو نفر)
```text
/plugin marketplace add <مسیر یا آدرس گیت این ریپو>
/plugin install jcs@juniora
```

پیش‌نیازها:
- Python 3.11 یا بالاتر و `pyyaml` (`pip install pyyaml`). در مک `python3` کافیه.
- سرور MCP جونیورا در Claude Code با اسم دقیق `juniora-content-mcp` (نوع http، آدرس `https://juniora.org/mcp/content`). اسم مهمه، چون hookها روی همین اسم فعال می‌شن.
- توکن API لازم نیست. سرور فقط با OAuth خود Claude Code وصل می‌شه؛ هر خوندن و نوشتنی با ابزارهای MCP انجام می‌شه و CLI فقط روی فایل‌های محلی کار می‌کنه.

## شروع یه دوره
**راه پیشنهادی: پوشهٔ ورودی‌ها.**
1. یه پوشه بساز که راهنما و قالب بریف رو داشته باشه:
   ```text
   python plugins/jcs/cli/run.py inputs init "D:\courses\vibe-inputs"
   ```
2. `brief.md` رو با زبون خودت پر کن. هر چیز دیگه‌ای هم داری کنارش بذار: تصویر، ویدیو، صدا، PDF، کد، داده. `README.md` همون پوشه توضیح می‌ده هر نوع فایل چطور استفاده می‌شه. برای ویدیو و صدا یه خط توضیح در بریف لازمه، چون ایجنت نمی‌تونه ببینه یا بشنوه.
3. بزن:
   ```text
   /jcs:new "D:\courses\vibe-inputs"
   ```

پوشه بدون تغییر به `inputs/` پوشهٔ دوره کپی می‌شه. هر فایل در بخش `inputs` اسپک یه خط می‌گیره: چیه، در خود دوره میاد یا فقط منبعه. اگه فایلی جا بیفته، lint هشدار می‌ده.

راه‌های کوتاه‌تر:
- **فقط عنوان:** `/jcs:new "استارتر پایتون برای ۹ تا ۱۳ ساله‌ها"`. بقیه رو ایجنت تصمیم می‌گیره.
- **فقط یه فایل بریف:** `/jcs:new "D:\briefs\vibe.md"`.
- **spec.yaml آماده:** ایجنت فقط جاهای خالی رو پر می‌کنه.

هر چی در بریف یا اسپک نوشتی بر پیش‌فرض‌ها اولویت داره. در گیت ۰، تصمیم‌هایی که ایجنت خودش گرفته جدا نشون داده می‌شن.

**ترتیب ساخت:** پیش‌فرض درس‌نامه به درس‌نامه است: اول متن، بعد کامپوننت‌ها و رسانه با هم. اگه ترتیب دیگه‌ای می‌خوای، کافیه در چت بگی (مثلاً «اول همهٔ web-previewها رو بساز») یا در بریف بنویسی. `/jcs:status` ترتیب فعلی رو نشون می‌ده.

**درس‌های pilot:** اینکه کدوم درس‌ها اول ساخته بشن و در گیت ۲ ببینی‌شون، از سه جا قابل تعیینه: بخش «درس(های) pilot» در بریف، فیلد `structure.pilot` در اسپک، یا یادداشت تأیید گیت ۱ (`/jcs:approve blueprint pilot: c01/l03, c02/l01`). اگه چیزی نگی، ایجنت انتخاب می‌کنه (پیش‌فرض: درس اول).

پایپ‌لاین spec رو می‌سازه و در گیت ۰ منتظر می‌مونه. فایل `spec.md` رو بخون و `/jcs:approve spec` بزن یا تغییرات رو بگو. بعد blueprint ساخته می‌شه و در گیت ۱ (`blueprint.md`، `/jcs:approve blueprint`) دوباره منتظر می‌مونه. `/jcs:status` نشون می‌ده کجاییم. اگه بعد از تأیید یه گیت نظرت عوض شد، `/jcs:reopen <گیت> <چی باید عوض بشه>` دوره رو به همون گیت برمی‌گردونه. گیت‌های بعدی لغو می‌شن و هیچ فایلی پاک نمی‌شه.

## استفاده از CLI
```bash
python plugins/jcs/cli/run.py init "../Juniora Courses/my-course" --title "عنوان دوره"
python plugins/jcs/cli/run.py spec lint "../Juniora Courses/my-course/spec.yaml"
python plugins/jcs/cli/run.py status --path "../Juniora Courses/my-course"
python plugins/jcs/cli/run.py blueprint lint "../Juniora Courses/my-course/blueprint.yaml"
python plugins/jcs/cli/run.py blueprint render "../Juniora Courses/my-course/blueprint.yaml"
python plugins/jcs/cli/run.py catalog import tracks.json courses-p1.json courses-p2.json
# (فایل‌ها = جواب خام list-tracks-tool و list-courses-tool که ایجنت ذخیره کرده)
```

## گارد نوشتن روی سایت
هر `create-*` یا `update-*` روی `juniora-content-mcp` قبل از اجرا بررسی می‌شه. این موارد block می‌شن:
- MCQ با `answers` آرایه‌ای
- چت‌بات با `initial_message`
- CC با `codes` نامعتبر
- توکن ناشناخته در متن درس
- داخل پوشهٔ دوره: هر نوشتنی قبل از تأیید گیت ۳

بیرون از پوشهٔ دوره فقط بررسی payload انجام می‌شه.

## توسعه
```bash
python -m venv .venv && .venv/Scripts/pip install pyyaml pytest   # در ویندوز
python -m pytest
```
- برای هر قاعدهٔ lint یا گارد، یه fixture خوب و یه fixture بد لازمه. تست `test_every_rule_has_a_bad_fixture` این رو اجبار می‌کنه.
- روال تغییر و انتشار نسخه: `CONTRIBUTING.fa.md`
