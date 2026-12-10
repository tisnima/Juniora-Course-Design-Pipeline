# چک‌لیست پیاده‌سازی jcs

پلن کامل: `docs/plan.md`. هر وقت یه مرحله تموم شد، این فایل همراه همون commit به‌روز می‌شه.

**الان کجاییم (۲۰۲۶-۱۲-۱۰):** M1 تا M5 کامل شدن، به‌علاوهٔ ساده‌سازی گیت‌ها و پیش‌نمایش درس‌ها (نسخهٔ 0.12.0، 292 تست). بعدی: امتحان روند جدید روی یه دورهٔ تازه در مسیر آزمایشی، و آزمایش‌های انتها‌به‌انتها روی دوره‌های واقعی.

## M1: پایه ✅ (commit `6796281`)
- [x] ریپوی git، اسکلت پلاگین `jcs` و marketplace `juniora`
- [x] CLI پایه: `init`، `state`، `spec lint` (SPEC-001…023)
- [x] knowledge: `mcp-gaps.yaml`، کاتالوگ (۲۱ مسیر، ۱۸۶ دوره)، ۱۹ resource، کاراکترها، توکن‌های J-Kit، `house-rules.md`
- [x] skillها: `juniora-mcp-guide`، `juniora-product`، `course-spec`
- [x] hook گارد (G1…G6) و hook ثبت ledger
- [x] انتقال دو skill قبلی: `comp-multi-choice`، `comp-code-exercise-judge`
- [x] CI (Ubuntu و Windows)

## M2: طراحی ✅ (commit `6b280b5`)
- [x] دسترسی فقط با OAuth؛ CLI فقط روی فایل‌های محلی کار می‌کنه (`catalog import`)
- [x] skillها: `retention-playbook` (R1…R23)، `course-design`، `jcs-pipeline`
- [x] `blueprint lint` (BP-001…020) و `blueprint render` (blueprint.md برای گیت ۱)
- [x] `status`: کجاییم و منتظر کی
- [x] ایجنت‌ها: `spec-author`، `course-architect`
- [x] فرمان‌ها: `/jcs:new`، `/jcs:continue`، `/jcs:status`، `/jcs:approve`
- [x] گیت ۰ (spec) با `spec render` → spec.md (تصمیم کاربر، ۲۰۲۶-۱۱-۳۰؛ نسخهٔ 0.3.0)
- [x] `/jcs:reopen <gate> <دلیل>`: برگشت به گیت تأییدشده، لغو گیت‌های بعدی، علامت «کهنه» روی خروجی‌های قبلی (درخواست کاربر، ۲۰۲۶-۱۱-۳۰؛ نسخهٔ 0.5.1)
- [x] ورودی بریف متنی: `/jcs:new <فایل.md>` + قالب `templates/brief.md` (نسخهٔ 0.5.2)
- [x] پوشهٔ ورودی‌ها `inputs/` برای هر فایلی (تصویر، ویدیو، صدا، سند، کد) + فهرست در اسپک (نسخهٔ 0.6.0)
- [x] انتخاب درس‌های pilot توسط کاربر: بریف، `structure.pilot`، یا یادداشت گیت ۱ (نسخهٔ 0.6.0)
- [x] واژه‌ها: بخش/زیربخش به‌جای گام؛ «قلاب درس بعد» به‌جای «قلاب فردا» (دوره خودخوانه‌ست) (نسخهٔ 0.6.0)
- [x] پیش‌فرض: هیچ دورهٔ بعدی پیشنهاد نمی‌شه، مگه اینکه اسپک بخواد (نسخهٔ 0.6.1)
- [x] درست‌نویسی فرهنگستان: مرجع کامل + LL-012…016؛ اضافه «هٔ»؛ تشدید فقط جای ابهام (نسخهٔ 0.7.0)
- [x] ترتیب ساخت قابل تغییر (پیش‌فرض درس‌نامه به درس‌نامه)؛ `state production` (نسخهٔ 0.7.1)

## آزمایش واقعی اول: `vibe-coding`
- [x] نصب پلاگین (`jcs@juniora`، scope: user)
- [x] spec از روی عنوان، lint تمیز
- [ ] blueprint ساخته بشه و lint تمیز باشه
- [ ] بررسی گیت ۱ با هم: کیفیت دوره + ضعف‌های ایجنت‌ها
- [ ] اصلاح پلاگین بر اساس یافته‌ها (قبل از M3)

