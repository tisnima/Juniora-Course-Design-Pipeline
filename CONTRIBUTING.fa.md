# روال تغییر

1. **شاخه بزن** و هر تغییر رو با PR بفرست؛ نفر دوم ریویو می‌کنه.
2. **هر قاعده‌ی جدید = یه تست.** قاعده‌ی lint یا گارد بدون fixture خوب و بد merge نمی‌شه.
3. **بازخورد انسانی → `plugins/jcs/knowledge/house-rules.md`.** با تاریخ و منبع (گیت، ریویوی سایت، مترموست). house-rule روی هر skill اولویت داره. اگه قابل ماشینی شدنه، در PR بعدی به lint تبدیلش کن.
4. **وقتی MCP عوض شد:**
   - `python plugins/jcs/cli/run.py mcp diff`
   - برای موارد رفع‌شده در `knowledge/mcp-gaps.yaml`: `status: fixed` و انجام فهرست `when_fixed`
   - `mcp snapshot` و commit
5. **نسخه (semver):**
   - patch: اصلاح متن یا قاعده
   - minor: skill، فرمان یا قاعده‌ی جدید
   - major: تغییر فرمت `spec.yaml` یا workspace
   - نسخه در `plugin.json`، `marketplace.json`، `pyproject.toml` و `cli/jcs/__init__.py` یکی باشه (تست چک می‌کنه).
   - `CHANGELOG.md` رو به‌روز کن.
6. SKILL.mdها انگلیسی هستن (دقت مدل) با مثال فارسی. راهنماهای انسانی فارسی‌ان.
