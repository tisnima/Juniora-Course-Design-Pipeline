---
description: Build the phone preview of the course's written lessons (reports/preview/index.html) so the human can read them as a learner would, answer the questions and try the web previews; optionally publish it as a private page to open on a phone.
argument-hint: "[lesson keys…]"
---

Build the lesson preview for the course in the current folder. Lessons: "$ARGUMENTS"
(empty = every lesson that has text).

1. Run `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" preview $ARGUMENTS --path .`.
   If it says there is no written lesson, say so in one line and stop.
2. Tell the human in plain Persian, at most 5 lines: the full path of
   `reports/preview/index.html` (open it in a browser), which lessons are in it, and that
   it imitates the site but is not the site (the final look is the disabled course on the
   site after publishing).
3. If the human wants it on their phone, publish the folder `reports/preview/` as one
   private page with every file in it (if a publishing tool for pages is connected) and
   give the link. It stays private until they share it. Never send it anywhere else.
