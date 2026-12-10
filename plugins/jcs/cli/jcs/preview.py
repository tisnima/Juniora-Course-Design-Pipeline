"""`jcs preview`: the lessons as a learner meets them, on a 360 px phone, in the browser.

    reports/preview/index.html          list of lessons
    reports/preview/<chapter>-<lesson>.html
    reports/preview/files/...           copies of the web previews and images used

The folder is self-contained, so it can be opened from disk or published as one private
page to look at on a phone. It imitates the site (J-Kit tokens, the Figma lesson and
question screens); it is not the site's own renderer, so the final check is still the
disabled course on the site.

Like the site, a lesson is a series of sections (بخش); each is one bar of the progress bar
at the top, and its subsections (زیربخش) appear one under the other each time the learner
taps «ادامه». «همه در یک صفحه» shows every section with all its subsections.

Interactive: multiple choice, code completion (tap the buttons into the blanks) and
completion (typed into the box inside the sentence, checked with its regexes) give the
right/wrong feedback bars of the Figma kit. Web previews run in their frame; a web code
completion shows its page once it is right. A chatbot cannot answer here: its card says so.
Images not made yet show as a yellow box with their description.

Font: Dana (DanaFaNum), the site's font. When it is installed on this computer, its files
are copied into the folder so the page also shows it on a phone; the folder is
git-ignored in course workspaces and should be shared only privately.
"""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

import yaml

from . import blueprint as bpmod
from . import paths
from .content import TOKEN_LINE_RE, Lesson, load_lessons, split_token
from .lint import BLANK_RE

PLACEHOLDER_RE = re.compile(r"\[\[(IMAGE|VIDEO|AUDIO)_PLACEHOLDER:\s*(.*?)\]\]")
IMG_RE = re.compile(r"!\[([^\]]*)\]\(<?([^)>]+)>?\)")
ASSET_RE = re.compile(r"`?(assets/[^`\s|]+\.(?:svg|png|jpe?g|gif|webp))`?", re.I)
TYPE_FA = {"multi_choice": "سؤال چندگزینه‌ای", "code_completion": "سؤال تکمیل کد",
           "completion": "سؤال جای خالی", "interactive": "نظرسنجی", "chatbot": "چت‌بات",
           "web_preview": "وب‌پریوی", "dataset": "دیتاست", "blockpy": "بلاک‌پای", "form": "فرم"}


# ----------------------------------------------------------------------------- markdown
def _inline(text: str) -> str:
    """Escape, then **bold**, *italic*, `code`, [link](url)."""
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append(f"<code>{html.escape(p[1:-1])}</code>")
            continue
        p = html.escape(p, quote=False)
        p = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", p)
        p = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", p)
        p = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2" target="_blank">\1</a>', p)
        out.append(p)
    return "".join(out)


