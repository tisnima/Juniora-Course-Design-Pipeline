"""`jcs wp build|measure`: Juniora web previews from JSON specs.

Spec (web-previews/_specs/<name>.json or anywhere):
    {"template": "tap", "name": "c01-l02-robot", "title": "…", "data": {...}}
Output: web-previews/<name>/index.html (single self-contained file) + web-previews/<name>.zip

Ported from english-in-technology/tools/wp/build.py. Differences: J-Kit tokens.css is
injected, no external fonts, and audio (edge-tts) is optional.
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import math
import zipfile
from pathlib import Path

from . import paths
from .design import TOKENS_CSS

KIT = paths.PLUGIN_ROOT / "web-preview-kit"
VIEWPORTS = {  # name: (width, height); from the Courses Figma Web Preview frame + J-Kit breakpoint
    "inline-desktop": (580, 240),
    "inline-mobile": (330, 240),
    "full-mobile": (360, 772),
}


def _collect(node, clips):
    if isinstance(node, dict):
        if node.get("split_words"):
            node["words"] = [{"say": w.strip(".,!?")} for w in node["say"].split()]
        if "say" in node:
            key = clips.setdefault((node["say"], node.get("voice")), {"key": f"a{len(clips)}", "slow": False})
            key["slow"] |= bool(node.get("slow"))
            node["audio"] = key["key"]
        for v in node.values():
            _collect(v, clips)
    elif isinstance(node, list):
        for v in node:
            _collect(v, clips)


def _tts(clips, voice, cache: Path) -> dict:
    import edge_tts  # optional dependency

    async def one(text, v, rate):
        cache.mkdir(parents=True, exist_ok=True)
        f = cache / (hashlib.sha1(f"{v}|{rate}|{text}".encode()).hexdigest() + ".mp3")
        if not f.exists():
            audio = bytearray()
            async for chunk in edge_tts.Communicate(text, v, rate=rate).stream():
                if chunk["type"] == "audio":
                    audio += chunk["data"]
            f.write_bytes(audio)
        return f.read_bytes()

    async def run():
        jobs, keys = [], []
        for (text, v), c in clips.items():
            jobs.append(one(text, v or voice, "-5%"))
            keys.append(c["key"])
            if c["slow"]:
                jobs.append(one(text, v or voice, "-40%"))
                keys.append(c["key"] + "_s")
        mp3s = await asyncio.gather(*jobs)
        return {k: "data:audio/mpeg;base64," + base64.b64encode(m).decode() for k, m in zip(keys, mp3s)}
    return asyncio.run(run())


def build(spec_path: Path, ws: Path) -> tuple[Path, list[str]]:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    notes: list[str] = []
    template = KIT / "templates" / f"{spec['template']}.html"
    if not template.exists():
        raise ValueError(f"unknown template {spec['template']!r}; see web-preview-kit/templates/")
    data = spec["data"]
    clips: dict = {}
    _collect(data, clips)
    data["audio"] = {}
    if clips:
        try:
            data["audio"] = _tts(clips, spec.get("voice", "fa-IR-DilaraNeural"), ws / ".jcs" / "cache" / "tts")
        except ImportError:
            notes.append(f"{len(clips)} 'say' clip(s) but edge-tts is not installed: page built WITHOUT audio "
                         "(pip install edge-tts)")
    narrator_svg = (paths.ASSETS / "characters" / "hoosha.svg").read_text(encoding="utf-8")
    head = ("const DATA = " + json.dumps(data, ensure_ascii=False) + ";\n"
            "const BOT_SVG = " + json.dumps(narrator_svg) + ";\n")
    css = TOKENS_CSS.read_text(encoding="utf-8") + "\n" + (KIT / "base.css").read_text(encoding="utf-8")
    html = (template.read_text(encoding="utf-8")
            .replace("/*__BASE_CSS__*/", css)
            .replace("/*__BASE_JS__*/", head + (KIT / "base.js").read_text(encoding="utf-8"))
            .replace("__TITLE__", spec.get("title", "Juniora")))
    out_dir = ws / "web-previews" / spec["name"]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html, encoding="utf-8", newline="\n")
    with zipfile.ZipFile(out_dir.with_suffix(".zip"), "w", zipfile.ZIP_DEFLATED) as z:
        z.write(out_dir / "index.html", "index.html")
    return out_dir / "index.html", notes


PROBE = """() => ({
  h: Math.ceil(Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)),
  overflowX: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
})"""


def measure(files: list[Path]) -> list[dict] | None:
    """Height per viewport + horizontal overflow. None if Playwright is not installed."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    rows = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="msedge")
        except Exception:  # noqa: BLE001 - fall back to the bundled chromium
            browser = p.chromium.launch()
        for f in files:
            row = {"file": f.as_posix()}
            for name, (w, h) in VIEWPORTS.items():
                page = browser.new_page(viewport={"width": w, "height": h})
                page.goto(f.resolve().as_uri())
                page.wait_for_timeout(250)
                start = page.query_selector(".btn.wide")
                r1 = page.evaluate(PROBE)
                if start and start.is_visible() and start.is_enabled():
                    start.click()
                    page.wait_for_timeout(250)
                r2 = page.evaluate(PROBE)
                row[name] = {"height": max(r1["h"], r2["h"]), "overflow_x": r1["overflowX"] or r2["overflowX"]}
                page.close()
            row["suggested_iframe_height"] = int(math.ceil(row["inline-mobile"]["height"] / 10) * 10)
            rows.append(row)
        browser.close()
    return rows