## M3: تولید درس‌ها ✅ (M3a `def21e6`، M3b)
- [x] فرمت فایل‌های درس و `scaffold` از روی blueprint
- [x] skill `lesson-writing` (ساختار گام، قالب درس، قلاب‌ها)
- [x] skill `persian-style` (+ مرجع‌های `juniora-skill`؛ قواعدش در lint با رفع false positiveها)
- [x] skill `scientific-accuracy`
- [x] skillهای کامپوننت: `comp-code-completion`، `comp-other`
- [x] skillهای کامپوننت: `comp-web-preview` (+ کیت ۱۷ قالب و `wp build`)، `comp-chatbot`
- [x] skill `media` (SVG، brief تصویر و ویدیو، فشرده‌سازی کراس‌پلتفرم)
- [x] skill `juniora-design-system` + `design css` → `tokens.css`
- [x] ایجنت‌ها: `lesson-writer`، `component-builder`
- [x] ایجنت `media-designer`
- [x] `jcs lint` (LS ساختار و توکن، LL فارسی، LC کامپوننت‌ها)
- [x] `jcs test` (اجرای کدها، CC، جاج، بررسی ایستای وب‌پریوی)
- [x] `wp measure`: اندازه‌گیری وب‌پریوی در ۳ اندازه با Playwright (اختیاری)
- [x] گیت ۲: `report pilot` → reports/qa-pilot.md

## M4: QA و انتشار ✅ (0.8.0 و 0.9.0)
- [x] ایجنت‌های منتقد: pedagogy، language، accuracy، engagement
- [x] `learner-simulator` (پنج پرسونا)
- [x] منتقدهای حمله‌ای: `cc-breaker` و `question-breaker` (چندگزینه‌ای + regex جای خالی)
- [x] `qa-arbiter` و حلقهٔ سازنده و منتقد (حداکثر ۳ دور)، `jcs review`
- [x] چک‌لیست‌ها (`knowledge/qa-checklists.yaml`)، skill `qa-review`، `report qa`، lint سطح دوره LX
- [x] `/jcs:qa`
- [x] `jcs export` (از سایت به workspace، بدون توکن)
- [x] skill `sync-publish`: `sync plan/next/done/verify` با ابزارهای MCP
- [x] ایجنت `publisher` (تنها ایجنت با اجازهٔ نوشتن) و `exporter`
- [x] `manual-steps.md` از روی `mcp-gaps.yaml`
- [x] گیت ۳ و فرمان `/jcs:publish`

## M5: اصلاح دوره و نگهداری ✅ (0.10.0)
- [x] خوندن درست کلید چندگزینه‌ای‌ها: `[true]` یعنی گزینهٔ اول؛ فقط آرایهٔ شماره‌ها EX-002 حساب می‌شه (یافتهٔ اصلاح وب‌آپ ۱؛ نسخهٔ 0.11.0)
- [x] skill `course-revision` و `/jcs:revise` (export → audit → change-spec)
- [x] skill `course-analytics` و `/jcs:analyze` (کارت‌های 2920، 2917، 2921 با فیلتر دوره)
- [x] skill `jcs-maintenance`، `/jcs:mcp-changed`، `/jcs:retro`، `/jcs:refresh-catalog`
- [x] ایجنت `analyst`
- [x] کالیبره کردن منتقدها با خطای کاشته‌شده (`/jcs:calibrate`، `calibrate plant|score`)
- [x] evalهای skill (۵ case؛ هنوز اجرا نشده چون هزینهٔ مدل داره)
- [x] راهنمای نفر دوم (`CONTRIBUTING.md`)