def markdown(body: str, media_for) -> str:
    """Small Markdown renderer for lesson steps (the subset the lesson-writing skill allows).
    `media_for(kind, description)` returns HTML for a placeholder."""
    lines = body.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("```"):
            lang = s[3:].strip()
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            out.append(f'<pre class="code" data-lang="{html.escape(lang)}"><code>'
                       f"{html.escape(chr(10).join(code))}</code></pre>")
            continue
        if not s:
            i += 1
            continue
        m = PLACEHOLDER_RE.fullmatch(s)
        if m:
            out.append(media_for(m.group(1).lower(), m.group(2)))
            i += 1
            continue
        m = IMG_RE.fullmatch(s)
        if m:
            out.append(media_for("url", m.group(2), alt=m.group(1)))
            i += 1
            continue
        h = re.match(r"^(#{1,4})\s+(.*)$", s)
        if h:
            level = min(len(h.group(1)) + 1, 4)
            out.append(f"<h{level}>{_inline(h.group(2))}</h{level}>")
            i += 1
            continue
        if s.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>" + "<br>".join(_inline(q) for q in quote) + "</blockquote>")
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                head = "".join(f"<th>{_inline(c)}</th>" for c in rows[0])
                body_rows = "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>"
                                    for r in rows[1:])
                out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body_rows}</tbody></table>")
            continue
        lm = re.match(r"^([-*]|\d+[.)])\s+", s)
        if lm:
            tag = "ol" if lm.group(1)[0].isdigit() else "ul"
            items = []
            while i < len(lines):
                m2 = re.match(r"^\s*([-*]|\d+[.)])\s+(.*)$", lines[i])
                if not m2:
                    break
                items.append(f"<li>{_inline(m2.group(2))}</li>")
                i += 1
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue
        para = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(
                r"^(#{1,4}\s|>|\||```|[-*]\s|\d+[.)]\s|\[\[|!\[|%)", lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{_inline(' '.join(para))}</p>")
    return "\n".join(out)


# ----------------------------------------------------------------------------- components
def _e(x) -> str:
    return html.escape(str(x if x is not None else ""))


def _feedback_attrs(c: dict) -> str:
    return (f' data-ok="{_e(c.get("correct_answer_text") or "آفرین! عالی بود")}"'
            f' data-bad="{_e(c.get("wrong_answer_text") or "دوباره تلاش کن")}"'
            f' data-explain="{_e(c.get("description") or "")}"')


def _footer() -> str:
    """Grey submit bar, green/red feedback bar, explanation, and the blue score strip (Figma)."""
    return ('<div class="q-foot"><button class="submit" disabled>ارسال پاسخ</button></div>'
            '<div class="q-result" hidden><span class="q-icon"></span><span class="q-msg"></span>'
            '<button class="explain-btn" hidden>ⓘ توضیحات</button>'
            '<button class="retry-btn" hidden>↻ تلاش دوباره</button></div>'
            '<div class="q-explain" hidden></div>'
            '<div class="q-score">🪙 جزئیات امتیاز <span>▾</span></div>')


def render_component(c: dict, wp_src) -> str:
    t = c.get("type")
    title = _inline(str(c.get("title") or ""))
    if c.get("_error"):
        return f'<div class="missing">فایل کامپوننت خراب است: {_e(c["_error"])}</div>'
    if t == "multi_choice":
        correct = [int(x) for x in (c.get("correct") or []) if str(x).isdigit()]
        multi = bool(c.get("is_multi"))
        ltr = " ltr" if c.get("force_ltr_choices") else ""
        choices = "".join(
            f'<label class="choice{ltr}"><input type="{"checkbox" if multi else "radio"}" '
            f'name="{_e(c.get("slug"))}" value="{i}"><span>{_inline(str(ch))}</span></label>'
            for i, ch in enumerate(c.get("choices") or []))
        hint = '<div class="q-hint">چند گزینه می‌تونه درست باشه.</div>' if multi else ""
        return (f'<div class="q mcq" data-correct="{_e(json.dumps(sorted(correct)))}"'
                f'{_feedback_attrs(c)}><div class="q-title">{title}</div>{hint}'
                f'<div class="choices">{choices}</div>{_footer()}</div>')
    if t == "code_completion":
        files = c.get("codes") or {}
        answers, blocks, full = [], [], []
        for name, code in files.items():
            code = str(code)
            pieces, last = [], 0
            for m in BLANK_RE.finditer(code):
                pieces.append(html.escape(code[last:m.start()]))
                pieces.append(f'<span class="blank" data-i="{len(answers)}"></span>')
                answers.append(m.group(1))
                last = m.end()
            pieces.append(html.escape(code[last:]))
            full.append(BLANK_RE.sub(lambda m: m.group(1), code))
            label = f'<div class="file-name">{_e(name)}</div>' if len(files) > 1 or name not in ("main.py", "index.html") else ""
            blocks.append(f'{label}<pre class="code"><code>{"".join(pieces)}</code></pre>')
        buttons = answers + [str(x) for x in (c.get("extra_buttons") or [])]
        buttons = sorted(set(buttons), key=lambda b: (len(b), b))
        btns = "".join(f'<button class="token">{_e(b)}</button>' for b in buttons)
        out = (f'<div class="q cc" data-answers="{_e(json.dumps(answers, ensure_ascii=False))}"'
               f'{_feedback_attrs(c)}><div class="q-title">{title or "جاهای خالی رو با دکمه‌ها پر کن."}</div>'
               f'{"".join(blocks)}<div class="tokens">{btns}</div>'
               f'<button class="clear-btn">↺ پاک کردن</button>')
        if c.get("cc_type") == "web" and c.get("show_preview"):
            out += (f'<div class="cc-output" hidden><div class="file-name">نتیجه</div>'
                    f'<iframe class="cc-web" data-html="{_e(chr(10).join(full))}"></iframe></div>')
        elif c.get("expected_output"):
            out += (f'<div class="cc-output" hidden><div class="file-name">خروجی</div>'
                    f'<pre class="code"><code>{_e(c.get("expected_output"))}</code></pre></div>')
        return out + _footer() + "</div>"
    if t == "completion":
        regexes = [a.get("regex") for a in (c.get("answers") or []) if isinstance(a, dict) and a.get("regex")]
        content = _inline(str(c.get("content") or ""))
        box = '<input class="answer" type="text" placeholder="پاسخ">'
        content = content.replace("____", box, 2) if "____" in content else content + " " + box
        return (f'<div class="q completion" data-regex="{_e(json.dumps(regexes, ensure_ascii=False))}"'
                f'{_feedback_attrs(c)}><div class="q-title">{title}</div><p class="fill">{content}</p>'
                f'{_footer()}</div>')
    if t == "interactive":
        items = "".join(
            f'<label class="choice"><input type="radio" name="{_e(c.get("slug"))}" value="{i}">'
            f'<span>{_inline(str(ch))}</span></label><div class="reply" hidden>{_inline(str(co))}</div>'
            for i, (ch, co) in enumerate(zip(c.get("choices") or [], c.get("contents") or [])))
        return (f'<div class="q interactive"><div class="q-title">{title}</div>'
                f'<div class="choices">{items}</div></div>')
    if t == "chatbot":
        limit = c.get("messages_count_limit")
        desc = str(c.get("description") or "").strip()
        return (f'<div class="q chatbot"><div class="q-title">💬 {title or "چت‌بات"}</div>'
                + (f'<div class="bubble">{_inline(desc)}</div>' if desc else "")
                + '<div class="chat-input"><span>پیامت رو بنویس…</span><b>➤</b></div>'
                f'<div class="note">روی سایت هوش مصنوعی جواب می‌ده؛ اینجا قابل امتحان نیست'
                f'{f" (هر نفر حداکثر {limit} پیام)" if limit else ""}.</div></div>')
    if t == "web_preview":
        src = wp_src(c)
        height = c.get("iframe_height") or 440
        if not src:
            return f'<div class="missing">وب‌پریوی «{_e(c.get("title") or c.get("slug"))}» هنوز ساخته نشده.</div>'
        return (f'<div class="wp"><iframe src="{_e(src)}" style="height:{int(height)}px" loading="lazy"></iframe>'
                f'<div class="wp-bar"><a class="wp-btn" href="{_e(src)}" target="_blank">⤢ بزرگ‌نمایی</a>'
                f'<a class="wp-btn green" href="{_e(src)}" download="index.html">⤓ دانلود کد</a></div></div>')
    return f'<div class="missing">{_e(TYPE_FA.get(t, t))} «{_e(c.get("title") or c.get("slug"))}»: پیش‌نمایش نداره.</div>'


def builtin_token(token: str) -> str:
    """Site tokens that are not components: videos and the AI for Oceans game."""
    if token.startswith("video."):
        return f'<div class="ph video">🎬 <b>ویدیو</b> ({_e(token.split("_", 1)[0][6:])}) روی سایت پخش می‌شه.</div>'
    if token.startswith("ai_for_oceans"):
        return '<div class="ph">🐟 <b>بازی AI for Oceans</b> روی سایت باز می‌شه.</div>'
    if token.startswith("align_"):
        return ""
    return f'<div class="missing">کد «%{_e(token)}%» شناخته نشد.</div>'


# ----------------------------------------------------------------------------- pages
def _media_assets(lesson: Lesson) -> dict[str, list[str]]:
    """step id -> asset paths named for it in media.md (table rows or headings with the step id)."""
    out: dict[str, list[str]] = {}
    f = lesson.dir / "media.md"
    if not f.exists():
        return out
    current = None
    for line in f.read_text(encoding="utf-8").splitlines():
        row = re.match(r"^\|\s*(s\d+-\d+)\s*\|", line)
        head = re.match(r"^#+\s.*?\b(s\d+-\d+)\b", line)
        if row:
            current = row.group(1)
        elif head:
            current = head.group(1)
        if current:
            for a in ASSET_RE.findall(line):
                out.setdefault(current, [])
                if a not in out[current]:
                    out[current].append(a)
    return out


class _Copier:
    """Copies the files a page uses into reports/preview/files/ and returns their relative URL."""

    def __init__(self, ws: Path, out: Path):
        self.ws, self.files = ws, out / "files"

    def file(self, rel: str) -> str | None:
        src = (self.ws / rel).resolve()
        try:
            src.relative_to(self.ws.resolve())
        except ValueError:
            return None
        if not src.is_file():
            return None
        dst = self.files / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return "files/" + Path(rel).as_posix()

    def folder_of(self, rel: str) -> str | None:
        src = (self.ws / rel).resolve()
        if not src.is_file():
            return None
        dst = self.files / Path(rel).parent
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src.parent, dst, ignore=shutil.ignore_patterns("*.zip", "_specs"))
        return "files/" + Path(rel).as_posix()


