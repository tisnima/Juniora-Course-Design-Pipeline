"""`jcs preview`: the lessons as a learner meets them, on a 360 px phone, in the browser.

    reports/preview/index.html          list of lessons
    reports/preview/<chapter>-<lesson>.html
    reports/preview/files/...           copies of the web previews and images used

The folder is self-contained, so it can be opened from disk or published as one private
page to look at on a phone. It imitates the site (J-Kit tokens, the Figma lesson and
question screens); it is not the site's own renderer, so the final check is still the
disabled course on the site.

Interactive: multiple choice, code completion (tap the buttons into the blanks) and
completion (typed answer checked with its regexes) give the same right/wrong feedback the
site gives. Web previews run in their frame. A chatbot cannot answer here: its card says so.
Images not made yet show as a yellow box with their description.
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
    return (f' data-ok="{_e(c.get("correct_answer_text") or "آفرین! درسته.")}"'
            f' data-bad="{_e(c.get("wrong_answer_text") or "دوباره تلاش کن.")}"'
            f' data-explain="{_e(c.get("description") or "")}"')


def _footer() -> str:
    return ('<div class="q-foot"><button class="submit" disabled>ارسال پاسخ</button></div>'
            '<div class="q-result" hidden><span class="q-msg"></span>'
            '<button class="explain-btn" hidden>توضیحات</button>'
            '<button class="retry-btn" hidden>تلاش دوباره</button></div>'
            '<div class="q-explain" hidden></div>')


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
        return (f'<div class="q mcq" data-correct="{_e(json.dumps(sorted(correct)))}"'
                f'{_feedback_attrs(c)}><div class="q-title">{title}</div>'
                f'<div class="choices">{choices}</div>{_footer()}</div>')
    if t == "code_completion":
        files = c.get("codes") or {}
        answers, blocks = [], []
        for name, code in files.items():
            code = str(code)
            pieces, last = [], 0
            for m in BLANK_RE.finditer(code):
                pieces.append(html.escape(code[last:m.start()]))
                pieces.append(f'<span class="blank" data-i="{len(answers)}"></span>')
                answers.append(m.group(1))
                last = m.end()
            pieces.append(html.escape(code[last:]))
            blocks.append(f'<div class="file-name">{_e(name)}</div><pre class="code"><code>{"".join(pieces)}</code></pre>')
        buttons = answers + [str(x) for x in (c.get("extra_buttons") or [])]
        buttons = sorted(set(buttons), key=lambda b: (len(b), b))
        btns = "".join(f'<button class="token">{_e(b)}</button>' for b in buttons)
        out = (f'<div class="q cc" data-answers="{_e(json.dumps(answers, ensure_ascii=False))}"'
               f'{_feedback_attrs(c)}><div class="q-title">{title or "جاهای خالی رو پر کن"}</div>'
               f'{"".join(blocks)}<div class="tokens">{btns}</div>'
               f'<button class="clear-btn">پاک کردن</button>')
        if c.get("expected_output"):
            out += (f'<div class="cc-output" hidden><div class="file-name">خروجی</div>'
                    f'<pre class="code"><code>{_e(c.get("expected_output"))}</code></pre></div>')
        return out + _footer() + "</div>"
    if t == "completion":
        regexes = [a.get("regex") for a in (c.get("answers") or []) if isinstance(a, dict) and a.get("regex")]
        content = _inline(str(c.get("content") or "")).replace("____", "<b>____</b>")
        return (f'<div class="q completion" data-regex="{_e(json.dumps(regexes, ensure_ascii=False))}"'
                f'{_feedback_attrs(c)}><div class="q-title">{title}</div><p>{content}</p>'
                f'<input class="answer" type="text" placeholder="جوابت رو بنویس">{_footer()}</div>')
    if t == "interactive":
        items = "".join(
            f'<label class="choice"><input type="radio" name="{_e(c.get("slug"))}" value="{i}">'
            f'<span>{_inline(str(ch))}</span></label><div class="reply" hidden>{_inline(str(co))}</div>'
            for i, (ch, co) in enumerate(zip(c.get("choices") or [], c.get("contents") or [])))
        return (f'<div class="q interactive"><div class="q-title">{title}</div>'
                f'<div class="choices">{items}</div></div>')
    if t == "chatbot":
        limit = c.get("messages_count_limit")
        greet = str(c.get("instructions") or "").strip().splitlines()[:1]
        return (f'<div class="q chatbot"><div class="q-title">💬 {title or "چت‌بات"}</div>'
                f'<div class="bubble">{_e(greet[0]) if greet else "…"}</div>'
                f'<div class="chat-input">پیامت رو بنویس…</div>'
                f'<div class="note">این چت‌بات روی سایت با هوش مصنوعی جواب می‌ده و اینجا قابل امتحان نیست'
                f'{f" (حداکثر {limit} پیام)" if limit else ""}.</div></div>')
    if t == "web_preview":
        src = wp_src(c)
        height = c.get("iframe_height") or 440
        if not src:
            return f'<div class="missing">وب‌پریوی «{_e(c.get("title") or c.get("slug"))}» هنوز ساخته نشده.</div>'
        return (f'<div class="wp"><iframe src="{_e(src)}" style="height:{int(height)}px" loading="lazy"></iframe>'
                f'<div class="wp-bar"><a href="{_e(src)}" target="_blank">بزرگ‌نمایی</a></div></div>')
    return f'<div class="missing">{_e(TYPE_FA.get(t, t))} «{_e(c.get("title") or c.get("slug"))}»: پیش‌نمایش نداره.</div>'


# ----------------------------------------------------------------------------- pages
def _media_assets(lesson: Lesson) -> dict[str, list[str]]:
    """step id -> asset paths named for it in media.md (the table rows start with the step id)."""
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


def lesson_page(ws: Path, bp: dict, lesson: Lesson, copier: _Copier, label: str, nav: str) -> str:
    sections = {s.get("id"): s.get("title") for s in lesson.meta.get("sections") or [] if isinstance(s, dict)}
    plan = [s for s in bpmod.walk(bp) if f"{s.chapter}/{s.lesson}" == lesson.key]
    order = [s.data.get("id") for s in plan] or sorted(lesson.steps)
    assets = _media_assets(lesson)
    screens = []
    for n, sid in enumerate(order, 1):
        sf = lesson.steps.get(sid)
        sec = sid.split("-")[0] if sid else ""
        used = iter(assets.get(sid, []))

        def media_for(kind, desc, alt="", _used=used):
            if kind == "url":
                local = desc if desc.startswith("assets/") else None
                url = copier.file(local) if local else (desc if desc.startswith("http") else None)
                if url:
                    return f'<figure><img src="{_e(url)}" alt="{_e(alt)}"></figure>'
                return f'<div class="ph">🖼️ تصویر: {_e(alt or desc)}</div>'
            if kind == "image":
                ready = next(_used, None)
                url = copier.file(ready) if ready else None
                if url:
                    return (f'<figure><img src="{_e(url)}" alt="{_e(desc)}">'
                            f'<figcaption>ساخته شده؛ هنوز روی سایت آپلود نشده</figcaption></figure>')
            icon = {"image": "🖼️ تصویری که هنوز ساخته نشده", "video": "🎬 ویدیویی که هنوز ساخته نشده",
                    "audio": "🔊 صدایی که هنوز ساخته نشده"}.get(kind, kind)
            return f'<div class="ph"><b>{icon}</b><br>{_e(desc)}</div>'

        def wp_src(c):
            rel = str(c.get("path") or f"web-previews/{c.get('slug')}/index.html")
            return copier.folder_of(rel)

        if sf is None:
            body = '<div class="missing">این زیربخش هنوز نوشته نشده.</div>'
        else:
            parts, buf = [], []
            for line in sf.body.splitlines():
                m = TOKEN_LINE_RE.match(line.strip())
                comp = split_token(m.group(1)) if m else None
                if comp:
                    parts.append(markdown("\n".join(buf), media_for))
                    buf = []
                    c = lesson.components.get(comp[1])
                    parts.append(render_component(c, wp_src) if c else
                                 f'<div class="missing">کامپوننت «{_e(comp[1])}» پیدا نشد.</div>')
                else:
                    buf.append(line)
            parts.append(markdown("\n".join(buf), media_for))
            body = "\n".join(parts)
        screens.append(f'<section class="screen" data-n="{n}"><div class="sec-title">'
                       f'{_e(sections.get(sec, ""))}</div>{body}</section>')
    total = len(screens)
    hook = bpmod.next_hook(lesson.meta)
    end = (f'<section class="screen end" data-n="{total + 1}"><h2>آفرین! درس تموم شد 🎉</h2>'
           + (f"<p><b>درس بعد:</b> {_inline(str(hook))}</p>" if hook else "") + f"{nav}</section>")
    return _PAGE.replace("{{TITLE}}", _e(lesson.meta.get("title") or lesson.key)) \
        .replace("{{LABEL}}", _e(label)).replace("{{TOTAL}}", str(total)) \
        .replace("{{SCREENS}}", "\n".join(screens) + end).replace("{{CSS}}", _css()) \
        .replace("{{JS}}", _JS)


def build(ws: Path, only: list[str] | None = None) -> Path:
    """Write reports/preview/ for every written lesson (or the given ones). Returns index.html."""
    from . import gatepage as gp
    bp_path = ws / "blueprint.yaml"
    bp = yaml.safe_load(bp_path.read_text(encoding="utf-8")) if bp_path.exists() else {}
    out = ws / "reports" / "preview"
    if (out / "files").exists():
        shutil.rmtree(out / "files")
    out.mkdir(parents=True, exist_ok=True)
    copier = _Copier(ws, out)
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
        (out / name).write_text(lesson_page(ws, bp, le, copier, label, nav), encoding="utf-8")
        star = " ⭐ نمونه" if le.key in pilot else ""
        links.append(f'<li><a href="{name}">{_e(label)}</a>{star} '
                     f'<span class="muted">({gp.fa(len(le.steps))} زیربخش)</span></li>')
    title = (bp.get("course") or {}).get("title") or ws.name
    index = _INDEX.replace("{{TITLE}}", _e(title)).replace("{{LIST}}", "\n".join(links)) \
        .replace("{{CSS}}", _css())
    (out / "index.html").write_text(index, encoding="utf-8")
    return out / "index.html"


def _css() -> str:
    tokens = paths.KNOWLEDGE / "design-system" / "tokens.css"
    return (tokens.read_text(encoding="utf-8") if tokens.exists() else "") + _STYLE


_STYLE = r"""
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;background:#d9d9d9;font-family:var(--jk-font-fa,Tahoma),Tahoma,sans-serif;color:#1f1f1f}
.phone{width:360px;max-width:100vw;min-height:100vh;margin:0 auto;background:#f6f6f6;display:flex;flex-direction:column}
@media(min-width:500px){.phone{margin:16px auto;min-height:772px;border-radius:24px;overflow:hidden;box-shadow:0 8px 30px #0003}}
header{position:sticky;top:0;z-index:5;background:#fff;padding:10px 14px 8px;border-bottom:1px solid #eee}
header .top{display:flex;justify-content:space-between;align-items:center;font-size:13px}
header .top b{font-size:14px}
.progress{display:flex;gap:3px;margin-top:8px}
.progress i{flex:1;height:4px;border-radius:2px;background:#e5e5e5}
.progress i.on{background:#2a9df4}
.tools{display:flex;gap:8px;margin-top:6px;font-size:11px;color:#777}
.tools label{cursor:pointer}
main{flex:1;padding:14px}
.screen{display:none}
.screen.active,.all .screen{display:block}
.all .screen{border-bottom:2px dashed #ccc;padding-bottom:16px;margin-bottom:16px}
.sec-title{font-size:11px;color:#888;margin-bottom:4px}
h2{font-size:18px;margin:4px 0 10px}h3{font-size:16px}h4{font-size:15px}
p,li{font-size:14px;line-height:32px;font-weight:300}
code{font-family:Consolas,monospace;background:#ececec;border-radius:4px;padding:0 4px;direction:ltr;unicode-bidi:isolate}
pre.code{direction:ltr;text-align:left;background:#fff;border:1px solid #e5e5e5;border-radius:12px;padding:10px;overflow-x:auto;font-size:13px;line-height:22px}
pre.code code{background:none;padding:0}
blockquote{margin:10px 0;padding:10px 12px;background:#fff;border-radius:12px;border-right:4px solid #a0e747}
table{border-collapse:collapse;width:100%;font-size:13px;background:#fff}td,th{border:1px solid #e5e5e5;padding:6px}
figure{margin:10px 0;text-align:center}figure img{max-width:100%;border-radius:16px;border:1px solid #e5e5e5;background:#fff}
figcaption{font-size:11px;color:#a07a00}
.ph{margin:10px 0;padding:14px;border:2px dashed #e0b000;background:#fff8dc;border-radius:12px;font-size:13px;line-height:24px}
.missing{margin:10px 0;padding:12px;border:2px dashed #e5484d;background:#fff0f0;border-radius:12px;font-size:13px}
.q{background:#fff;border-radius:16px;margin:12px 0;overflow:hidden;border:1px solid #eee}
.q-title{padding:12px 14px 4px;font-weight:600;font-size:14px;line-height:26px}
.q>p{padding:0 14px}
.choices{padding:6px 12px 12px}
.choice{display:flex;gap:8px;align-items:flex-start;padding:10px 12px;margin:6px 0;border:1px solid transparent;border-radius:12px;cursor:pointer;font-size:14px;line-height:24px}
.choice.ltr{direction:ltr;text-align:left}
.choice:has(input:checked){border-color:#2a9df4;background:#eaf5fe}
.choice.right{border-color:#30a46c;background:#e6f6ec;color:#18794e}
.choice.wrong{border-color:#e5484d;background:#fdecec;color:#ce2c31}
.q-foot{background:#efefef;padding:10px 12px;display:flex}
button{font-family:inherit;cursor:pointer}
.submit{border:1px solid #ccc;background:#f5f5f5;color:#aaa;border-radius:20px;padding:6px 16px;font-size:14px}
.submit:not([disabled]){background:#a0e747;border-color:#6fb51f;color:#1f1f1f}
.q-result{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:10px 12px;color:#fff;font-size:14px}
.q-result.ok{background:#30a46c}.q-result.bad{background:#e5484d}
.q-msg{flex:1;line-height:24px}
.q-result button{background:#fff;border:0;border-radius:16px;padding:5px 12px;font-size:13px}
.q-explain{padding:12px 14px;font-size:13px;line-height:26px;background:#fafafa;border-top:1px solid #eee}
.file-name{font-size:11px;color:#888;padding:0 14px;direction:ltr;text-align:left}
.cc pre.code{margin:4px 12px}
.blank{display:inline-block;min-width:44px;border-bottom:2px solid #2a9df4;background:#eaf5fe;border-radius:4px;padding:0 4px;min-height:18px;vertical-align:bottom}
.blank.filled{background:#fff3c4}
.tokens{display:flex;flex-wrap:wrap;gap:6px;padding:8px 12px;direction:ltr}
.token{border:1px solid #ccc;background:#fff;border-radius:8px;padding:4px 10px;font-family:Consolas,monospace;font-size:13px}
.token:disabled{opacity:.35}
.clear-btn{margin:0 12px 8px;border:0;background:none;color:#2a9df4;font-size:12px}
.cc-output pre.code{margin:4px 12px 10px}
.answer{margin:4px 14px 12px;width:calc(100% - 28px);padding:8px 10px;border:1px solid #ccc;border-radius:10px;font-family:inherit;font-size:14px}
.reply{margin:0 12px 8px;padding:10px 12px;background:#eaf5fe;border-radius:12px;font-size:13px;line-height:24px}
.chatbot .bubble{margin:8px 14px;padding:10px 12px;background:#f1f1f1;border-radius:14px 14px 14px 4px;font-size:13px;line-height:24px}
.chatbot .chat-input{margin:8px 14px;padding:8px 12px;border:1px solid #ddd;border-radius:20px;color:#aaa;font-size:13px}
.chatbot .note{padding:8px 14px 12px;font-size:11px;color:#888}
.wp{margin:12px 0;background:#fff;border-radius:16px;overflow:hidden;border:1px solid #eee}
.wp iframe{width:100%;border:0;display:block}
.wp-bar{padding:6px 12px;font-size:12px;text-align:left;background:#fafafa}
footer{position:sticky;bottom:0;background:#fff;border-top:1px solid #eee;padding:10px 14px;display:flex;justify-content:space-between}
.btn,footer button{background:#a0e747;border:1px solid #6fb51f;border-radius:20px;padding:7px 22px;font-size:14px;color:#1f1f1f;text-decoration:none}
footer button.back{background:#fff;border-color:#ccc}
footer button:disabled{visibility:hidden}
.all footer{display:none}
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
<a href="index.html">فهرست</a></div></header>
<main id="main">{{SCREENS}}</main>
<footer><button class="back" id="back">قبلی</button><button id="next">ادامه</button></footer>
</div><script>const TOTAL={{TOTAL}};{{JS}}</script></body></html>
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
const screens=[...document.querySelectorAll('.screen')];let cur=0;
const prog=document.getElementById('progress');
for(let i=0;i<TOTAL;i++){prog.appendChild(document.createElement('i'))}
function show(i){cur=Math.max(0,Math.min(screens.length-1,i));
 screens.forEach((s,k)=>s.classList.toggle('active',k===cur));
 [...prog.children].forEach((b,k)=>b.classList.toggle('on',k<=cur));
 document.getElementById('count').textContent=cur<TOTAL?`${(cur+1).toLocaleString('fa')} از ${TOTAL.toLocaleString('fa')}`:'';
 document.getElementById('back').disabled=cur===0;document.getElementById('next').disabled=cur===screens.length-1;
 window.scrollTo(0,0);location.hash=cur+1}
document.getElementById('next').onclick=()=>show(cur+1);
document.getElementById('back').onclick=()=>show(cur-1);
document.getElementById('all').onchange=e=>document.getElementById('phone').classList.toggle('all',e.target.checked);
show((parseInt(location.hash.slice(1))||1)-1);
function result(q,ok){const r=q.querySelector('.q-result');r.hidden=false;r.className='q-result '+(ok?'ok':'bad');
 r.querySelector('.q-msg').textContent=ok?q.dataset.ok:q.dataset.bad;
 const ex=r.querySelector('.explain-btn');ex.hidden=!(ok&&q.dataset.explain);
 r.querySelector('.retry-btn').hidden=ok;q.querySelector('.q-foot').hidden=true;
 ex.onclick=()=>{const e=q.querySelector('.q-explain');e.textContent=q.dataset.explain;e.hidden=!e.hidden};
 r.querySelector('.retry-btn').onclick=()=>reset(q);}
function reset(q){q.querySelector('.q-result').hidden=true;q.querySelector('.q-foot').hidden=false;q.querySelector('.q-explain').hidden=true;
 q.querySelectorAll('.choice').forEach(c=>c.classList.remove('right','wrong'));
 q.querySelectorAll('input').forEach(i=>{i.checked=false;if(i.type==='text')i.value=''});
 if(q.classList.contains('cc'))clearCC(q);q.querySelector('.submit').disabled=true;}
document.querySelectorAll('.mcq').forEach(q=>{const sub=q.querySelector('.submit');
 q.querySelectorAll('input').forEach(i=>i.onchange=()=>sub.disabled=!q.querySelector('input:checked'));
 sub.onclick=()=>{const want=JSON.parse(q.dataset.correct);const got=[...q.querySelectorAll('input:checked')].map(i=>+i.value).sort();
  const ok=JSON.stringify(want)===JSON.stringify(got);
  q.querySelectorAll('.choice').forEach((c,k)=>{const inp=c.querySelector('input');
   if(inp.checked)c.classList.add(want.includes(k)?'right':'wrong');});
  result(q,ok);}});
function clearCC(q){q.querySelectorAll('.blank').forEach(b=>{b.textContent='';b.classList.remove('filled')});
 q.querySelectorAll('.token').forEach(t=>t.disabled=false);const o=q.querySelector('.cc-output');if(o)o.hidden=true}
document.querySelectorAll('.cc').forEach(q=>{const sub=q.querySelector('.submit');const blanks=[...q.querySelectorAll('.blank')];
 q.querySelectorAll('.token').forEach(t=>t.onclick=()=>{const b=blanks.find(x=>!x.textContent);if(!b)return;
  b.textContent=t.textContent;b.classList.add('filled');sub.disabled=blanks.some(x=>!x.textContent)});
 q.querySelector('.clear-btn').onclick=()=>{clearCC(q);sub.disabled=true};
 sub.onclick=()=>{const want=JSON.parse(q.dataset.answers);const ok=blanks.every((b,k)=>b.textContent===want[k]);
  const o=q.querySelector('.cc-output');if(o&&ok)o.hidden=false;result(q,ok)}});
document.querySelectorAll('.completion').forEach(q=>{const sub=q.querySelector('.submit');const inp=q.querySelector('.answer');
 inp.oninput=()=>sub.disabled=!inp.value.trim();
 sub.onclick=()=>{const rs=JSON.parse(q.dataset.regex);let ok=false;
  for(const r of rs){try{if(new RegExp(r.replace(/^\(\?i\)/,''),'u').test(inp.value)){ok=true}}catch(e){}}
  result(q,ok)}});
document.querySelectorAll('.interactive').forEach(q=>q.querySelectorAll('input').forEach(i=>i.onchange=()=>{
 q.querySelectorAll('.reply').forEach(r=>r.hidden=true);i.closest('.choice').nextElementSibling.hidden=false}));
"""
