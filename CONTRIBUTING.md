# مشارکت در Juniora Course Studio

این راهنما برای تغییر دادن **خود پلاگین** است: skillها، ایجنت‌ها، فرمان‌ها، قواعد lint و CLI.
برای ساختن دوره با پلاگین، [`README.md`](README.md) رو ببین.

## راه‌اندازی محیط توسعه (یک بار)
```bash
git clone https://github.com/tisnima/Juniora-Course-Design-Pipeline.git
cd Juniora-Course-Design-Pipeline
python -m venv .venv
.venv/Scripts/pip install -e ".[dev]"      # ویندوز
# .venv/bin/pip install -e ".[dev]"        # مک و لینوکس
python -m pytest                           # همه باید سبز باشن
```
اختیاری:
- `pip install -e ".[media]"` برای Playwright (اندازه‌گیری web-preview) و صدای web-preview
- ffmpeg برای ffprobe

## ساختار ریپو
```text
.claude-plugin/marketplace.json   ← مارکت‌پلیس «juniora»
plugins/jcs/
├─ .claude-plugin/plugin.json     ← نسخهٔ پلاگین
├─ commands/    ← فرمان‌های /jcs:*
├─ agents/      ← زیرایجنت‌ها (نویسنده، سازنده، منتقدها، publisher و …)
├─ skills/      ← دانش و روال هر کار (SKILL.md + references/)
├─ knowledge/   ← دادهٔ محصول: کاتالوگ، نقص‌های MCP، house rules، چک‌لیست‌های QA، توکن‌های J-Kit
├─ templates/   ← قالب بریف، spec، blueprint و پوشهٔ ورودی
├─ hooks/       ← گارد نوشتن روی سایت و ثبت ledger
├─ cli/jcs/     ← CLI پایتون: lint، test، report، sync، export، analytics و …
├─ evals/       ← evalهای skill
└─ web-preview-kit/
tests/          ← pytest (fixtureهای خوب و بد برای هر قاعده)
docs/           ← پلن و چک‌لیست پیشرفت
```

## امتحان کردن تغییرات قبل از انتشار
نسخهٔ محلی رو بدون نصب، برای یه جلسه بار کن:
```bash
claude --plugin-dir ./plugins/jcs
```
یا مارکت‌پلیس رو از پوشهٔ محلی اضافه کن:
```bash
claude plugin marketplace add ./
claude plugin install jcs@juniora
```
بعد از هر تغییر یه بار اعتبارسنجی کن:
```bash
claude plugin validate .
```

## روال تغییر
1. **شاخه بزن.** مستقیم روی `main` کار نکن:
   ```bash
   git checkout -b fix/mcq-shuffle
   ```
2. **تغییر بده و تست بنویس.**
   - **هر قاعدهٔ جدید یه تست لازم داره.** قاعدهٔ lint یا گارد بدون یه fixture خوب و یه fixture بد قبول نمی‌شه. تست `test_every_rule_has_a_bad_fixture` این رو چک می‌کنه.
   - `python -m pytest` باید کامل سبز باشه.
3. **Pull Request بفرست.** CI روی ویندوز و لینوکس با پایتون ۳.۱۱ و ۳.۱۳ تست‌ها رو اجرا می‌کنه. نفر دیگه ریویو می‌کنه و merge می‌کنه.
4. بعد از merge، هر کس پلاگین رو به‌روز می‌کنه:
   ```bash
   claude plugin marketplace update juniora
   claude plugin update jcs@juniora
   ```

## قواعد نوشتن
- **زبان:** SKILL.md، ایجنت‌ها و فرمان‌ها انگلیسی نوشته می‌شن تا دقت مدل بالاتر بره، با مثال‌های فارسی. راهنماهایی که آدم‌ها می‌خونن، مثل README، فارسی‌ان.
- **frontmatter:** اگه `description` شامل `": "` باشه، از `>-` استفاده کن، وگرنه YAML خراب می‌شه.
- **فقط `publisher` روی سایت می‌نویسه.** هیچ ایجنت دیگه‌ای ابزار `create-*` یا `update-*` نمی‌گیره (تست چک می‌کنه).
- **ارجاع به فایل‌ها:** هر مسیری که در skill یا فرمان نوشته می‌شه، مثل `knowledge/...` یا `references/...`، باید وجود داشته باشه (تست چک می‌کنه).
- **نگارش فارسی:** قواعد دستور خط فرهنگستان. کسرهٔ اضافه بعد از «ه» به شکل «هٔ» نوشته می‌شه. تشدید فقط جایی که ابهام هست. «بخش و زیربخش» درسته، نه «گام». جزئیات در `plugins/jcs/knowledge/house-rules.md`.

## کجا چی رو عوض کنیم
| موقعیت | کار |
|---|---|
| بازخورد انسانی (در گیت، ریویوی سایت یا مترموست) | با تاریخ و منبع در `plugins/jcs/knowledge/house-rules.md` ثبت کن. house rule بر هر skill اولویت داره. اگه قابل ماشینی شدنه، به lint تبدیلش کن. |
| MCP عوض شد | `/jcs:mcp-changed` رو اجرا کن. برای نقص‌های رفع‌شده در `knowledge/mcp-gaps.yaml` بنویس `status: fixed` و فهرست `when_fixed` رو انجام بده. |
| یه دوره تموم شد | `/jcs:retro` رو اجرا کن. پیشنهادهای پذیرفته‌شده به house rule یا lint تبدیل می‌شن. |
| منتقدها چیزی رو جا انداختن | `/jcs:calibrate` رو روی یه درس واقعی اجرا کن. منتقدی که recallش زیر ۰.۸ باشه، prompt یا چک‌لیستش اصلاح می‌شه. |
| skillی اشتباه کار کرد | یه case به `plugins/jcs/evals/` اضافه کن و اجرا کن: `claude plugin eval plugins/jcs --runs 1`. هزینهٔ مدل داره. |

## نسخه و انتشار
- **semver:**
  - patch: اصلاح متن یا قاعده
  - minor: skill، فرمان یا قاعدهٔ جدید
  - major: تغییر فرمت `spec.yaml` یا workspace دوره
- نسخه باید در این چهار فایل یکی باشه (تست چک می‌کنه):
  - `plugins/jcs/.claude-plugin/plugin.json`
  - `.claude-plugin/marketplace.json`
  - `pyproject.toml`
  - `plugins/jcs/cli/jcs/__init__.py`
- با هر نسخه، `CHANGELOG.md` و `docs/CHECKLIST.fa.md` رو هم به‌روز کن.

## چیزهایی که نباید commit بشن
- توکن، رمز یا فایل‌های `.env`
- پوشه‌های دوره: هر دوره ریپوی git جدای خودش رو داره
- ویدیو، صدا و فایل‌های zip بزرگ