def _step_html(lesson: Lesson, sid: str, assets: dict, copier: _Copier) -> str:
    sf = lesson.steps.get(sid)
    used = iter(assets.get(sid, []))

    def media_for(kind, desc, alt=""):
        if kind == "url":
            local = desc if desc.startswith("assets/") else None
            url = copier.file(local) if local else (desc if desc.startswith("http") else None)
            if url:
                return f'<figure><img src="{_e(url)}" alt="{_e(alt)}"></figure>'
            return f'<div class="ph">🖼️ تصویر: {_e(alt or desc)}</div>'
        if kind == "image":
            ready = next(used, None)
            url = copier.file(ready) if ready else None
            if url:
                return (f'<figure><img src="{_e(url)}" alt="{_e(desc)}">'
                        f'<figcaption>ساخته شده؛ هنوز روی سایت آپلود نشده</figcaption></figure>')
        icon = {"image": "🖼️ تصویری که هنوز ساخته نشده", "video": "🎬 ویدیویی که هنوز ساخته نشده",
                "audio": "🔊 صدایی که هنوز ساخته نشده"}.get(kind, kind)
        return f'<div class="ph"><b>{icon}</b><br>{_e(desc)}</div>'

    def wp_src(c):
        return copier.folder_of(str(c.get("path") or f"web-previews/{c.get('slug')}/index.html"))

    if sf is None:
        return '<div class="missing">این زیربخش هنوز نوشته نشده.</div>'
    parts, buf = [], []
    for line in sf.body.splitlines():
        m = TOKEN_LINE_RE.match(line.strip())
        if m:
            parts.append(markdown("\n".join(buf), media_for))
            buf = []
            comp = split_token(m.group(1))
            if comp:
                c = lesson.components.get(comp[1])
                parts.append(render_component(c, wp_src) if c else
                             f'<div class="missing">کامپوننت «{_e(comp[1])}» پیدا نشد.</div>')
            else:
                parts.append(builtin_token(m.group(1)))
        else:
            buf.append(line)
    parts.append(markdown("\n".join(buf), media_for))
    return "\n".join(parts)


