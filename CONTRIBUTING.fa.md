# راهنمای نفر دوم و روال تغییر

## شروع کار (یک بار)
1. ریپو رو بگیر و از پوشهٔ `Pipeline` نصب کن:
   ```text
   claude plugin marketplace add "<مسیر Pipeline>"
   claude plugin install jcs@juniora
   ```
2. در Claude Code سرور MCP جونیورا با اسم دقیق `juniora-content-mcp` (OAuth) و Metabase وصل باشن.
3. پایتون ۳.۱۱ یا بالاتر و `pip install -e ".[dev]"` (برای اجرای تست‌ها). Playwright و ffmpeg اختیاری‌ان.
4. هر وقت تغییری merge شد: `claude plugin marketplace update juniora` و `claude plugin update jcs@juniora`، بعد reload.

## کار روزانه با دوره‌ها
| می‌خوای… | فرمان |
|---|---|
| دورهٔ تازه بسازی | `/jcs:new <پوشهٔ ورودی‌ها یا بریف یا عنوان>` |
| ببینی کجای مسیری | `/jcs:status` |
| ادامه بدی | `/jcs:continue` |
| گیتی رو تأیید کنی | `/jcs:approve <spec\|blueprint\|pilot\|publish> [یادداشت]` |
| تصمیم تأییدشده رو عوض کنی | `/jcs:reopen <گیت> <دلیل>` |
| QA بگیری | `/jcs:qa [درس]` |
| منتشر کنی | `/jcs:publish` |
| دورهٔ موجود رو اصلاح کنی | `/jcs:revise <id یا slug> "<چی عوض بشه>"` |
| دادهٔ واقعی ببینی | `/jcs:analyze` |
| بعد از انتشار جمع‌بندی کنی | `/jcs:retro` |

تأیید و بازکردن گیت‌ها فقط کار آدمه؛ ایجنت هیچ‌وقت خودش گیت رو رد نمی‌کنه. قبل از گیت ۳ هیچ چیزی روی سایت نوشته نمی‌شه.

## روال تغییر خود پلاگین
1. **شاخه بزن** و هر تغییر رو با PR بفرست؛ نفر دیگه ریویو می‌کنه.
2. **هر قاعدهٔ جدید = یه تست.** قاعدهٔ lint یا گارد بدون fixture خوب و بد merge نمی‌شه. `python -m pytest` باید سبز باشه.
3. **بازخورد انسانی → `plugins/jcs/knowledge/house-rules.md`** با تاریخ و منبع. house-rule روی هر skill اولویت داره؛ اگه ماشینی‌شدنیه، به lint تبدیلش کن.
4. **وقتی MCP عوض شد:** `/jcs:mcp-changed`. برای موارد رفع‌شده در `knowledge/mcp-gaps.yaml`: `status: fixed` و انجام فهرست `when_fixed`.
5. **بعد از هر دوره:** `/jcs:retro`؛ پیشنهادهای پذیرفته‌شده به house rule یا lint تبدیل می‌شن. هر چند وقت یه بار `/jcs:calibrate` روی یه درس واقعی.
6. **eval skillها:** `claude plugin eval plugins/jcs --runs 1` (هزینهٔ مدل داره)؛ هر بار skillی اشتباه کرد یه case اضافه کن.
7. **نسخه (semver):** patch برای اصلاح متن یا قاعده، minor برای skill یا فرمان یا قاعدهٔ جدید، major برای تغییر فرمت `spec.yaml` یا workspace. نسخه در `plugin.json`، `marketplace.json`، `pyproject.toml` و `cli/jcs/__init__.py` یکی باشه (تست چک می‌کنه). `CHANGELOG.md` و `docs/CHECKLIST.fa.md` رو به‌روز کن.
8. SKILL.mdها انگلیسی‌ان (دقت مدل) با مثال فارسی؛ راهنماهای انسانی فارسی‌ان.
