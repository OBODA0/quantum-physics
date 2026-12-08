#!/usr/bin/env python3
"""Rebuild `synthesis/synthesis-day-plan.pdf` from its markdown source.

The PDF that shipped with the day plan was produced by WeasyPrint and committed without the
generator; this script is that generator, so the next edit does not need one. It also means the
reviewer can check that a PDF is fresh rather than stale: the build prints the page count.

    python3 project-carbon-dots/tools/build_day_plan.py            # rebuild the PDF
    python3 project-carbon-dots/tools/build_day_plan.py --check    # fail if the PDF is stale

Requires: the `markdown` package, the `weasyprint` executable and `pdfinfo` (poppler). The staleness
check is content-based, not mtime-based: the build stamps the markdown's sha256 into the PDF's Subject
metadata, and --check compares that stamp with the markdown on disk. mtimes are useless here - a fresh
checkout gives every file the same timestamp, so an mtime check passes vacuously.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1] / "synthesis"
MD = ROOT / "synthesis-day-plan.md"
PDF = ROOT / "synthesis-day-plan.pdf"

CSS = """
@page { size: A4; margin: 18mm 16mm 16mm 16mm;
        @bottom-center { content: counter(page) " / " counter(pages);
                         font: 8pt "DejaVu Sans", sans-serif; color: #666; } }
body { font: 10pt/1.35 "DejaVu Serif", serif; color: #111; hyphens: auto; }
h1 { font-size: 17pt; margin: 0 0 2mm 0; line-height: 1.15; }
h2 { font-size: 12.5pt; margin: 6mm 0 2mm 0; border-bottom: 0.4pt solid #bbb; padding-bottom: 1mm; }
h3 { font-size: 10.5pt; margin: 4mm 0 1.5mm 0; }
p, li { margin: 0 0 1.6mm 0; }
table { border-collapse: collapse; width: 100%; font-size: 8.4pt; margin: 2mm 0 3mm 0;
        page-break-inside: avoid; }
th, td { border: 0.4pt solid #999; padding: 1.1mm 1.4mm; vertical-align: top; text-align: left; }
th { background: #eee; }
code { font: 8.6pt "DejaVu Sans Mono", monospace; }
blockquote { margin: 2mm 0 2mm 4mm; padding-left: 3mm; border-left: 1.2pt solid #bbb; color: #333; }
"""


def to_html(md_text: str, stamp: str) -> str:
    import markdown  # requires the `markdown` package: pip install markdown

    body = markdown.markdown(
        md_text,
        extensions=["tables", "sane_lists", "fenced_code", "attr_list"],
    )
    return ("<!doctype html><meta charset='utf-8'>"
            f"<meta name='description' content='md-sha256={stamp}'>"
            f"<style>{CSS}</style>{body}")


def md_sha() -> str:
    """sha256 of the markdown, the value stamped into the PDF and compared by --check."""
    return hashlib.sha256(MD.read_bytes()).hexdigest()


def stamped_sha() -> str:
    """Read the md sha256 back out of the PDF's Subject metadata; empty when absent."""
    proc = subprocess.run(["pdfinfo", str(PDF)], capture_output=True, text=True)
    for line in proc.stdout.splitlines():
        if line.startswith("Subject:"):
            value = line.split(":", 1)[1].strip()
            if value.startswith("md-sha256="):
                return value.split("=", 1)[1]
    return ""


def build() -> int:
    html = to_html(MD.read_text(encoding="utf-8"), md_sha())
    with tempfile.TemporaryDirectory() as tmp:
        html_path = pathlib.Path(tmp) / "day-plan.html"
        html_path.write_text(html, encoding="utf-8")
        proc = subprocess.run(["weasyprint", str(html_path), str(PDF)],
                              capture_output=True, text=True)
        if proc.returncode != 0:
            print("weasyprint failed:", proc.stderr.strip()[:400], file=sys.stderr)
            return 1
    pages = subprocess.run(["pdfinfo", str(PDF)], capture_output=True, text=True)
    for line in pages.stdout.splitlines():
        if line.startswith("Pages:"):
            print(f"built {PDF.name}: {line.split(':', 1)[1].strip()} pages")
            break
    else:
        print(f"built {PDF.name} ({PDF.stat().st_size} bytes)")
    return 0


def check() -> int:
    """Fail when the committed PDF was not built from the markdown now on disk.

    Content, not mtime: the sha256 of the markdown is stamped into the PDF at build time and compared
    here, so the answer survives a fresh checkout, a rebase or a touch.
    """
    if not PDF.exists():
        print("stale: the PDF does not exist")
        return 1
    want, have = md_sha(), stamped_sha()
    if not have:
        print("stale: the PDF carries no md-sha256 stamp (rebuild it)")
        return 1
    if have != want:
        print(f"stale: PDF was built from md sha256 {have[:16]}, the markdown is now {want[:16]}")
        return 1
    print(f"fresh: pdf {PDF.stat().st_size} bytes, md {len(MD.read_text(encoding='utf-8'))} chars, "
          f"md sha256 {want[:16]} stamped in the PDF")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report staleness instead of rebuilding")
    args = ap.parse_args()
    return check() if args.check else build()


if __name__ == "__main__":
    raise SystemExit(main())