def lesson_page(ws: Path, bp: dict, lesson: Lesson, copier: _Copier, label: str, nav: str) -> str:
    """One lesson: a <section> per بخش holding a <div class="sub"> per زیربخش."""
    titles = {s.get("id"): s.get("title") for s in lesson.meta.get("sections") or [] if isinstance(s, dict)}
    plan = [s for s in bpmod.walk(bp) if f"{s.chapter}/{s.lesson}" == lesson.key]
    order = [s.data.get("id") for s in plan] or sorted(lesson.steps)
    assets = _media_assets(lesson)
    groups: dict[str, list[str]] = {}
    for sid in order:
        groups.setdefault(str(sid).split("-")[0], []).append(sid)
    sections = []
    for n, (sec, sids) in enumerate(groups.items(), 1):
        subs = "".join(f'<div class="sub" data-id="{_e(sid)}">{_step_html(lesson, sid, assets, copier)}</div>'
                       for sid in sids)
        name = titles.get(sec, "")
        sections.append(f'<section class="sec" data-title="{_e(name)}">'
                        f'<div class="sec-head">بخش {n}: {_e(name)}</div>{subs}</section>')
    hook = bpmod.next_hook(lesson.meta)
    end = ('<section class="sec end" data-title="پایان"><div class="sub"><h2>آفرین! درس تموم شد 🎉</h2>'
           + (f"<p><b>درس بعد:</b> {_inline(str(hook))}</p>" if hook else "") + f"{nav}</div></section>")
    return (_PAGE.replace("{{TITLE}}", _e(lesson.meta.get("title") or lesson.key))
            .replace("{{LABEL}}", _e(label)).replace("{{SECTIONS}}", "\n".join(sections) + end)
            .replace("{{CSS}}", _css(copier)).replace("{{JS}}", _JS))


def build(ws: Path, only: list[str] | None = None, embed_font: bool = True) -> Path:
    """Write reports/preview/ for every written lesson (or the given ones). Returns index.html."""
    from . import gatepage as gp
    bp_path = ws / "blueprint.yaml"
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    out = ws / "reports" / "preview"
    if (out / "files").exists():
        shutil.rmtree(out / "files")
    out.mkdir(parents=True, exist_ok=True)
    copier = _Copier(ws, out)
    copier.fonts = _copy_fonts(out) if embed_font else {}
    lessons = [le for le in load_lessons(ws) if le.steps and (not only or le.key in only)]
    if not lessons:
        raise ValueError("no written lesson to preview (content/<chapter>/<lesson>/ has no step files)")
    pilot = set(bpmod.pilot_lessons(bp))
    links = []
    for i, le in enumerate(lessons):
        name = le.key.replace("/", "-") + ".html"
        nxt = lessons[i + 1] if i + 1 < len(lessons) else None
        nav = (f'<p><a class="btn" href="{nxt.key.replace("/", "-")}.html">درس بعدی</a></p>' if nxt else "") \
            + '<p><a href="index.html">همهٔ درس‌ها</a></p>'
        label = gp.lesson_label(bp, le.key)
        if label == le.key:                      # no blueprint (e.g. the bundled example)
            label = str(le.meta.get("title") or le.key)
        (out / name).write_text(lesson_page(ws, bp, le, copier, label, nav), encoding="utf-8")
        star = " ⭐ نمونه" if le.key in pilot else ""
        links.append(f'<li><a href="{name}">{_e(label)}</a>{star} '
                     f'<span class="muted">({gp.fa(len(le.steps))} زیربخش)</span></li>')
    title = (bp.get("course") or {}).get("title") or (lessons[0].meta.get("course_title") if lessons else "") or ws.name
    index = (_INDEX.replace("{{TITLE}}", _e(title)).replace("{{LIST}}", "\n".join(links))
             .replace("{{CSS}}", _css(copier)))
    (out / "index.html").write_text(index, encoding="utf-8")
    return out / "index.html"


