---
name: comp-chatbot
description: >
  Build or review a Juniora chatbot component (چت‌بات, %chatbot_<slug>%,
  assignment_item_chatbot) and the lesson assistant prompt (جویا): the local
  YAML, the four mandatory parts of the instructions (identity, lesson
  context, safety block for ages 9-16, answer format), model/temperature/
  message cap, never sending initial_message, at most one per chapter, and
  designing chatbot activities that reach a result in about 3 messages.
  Use for any chatbot or AI-assistant prompt work, or when lint reports LC-006.
---

# Chatbot

## Local file `components/<slug>.yaml`
```yaml
type: chatbot
slug: vc-c01-studio-bot
title: "دستیار استودیو"
description: "بهش بگو چه صفحه‌ای می‌خوای؛ کدش رو برات می‌نویسه."
model: <model id used on the site>   # copy from an existing chatbot record (get-…-chatbot-full-tool)
temperature: 0.4                     # low for teaching; up to 0.8 for creative tasks
messages_count_limit: 30             # 1-50 per learner (LC-006)
use_threads: true
show_instructions: false
instructions: |
  # هویت و نقش
  …
  # زمینه‌ی درس (فقط بر اساس همین پاسخ بده)
  …
  # ایمنی
  …
  # قالب پاسخ
  …
```
**Never** add `initial_message` (it breaks the server, mcp-gaps; guard G2 blocks it). Put
the greeting in the instructions: «در اولین پاسخ، خودت رو در یک جمله معرفی کن».

## The four parts of `instructions` (all mandatory)
Source: juniora-skill `ai-assistant/preprompts.md`.
1. **هویت و نقش:** who the bot is (default «جویا»; a task bot may have its own name), for
   which course and level, spoken warm Persian, address the learner as «تو», short answers.
2. **زمینه‌ی درس:** the lesson text the bot may use, verbatim, with a text summary for each
   video and image (the model cannot see them). «فقط و فقط بر اساس این متن؛ اگه نیست، بگو
   توی این درس بهش نپرداختیم.» Safe general questions are allowed.
3. **ایمنی** (fixed block, keep the heading word «ایمنی»; lint checks it):
   ```text
   # ایمنی
   - مخاطب ۹ تا ۱۶ ساله است؛ هر پاسخ برای این سن امن و مناسب باشه.
   - محتوای خشن، بزرگسال، ترسناک یا نامناسب نساز.
   - سؤال بی‌ربط و غیرعمومی رو مؤدبانه به درس برگردون.
   - هیچ‌وقت اطلاعات شخصی (اسم کامل، شماره، آدرس، مدرسه، عکس) نخواه و اگه کاربر داد، بگو لازم نیست.
   - همیشه محترمانه و حمایتگر باش؛ هیچ‌وقت تحقیر یا تهدید نکن.
   ```
   Add course rules from `spec.accuracy_safety` (e.g. hack: only defensive, no real targets).
4. **قالب پاسخ:** one friendly sentence → simple step-by-step help → encouragement. At most
   one emoji per answer (house rule; the old guide said 2-3).

## Designing a chatbot activity
- At most one chatbot per chapter (SPEC-016 / BP-015). Never in the first 10% of a course.
- The task must reach a visible result in about 3 messages; give the learner a starter
  prompt to copy in the step text.
- LLM output is not deterministic: never grade a question on what the bot said. Questions
  around a chatbot use fixed examples.
- If the bot writes code (e.g. HTML), the instructions cap the size («یک فایل HTML تکی،
  حداکثر ۱۲۰ خط، بدون لینک یا اسکریپت بیرونی»).
