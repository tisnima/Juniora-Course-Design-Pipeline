# Juniora Course Studio (jcs)

یه پلاگین Claude Code برای نوشتن، بررسی، تست و انتشار دوره‌های جونیورا با `juniora-content-mcp`.

روش کار spec-محوره:
- اول یه `spec.yaml` بی‌ابهام نوشته می‌شه.
- بعد دوره مرحله‌به‌مرحله ساخته می‌شه.
- انسان فقط در سه گیت دخالت می‌کنه: blueprint، درس pilot، قبل از انتشار.

پلن کامل در فایل `docs/plan.md` است.

## وضعیت (نسخه‌ی 0.1.0، milestone M1)
| بخش | وضعیت |
|---|---|
| اسکلت پلاگین و marketplace | ✅ |
| CLI: `init`، `state`، `spec lint`، `mcp snapshot/diff`، `catalog refresh` | ✅ |
| hook گارد (MCQ، چت‌بات، CC، توکن‌ها، گیت ۳) و hook ثبت ledger | ✅ |
| skillها: `juniora-mcp-guide`، `juniora-product`، `course-spec`، `comp-multi-choice`، `comp-code-exercise-judge` | ✅ |
| knowledge: فهرست نقص‌های MCP، کاتالوگ ۲۱ مسیر و ۱۸۶ دوره، ۱۹ resource، کاراکترها، توکن‌های J-Kit | ✅ |
| فرمان‌های `/jcs:*` و ایجنت‌ها | M2 به بعد |

## نصب (برای هر دو نفر)
```text
/plugin marketplace add <مسیر یا آدرس گیت این ریپو>
/plugin install jcs@juniora
```

پیش‌نیازها:
- Python 3.11 یا بالاتر و `pyyaml` (`pip install pyyaml`). در مک `python3` کافیه.
- سرور MCP جونیورا در Claude Code با اسم دقیق `juniora-content-mcp` (نوع http، آدرس `https://juniora.org/mcp/content`). اسم مهمه، چون hookها روی همین اسم فعال می‌شن.
- برای CLI، متغیر `JUNIORA_CONTENT_MCP_TOKEN`. خود Claude Code با OAuth وصل می‌شه و توکن لازم نداره. ولی CLI برای snapshot و (در آینده) sync مستقیم به سرور درخواست می‌ده.

## استفاده از CLI
```bash
python plugins/jcs/cli/run.py init "../Juniora Courses/my-course" --title "عنوان دوره"
python plugins/jcs/cli/run.py spec lint "../Juniora Courses/my-course/spec.yaml"
python plugins/jcs/cli/run.py state show --path "../Juniora Courses/my-course"
python plugins/jcs/cli/run.py mcp diff        # چه چیزی در سرور MCP عوض شده؟
python plugins/jcs/cli/run.py catalog refresh # به‌روزرسانی فهرست مسیرها و دوره‌ها
```

## گارد نوشتن روی سایت
هر `create-*` یا `update-*` روی `juniora-content-mcp` قبل از اجرا بررسی می‌شه. این موارد block می‌شن:
- MCQ با `answers` آرایه‌ای
- چت‌بات با `initial_message`
- CC با `codes` نامعتبر
- توکن ناشناخته در متن درس
- داخل پوشه‌ی دوره: هر نوشتنی قبل از تأیید گیت ۳

بیرون از پوشه‌ی دوره فقط بررسی payload انجام می‌شه.

## توسعه
```bash
python -m venv .venv && .venv/Scripts/pip install pyyaml pytest   # در ویندوز
python -m pytest
```
- برای هر قاعده‌ی lint یا گارد، یه fixture خوب و یه fixture بد لازمه. تست `test_every_rule_has_a_bad_fixture` این رو اجبار می‌کنه.
- روال تغییر و انتشار نسخه: `CONTRIBUTING.fa.md`