# ----------------------------------------------------------------------------- font
# Dana-FaNum file name → CSS weight (the site uses DanaFaNum: Persian digits)
DANA_WEIGHTS = {"Light": 300, "Regular": 400, "Medium": 500, "DemiBold": 600, "Bold": 700, "ExtraBold": 800}


def font_dirs() -> list[Path]:
    import os
    home = Path.home()
    dirs = [Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local")) / "Microsoft" / "Windows" / "Fonts",
            Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
            home / "Library" / "Fonts", Path("/Library/Fonts"),
            home / ".local" / "share" / "fonts", home / ".fonts", Path("/usr/share/fonts")]
    return [d for d in dirs if d.is_dir()]


def _copy_fonts(out: Path) -> dict[int, str]:
    """Copy the installed Dana-FaNum files into files/fonts/; weight → relative URL."""
    found: dict[int, str] = {}
    for d in font_dirs():
        for name, weight in DANA_WEIGHTS.items():
            if weight in found:
                continue
            for ext in ("woff2", "woff", "ttf"):
                hits = sorted(d.glob(f"Dana-FaNum-{name}.{ext}")) or sorted(d.rglob(f"Dana-FaNum-{name}.{ext}"))
                if hits:
                    dst = out / "files" / "fonts" / hits[0].name
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(hits[0], dst)
                    found[weight] = f"files/fonts/{hits[0].name}"
                    break
    return found


def _font_css(fonts: dict[int, str]) -> str:
    """@font-face for every weight: the copied file first, then the installed font by name."""
    rules = []
    for name, weight in DANA_WEIGHTS.items():
        srcs = []
        if weight in fonts:
            fmt = {"woff2": "woff2", "woff": "woff", "ttf": "truetype"}[fonts[weight].rsplit(".", 1)[1]]
            srcs.append(f'url("{fonts[weight]}") format("{fmt}")')
        srcs += [f'local("Dana-FaNum-{name}")', f'local("Dana-FaNum {name}")', f'local("DanaFaNum-{name}")']
        rules.append(f'@font-face{{font-family:"JcsDana";font-weight:{weight};font-display:swap;'
                     f'src:{",".join(srcs)}}}')
    return "\n".join(rules)


def _css(copier: _Copier) -> str:
    tokens = paths.KNOWLEDGE / "design-system" / "tokens.css"
    return (_font_css(getattr(copier, "fonts", {})) + "\n"
            + (tokens.read_text(encoding="utf-8") if tokens.exists() else "") + _STYLE)


