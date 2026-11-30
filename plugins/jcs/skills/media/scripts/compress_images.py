"""Resize and compress PNG/JPG images to web-ready JPGs with ffmpeg (cross-platform port of
compress-images-to-jpg.ps1 from Code-plus-starter).

    python compress_images.py <input_dir> [--out <dir>] [--max-width 1280] [--target-kb 200]
                              [--start-q 4] [--min-width 640] [--overwrite]

Raises the JPEG quantizer step by step; if quality alone is not enough, reduces width in
steps down to --min-width. Originals are never changed. Needs ffmpeg on PATH.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def encode(src: Path, dst: Path, width: int, q: int) -> int:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-vf", f"scale='min({width},iw)':-2", "-q:v", str(q), str(dst)], check=True)
    return dst.stat().st_size


def compress(src: Path, dst: Path, max_w: int, target_kb: int, start_q: int, min_w: int) -> tuple[int, int, bool]:
    width = max_w
    while True:
        for q in range(start_q, 32):
            size = encode(src, dst, width, q)
            if size <= target_kb * 1024:
                return width, size // 1024, True
        if width <= min_w:
            return width, size // 1024, False
        width = max(min_w, int(width * 0.85))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input_dir")
    ap.add_argument("--out")
    ap.add_argument("--max-width", type=int, default=1280)
    ap.add_argument("--target-kb", type=int, default=200)
    ap.add_argument("--start-q", type=int, default=4)
    ap.add_argument("--min-width", type=int, default=640)
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args(argv)
    if shutil.which("ffmpeg") is None:
        print("ffmpeg is not on PATH; install it (winget install ffmpeg / brew install ffmpeg). Stopping.")
        return 2
    src_dir = Path(a.input_dir)
    out = Path(a.out) if a.out else src_dir / "jpg"
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for src in sorted([*src_dir.glob("*.png"), *src_dir.glob("*.jpg"), *src_dir.glob("*.jpeg")]):
        dst = out / (src.stem + ".jpg")
        if dst.exists() and not a.overwrite:
            print(f"skip   {dst.name} (exists)")
            continue
        w, kb, ok = compress(src, dst, a.max_width, a.target_kb, a.start_q, a.min_width)
        failed += not ok
        print(f"{'ok  ' if ok else 'OVER'}   {dst.name:<40} {w:>5}px {kb:>5} KB")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
