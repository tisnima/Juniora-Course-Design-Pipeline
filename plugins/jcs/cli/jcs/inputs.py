"""The course `inputs/` folder: anything the human hands over (brief, spec, images, video,
audio, documents, code, data). Files are kept verbatim; spec.yaml `inputs:` says what each
one is and how the course uses it."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from . import paths

KINDS = {
    "image": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".heic"},
    "video": {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"},
    "audio": {".mp3", ".wav", ".m4a", ".ogg", ".aac", ".flac", ".opus"},
    "document": {".pdf", ".docx", ".doc", ".pptx", ".ppt", ".odt", ".rtf"},
    "text": {".md", ".txt"},
    "spec": {".yaml", ".yml"},
    "data": {".csv", ".tsv", ".xlsx", ".xls", ".json"},
    "code": {".py", ".js", ".ts", ".html", ".css", ".cpp", ".c", ".h", ".java", ".ipynb", ".sql"},
    "archive": {".zip", ".rar", ".7z"},
}
TIMED = {"video", "audio"}
USES = ("embed", "reference", "ignore")
# kinds the agent cannot look at itself: the human's one-line `about` is all it knows
OPAQUE = {"video", "audio", "archive"}
GUIDE = "README.md"            # the guide inside inputs/, not an input itself
GUIDE_MARK = "<!-- jcs:inputs-guide"   # first line of the guide (survives template edits)
SKIP = {"thumbs.db", "desktop.ini", ".ds_store"}
HEAVY = sorted(KINDS["video"] | KINDS["audio"] | {".zip", ".rar", ".7z", ".psd"})
TEMPLATE_DIR = paths.TEMPLATES / "course-inputs"


def is_guide(path: Path) -> bool:
    """The guide copied from the template, recognised by its marker line (a README the human wrote is an input)."""
    if path.name.lower() != GUIDE.lower():
        return False
    try:
        with path.open(encoding="utf-8", errors="replace") as f:
            return f.readline().startswith(GUIDE_MARK)
    except OSError:
        return False


def classify(path: Path) -> str:
    ext = path.suffix.lower()
    for kind, exts in KINDS.items():
        if ext in exts:
            return kind
    return "other"


def _duration(path: Path) -> int | None:
    """Seconds, via ffprobe when it is installed; otherwise None."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "json", str(path)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=20)
        return round(float(json.loads(r.stdout)["format"]["duration"]))
    except Exception:
        return None


def scan(folder: Path, rel_to: Path | None = None, probe: bool = True) -> list[dict]:
    """Every input file under `folder` (recursive), skipping the guide and hidden files."""
    rel_to = rel_to or folder
    out = []
    if not folder.is_dir():
        return out
    for p in sorted(folder.rglob("*")):
        if not p.is_file() or p.name.lower() in SKIP or is_guide(p) or any(
                part.startswith(".") for part in p.relative_to(folder).parts):
            continue
        kind = classify(p)
        item = {"file": p.relative_to(rel_to).as_posix(), "kind": kind,
                "size_kb": round(p.stat().st_size / 1024)}
        if probe and kind in TIMED:
            item["duration_sec"] = _duration(p)
        out.append(item)
    return out


def init_dir(folder: Path) -> list[Path]:
    """Create an inputs folder with the guide and the brief template; never overwrites."""
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    for src, name in ((TEMPLATE_DIR / GUIDE, GUIDE), (paths.TEMPLATES / "brief.md", "brief.md")):
        dst = folder / name
        if not dst.exists():
            shutil.copyfile(src, dst)
            made.append(dst)
    return made


def import_into(src: Path, ws: Path) -> list[str]:
    """Copy a file or a whole folder into <ws>/inputs/ verbatim. Never overwrites a file."""
    dst_root = ws / "inputs"
    dst_root.mkdir(exist_ok=True)
    copied = []
    files = [src] if src.is_file() else [p for p in sorted(src.rglob("*")) if p.is_file()]
    for p in files:
        rel = Path(p.name) if src.is_file() else p.relative_to(src)
        if rel.name.lower() in SKIP or is_guide(p):
            continue
        if rel.as_posix().lower() == GUIDE.lower():      # the human's own README: keep it beside the guide
            rel = Path("README-yours.md")
        dst = dst_root / rel
        if dst.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)
        copied.append(dst.relative_to(ws).as_posix())
    return copied


def gitignore_lines() -> list[str]:
    """Heavy binaries in inputs/ stay out of the workspace git (they are kept on disk)."""
    return [f"inputs/**/*{ext}" for ext in HEAVY]


def format_table(items: list[dict]) -> str:
    if not items:
        return "inputs/: empty"
    lines = [f"{len(items)} file(s) in inputs/:"]
    for it in items:
        extra = f", {it['duration_sec']} s" if it.get("duration_sec") else ""
        lines.append(f"  {it['kind']:8} {it['file']}  ({it['size_kb']} KB{extra})")
    return "\n".join(lines)