_STYLE = r"""
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;background:#d9d9d9;font-family:"JcsDana",var(--jk-font-fa,Tahoma),Tahoma,sans-serif;color:#1f1f1f}
button,input{font-family:inherit}
.phone{width:360px;max-width:100vw;min-height:100vh;margin:0 auto;background:#f6f6f6;display:flex;flex-direction:column}
@media(min-width:500px){.phone{margin:16px auto;min-height:772px;border-radius:24px;overflow:hidden;box-shadow:0 8px 30px #0003}}
header{position:sticky;top:0;z-index:5;background:#fff;padding:10px 14px 8px;border-bottom:1px solid #eee}
header .top{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:13px}
header .top b{font-size:14px;font-weight:700}
.progress{display:flex;gap:4px;margin-top:8px}
.progress i{flex:1;height:5px;border-radius:3px;background:#e5e5e5;overflow:hidden;position:relative}
.progress i b{position:absolute;inset:0 0 0 auto;background:#27a0e4;width:0;transition:width .25s}
.tools{display:flex;gap:10px;align-items:center;margin-top:6px;font-size:11px;color:#777;flex-wrap:wrap}
.tools label{cursor:pointer}.tools a{color:#27a0e4;cursor:pointer}
main{flex:1;padding:14px}
.sec{display:none}.sec.active{display:block}
.sub{display:none}.sub.shown{display:block;animation:fade .25s}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1}}
@media(prefers-reduced-motion:reduce){.sub.shown{animation:none}}
.sec-head{display:none}
.all .sec,.all .sub{display:block}.all .cont{display:none}
.all .sec-head{display:block;background:#27a0e4;color:#fff;border-radius:10px;padding:6px 12px;margin:18px 0 8px;font-size:13px;font-weight:600}
.cont{text-align:left;margin:16px 0 8px}
h1,h2,h3,h4{font-weight:800}h2{font-size:18px;margin:4px 0 10px}h3{font-size:16px}h4{font-size:15px}
p,li{font-size:14px;line-height:32px;font-weight:300}
strong{font-weight:700}
code{font-family:Consolas,"JcsDana","Courier New",monospace;background:#ececec;border-radius:4px;padding:0 4px;direction:ltr;unicode-bidi:isolate;font-size:13px}
pre.code{direction:ltr;text-align:left;background:#fff;border:1px solid #e5e5e5;border-radius:12px;padding:10px;overflow-x:auto;font-size:13px;line-height:22px}
pre.code code{background:none;padding:0}
blockquote{margin:10px 0;padding:10px 12px;background:#fff;border-radius:12px;border-right:4px solid #a0e747;font-size:14px;line-height:28px}
table{border-collapse:collapse;width:100%;font-size:13px;background:#fff}td,th{border:1px solid #e5e5e5;padding:6px}
figure{margin:10px 0;text-align:center}figure img{max-width:100%;border-radius:16px;border:1px solid #e5e5e5;background:#fff}
figcaption{font-size:11px;color:#a07a00}
.ph{margin:10px 0;padding:14px;border:2px dashed #e0b000;background:#fff8dc;border-radius:12px;font-size:13px;line-height:24px}
.ph.video{border-color:#27a0e4;background:#eaf5fe}
.missing{margin:10px 0;padding:12px;border:2px dashed #e5484d;background:#fff0f0;border-radius:12px;font-size:13px}
.q{background:#fff;border-radius:16px;margin:14px 0;overflow:hidden;border:1px solid #eee}
.q-title{padding:12px 14px 4px;font-weight:500;font-size:14px;line-height:26px}
.q-hint{padding:0 14px;font-size:11px;color:#888}
.choices{padding:6px 12px 12px}
.choice{display:flex;gap:8px;align-items:flex-start;padding:10px 12px;margin:6px 0;border:1px solid transparent;border-radius:12px;cursor:pointer;font-size:14px;line-height:24px;font-weight:300}
.choice.ltr{direction:ltr;text-align:left}
.choice:has(input:checked){border-color:#27a0e4;background:#eaf5fe}
.choice.right{border-color:#30a46c;background:#e6f6ec;color:#18794e}
.choice.wrong{border-color:#e5484d;background:#fdecec;color:#ce2c31}
.q-foot{background:#efefef;padding:10px 12px;display:flex}
button{cursor:pointer}
.submit{border:1px solid #ccc;background:#f5f5f5;color:#aaa;border-radius:20px;padding:6px 16px;font-size:14px}
.submit:not([disabled]){background:#a0e747;border-color:#6fb51f;color:#1f1f1f;box-shadow:0 2px 0 #6fb51f}
.q-result{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:10px 12px;color:#fff;font-size:14px}
.q-result.ok{background:#2fab6e}.q-result.bad{background:#e5555e}
.q-msg{flex:1;line-height:24px}
.q-result button{background:#fff;border:0;border-radius:16px;padding:5px 12px;font-size:13px;box-shadow:0 2px 0 #0002}
.q-explain{padding:12px 14px;font-size:13px;line-height:26px;background:#fafafa;border-top:1px solid #eee}
.q-score{background:#e3effa;padding:7px 14px;font-size:12px;font-weight:600;display:flex;justify-content:space-between}
.file-name{font-size:11px;color:#888;padding:0 14px;direction:ltr;text-align:left}
.cc pre.code{margin:4px 12px}
.blank{display:inline-block;min-width:44px;border-bottom:2px solid #27a0e4;background:#eaf5fe;border-radius:4px;padding:0 4px;min-height:18px;vertical-align:bottom}
.blank.filled{background:#fff3c4}
.tokens{display:flex;flex-wrap:wrap;gap:6px;padding:8px 12px;direction:ltr}
.token{border:1px solid #ccc;background:#fff;border-radius:8px;padding:4px 10px;font-family:Consolas,"JcsDana","Courier New",monospace;font-size:13px;box-shadow:0 2px 0 #ddd}
.clear-btn{margin:0 12px 8px;border:0;background:none;color:#27a0e4;font-size:12px}
.cc-output{margin:0 12px 10px}.cc-output pre.code{margin:4px 0}
.cc-web{width:100%;height:220px;border:1px solid #e5e5e5;border-radius:12px;background:#fff}
.fill{padding:4px 14px 10px;text-align:center;font-weight:400}
.answer{width:90px;padding:4px 10px;border:1px solid #ccc;border-radius:18px;font-size:14px;text-align:center;box-shadow:inset 0 -2px 0 #ddd}
.answer:focus{outline:none;border-color:#27a0e4}
.completion.ok-state .answer{border-color:#30a46c;background:#e6f6ec;color:#18794e}
.completion.bad-state .answer{border-color:#e5484d;background:#fdecec;color:#ce2c31}
.reply{margin:0 12px 8px;padding:10px 12px;background:#eaf5fe;border-radius:12px;font-size:13px;line-height:24px}
.chatbot .bubble{margin:8px 14px;padding:10px 12px;background:#f1f1f1;border-radius:14px 14px 4px 14px;font-size:13px;line-height:24px}
.chatbot .chat-input{margin:8px 14px;padding:8px 12px;border:1px solid #ddd;border-radius:20px;color:#aaa;font-size:13px;display:flex;justify-content:space-between}
.chatbot .note{padding:0 14px 12px;font-size:11px;color:#888}
.wp{margin:14px 0;background:#fff;border-radius:16px;overflow:hidden;border:1px solid #eee}
.wp iframe{width:100%;border:0;display:block}
.wp-bar{padding:8px 10px;display:flex;justify-content:space-between;background:#fff}
.wp-btn{font-size:13px;border:1px solid #ddd;border-radius:16px;padding:4px 12px;color:#1f1f1f;text-decoration:none;box-shadow:0 2px 0 #ddd}
.wp-btn.green{background:#a0e747;border-color:#6fb51f;box-shadow:0 2px 0 #6fb51f}
.btn,.next{background:#a0e747;border:1px solid #6fb51f;border-radius:20px;padding:7px 24px;font-size:14px;color:#1f1f1f;text-decoration:none;box-shadow:0 2px 0 #6fb51f;font-weight:500}
.end{text-align:center}
.muted{color:#888;font-size:12px}
.index ul{line-height:34px;font-size:14px}
"""