## ساده‌سازی بعد از آزمایش اول ✅ (0.12.0)
- [x] سه گیت به‌جای چهار: «طرح دوره» (اسپک و بلوپرینت با هم)، «درس نمونه»، «انتشار»
- [x] صفحهٔ هر گیت با «چیزهایی که باید تو تصمیم بگیری» شروع می‌شه (`.jcs/questions.yaml`، حداکثر ۵ سؤال با پیشنهاد)
- [x] فارسی ساده بدون کد داخلی در صفحه‌های گیت و decisions.md؛ جزئیات در `reports/plan-details.md`
- [x] تأیید طرح و درس نمونه با جواب معمولی در چت؛ انتشار فقط با `/jcs:approve publish`
- [x] `jcs preview` / `/jcs:preview`: درس‌ها روی قاب گوشی، با سؤال‌های قابل جواب دادن و وب‌پریوی‌های زنده
- [x] از تیم فنی پرسیدیم (۱۴۰۵/۰۹/۱۹): دورهٔ غیرفعال از یادگیرنده پنهانه ولی روی سایت هست، تو Metabase دیده می‌شه و ادمین هم می‌تونه ببینتش. پس دادهٔ دوره‌های مسیر آزمایشی رو از آمار کنار می‌ذاریم.
- [ ] مسیر آزمایشی برای تولید دوره با ایجنت (کاربر می‌سازه) و ثبتش در کاتالوگ

## تست‌های انتها‌به‌انتهای پلن ⬜
- [ ] revise فقط-خواندنی: export دورهٔ ۳۷ (کدآپ‌استارتر) و audit؛ باید مشکل‌های شناخته‌شده رو پیدا کنه
- [ ] new: دورهٔ ۲ درسی آزمایشی در مسیر آزمایشی `agent-playground` (track 22، همیشه غیرفعال)، همهٔ گیت‌ها، sync و verify سبز
- [ ] playbook: audit روی کدآپ‌استارتر و ai-1 باید `cu2c6t9w`، `6ddbieiv` و «چاپلوس ۱» رو پیدا کنه
- [ ] بررسی دورهٔ ۲۰۱ و فصل ۱ hack-1 برای MCQهای `answers:[N]`

## کارهای باز و تصمیم‌های منتظر
- [x] ریپوی GitHub: `tisnima/Juniora-Course-Design-Pipeline`، README و CONTRIBUTING، CI سبز روی ویندوز و لینوکس
- [ ] پاک کردن دو skill قدیمی از `~/.claude/skills` بعد از اطمینان از پلاگین
- [ ] تازه کردن ۱۹ resource MCP (کپی از دامپ ۲۹ جولای) و ثبت schema کامل ابزارها
- [x] asset‌های جونیورا داخل پلاگین (`plugins/jcs/assets/`: لوگو، کاراکترها، اینکو، تصویرسازی‌ها، Lottie)؛ `characters.yaml` به این مسیرها اشاره می‌کنه (۲۰۲۶-۱۲-۰۱)
- [x] خروجی‌های اولویت‌دار Figma وارد ریپو شدند: هفت نمای Courses، آیکون‌ها، لوگوهای SVG و نسخه‌های تاریک کاراکترها. [فهرست خروجی](figma-export-list.fa.md)
- [x] SVG هوشا از خروجی محلی فیگما وارد شد؛ پیش‌نمایش وب از دکمهٔ دولایه و فونت کد Consolas استفاده می‌کنه.
- [ ] در صورت نیاز از تیم طراحی: SVG و نسخهٔ تاریک کاراکتر هک، SVG لوگوی دوزبانه و حالت‌های تکمیلی هوشا.
- [ ] فونت DanaFaNum داخل وب‌پریوی: الان فقط اگه روی دستگاه باشه نشون داده می‌شه (فونت بیرونی ممنوعه)؛ از تیم فنی بپرسیم آدرس فونت روی دامنهٔ جونیورا هست یا نه
- [ ] جداکنندهٔ چند دکمهٔ تله در `extra_buttons` سؤال‌های CC (فعلاً فقط حالت تک‌دکمه دیده شده)
- [ ] صدا داخل درس: شکل جاسازی مستند نیست (`x-audio-embed`)؛ یه زیربخش زنده رو با MCP بخونیم یا از تیم محصول بپرسیم. تا اون موقع صدا فقط داخل وب‌پریوی
- [ ] (اختیاری) ffmpeg/ffprobe روی ویندوز، برای خوندن خودکار مدت ویدیو و فشرده‌سازی تصویرها
- [ ] (اختیاری) README.md و LICENSE داخل پوشهٔ پلاگین، فقط اگه روزی بخوایم عمومی منتشرش کنیم