_PAGE = """<!DOCTYPE html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}}: پیش‌نمایش</title><style>{{CSS}}</style></head>
<body><div class="phone" id="phone">
<header><div class="top"><b>{{TITLE}}</b><span id="count"></span></div>
<div class="progress" id="progress"></div>
<div class="tools"><span>{{LABEL}}</span><label><input type="checkbox" id="all"> همه در یک صفحه</label>
<a id="back">بخش قبلی</a><a href="index.html">فهرست</a></div></header>
<main id="main">{{SECTIONS}}</main>
</div><script>{{JS}}</script></body></html>
"""

_INDEX = """<!DOCTYPE html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}}: پیش‌نمایش درس‌ها</title><style>{{CSS}}</style></head>
<body><div class="phone index"><header><div class="top"><b>{{TITLE}}</b><span>پیش‌نمایش</span></div></header>
<main><p>درس‌ها همون‌طور که یادگیرنده روی گوشی می‌بینه. شبیه سایته ولی خود سایت نیست؛ کادر زرد یعنی تصویری که هنوز ساخته نشده.</p>
<ul>{{LIST}}</ul></main></div></body></html>
"""

_JS = r"""
{
const secs=[...document.querySelectorAll('.sec')];const real=secs.filter(s=>!s.classList.contains('end'));
const prog=document.getElementById('progress');const fa=n=>n.toLocaleString('fa');
real.forEach(()=>{const i=document.createElement('i');i.appendChild(document.createElement('b'));prog.appendChild(i)});
const shown=secs.map(()=>1);let cur=0;
const cont=document.createElement('div');cont.className='cont';
const next=document.createElement('button');next.className='next';next.textContent='ادامه';cont.appendChild(next);
function render(scroll){
 secs.forEach((s,i)=>{s.classList.toggle('active',i===cur);
  [...s.querySelectorAll('.sub')].forEach((u,k)=>u.classList.toggle('shown',i<cur||(i===cur&&k<shown[i])))});
 [...prog.children].forEach((b,i)=>{const subs=real[i].querySelectorAll('.sub').length;
  b.firstChild.style.width=(i<cur?100:i===cur?Math.round(100*shown[i]/subs):0)+'%'});
 const s=secs[cur];const subs=s.querySelectorAll('.sub');
 cont.hidden=cur===secs.length-1&&shown[cur]>=subs.length;s.appendChild(cont);
 next.textContent=shown[cur]<subs.length?'ادامه':(cur<secs.length-2?'بخش بعد':'ادامه');
 document.getElementById('count').textContent=cur<real.length?`بخش ${fa(cur+1)} از ${fa(real.length)}`:'پایان';
 document.getElementById('back').hidden=cur===0;
 if(scroll==='top')window.scrollTo(0,0);
 else if(scroll==='last'){const v=[...subs].filter(u=>u.classList.contains('shown'));v[v.length-1].scrollIntoView({behavior:'smooth',block:'start'})}}
next.onclick=()=>{const subs=secs[cur].querySelectorAll('.sub');
 if(shown[cur]<subs.length){shown[cur]++;render('last')}else if(cur<secs.length-1){cur++;render('top')}};
document.getElementById('back').onclick=()=>{if(cur>0){cur--;render('top')}};
document.getElementById('all').onchange=e=>document.getElementById('phone').classList.toggle('all',e.target.checked);
render('top');
function result(q,ok){const r=q.querySelector('.q-result');r.hidden=false;r.className='q-result '+(ok?'ok':'bad');
 r.querySelector('.q-icon').textContent=ok?'✔':'!';
 r.querySelector('.q-msg').textContent=ok?q.dataset.ok:q.dataset.bad;
 const ex=r.querySelector('.explain-btn');ex.hidden=!(ok&&q.dataset.explain);
 r.querySelector('.retry-btn').hidden=ok;q.querySelector('.q-foot').hidden=true;
 q.classList.toggle('ok-state',ok);q.classList.toggle('bad-state',!ok);
 ex.onclick=()=>{const e=q.querySelector('.q-explain');e.textContent=q.dataset.explain;e.hidden=!e.hidden};
 r.querySelector('.retry-btn').onclick=()=>reset(q);}
function reset(q){q.querySelector('.q-result').hidden=true;q.querySelector('.q-foot').hidden=false;q.querySelector('.q-explain').hidden=true;
 q.classList.remove('ok-state','bad-state');
 q.querySelectorAll('.choice').forEach(c=>c.classList.remove('right','wrong'));
 q.querySelectorAll('input').forEach(i=>{i.checked=false;if(i.type==='text')i.value=''});
 if(q.classList.contains('cc'))clearCC(q);q.querySelector('.submit').disabled=true;}
document.querySelectorAll('.mcq').forEach(q=>{const sub=q.querySelector('.submit');
 q.querySelectorAll('input').forEach(i=>i.onchange=()=>sub.disabled=!q.querySelector('input:checked'));
 sub.onclick=()=>{const want=JSON.parse(q.dataset.correct);const got=[...q.querySelectorAll('input:checked')].map(i=>+i.value).sort();
  const ok=JSON.stringify(want)===JSON.stringify(got);
  q.querySelectorAll('.choice').forEach((c,k)=>{if(c.querySelector('input').checked)c.classList.add(want.includes(k)?'right':'wrong')});
  result(q,ok)}});
function clearCC(q){q.querySelectorAll('.blank').forEach(b=>{b.textContent='';b.classList.remove('filled')});
 const o=q.querySelector('.cc-output');if(o)o.hidden=true}
document.querySelectorAll('.cc').forEach(q=>{const sub=q.querySelector('.submit');const blanks=[...q.querySelectorAll('.blank')];
 q.querySelectorAll('.token').forEach(t=>t.onclick=()=>{const b=blanks.find(x=>!x.textContent);if(!b)return;
  b.textContent=t.textContent;b.classList.add('filled');sub.disabled=blanks.some(x=>!x.textContent)});
 blanks.forEach(b=>b.onclick=()=>{b.textContent='';b.classList.remove('filled');sub.disabled=true});
 q.querySelector('.clear-btn').onclick=()=>{clearCC(q);sub.disabled=true};
 sub.onclick=()=>{const want=JSON.parse(q.dataset.answers);const ok=blanks.every((b,k)=>b.textContent===want[k]);
  const o=q.querySelector('.cc-output');if(o&&ok){o.hidden=false;const f=o.querySelector('iframe');if(f)f.srcdoc=f.dataset.html}
  result(q,ok)}});
document.querySelectorAll('.completion').forEach(q=>{const sub=q.querySelector('.submit');const ins=[...q.querySelectorAll('.answer')];
 ins.forEach(i=>i.oninput=()=>sub.disabled=ins.some(x=>!x.value.trim()));
 sub.onclick=()=>{const rs=JSON.parse(q.dataset.regex);let ok=true;
  ins.forEach((inp,k)=>{let good=false;try{good=new RegExp((rs[k]||rs[0]||'').replace(/^\(\?i\)/,''),'u').test(inp.value)}catch(e){}ok=ok&&good});
  result(q,ok)}});
document.querySelectorAll('.interactive').forEach(q=>q.querySelectorAll('input').forEach(i=>i.onchange=()=>{
 q.querySelectorAll('.reply').forEach(r=>r.hidden=true);i.closest('.choice').nextElementSibling.hidden=false}));
}
"""
