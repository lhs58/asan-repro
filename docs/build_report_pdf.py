#!/usr/bin/env python3
"""Render docs/report.md to docs/report.pdf.

Markdown -> HTML with print CSS -> headless Edge -> PDF. The report's figures are
SVG files next to the source, so the image paths are rewritten to absolute
file:// URLs before printing; otherwise they do not resolve from the build
directory.

    python3 docs/build_report_pdf.py
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "report.md"
BUILD = ROOT / "build" / "report"
OUT = ROOT / "docs" / "report.pdf"
EDGE = pathlib.Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

CSS = """
@page { size: A4; margin: 17mm 16mm 16mm 16mm; }
body {
  font-family: "Segoe UI", "Microsoft YaHei", Arial, sans-serif;
  font-size: 10.2pt; line-height: 1.58; color: #1c1c1c; margin: 0;
}
h1 { font-size: 18pt; color: #12305C; margin: 0 0 1.5mm 0; }
h2 { font-size: 13pt; color: #12305C; margin: 7mm 0 2mm 0; padding-bottom: 1.2mm;
     border-bottom: 0.8pt solid #cfd8e6; page-break-after: avoid; }
h3 { font-size: 11pt; color: #2F6DB5; margin: 4.5mm 0 1.5mm 0; page-break-after: avoid; }
p { margin: 0 0 2.4mm 0; text-align: justify; }
ul, ol { margin: 0 0 2.4mm 0; padding-left: 6mm; }
li { margin: 0 0 1.2mm 0; }
strong { color: #0d2a52; }
em { color: #444; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: 8.8pt;
       background: #f2f4f7; padding: 0 0.7mm; border-radius: 0.8mm; }
pre { background: #f6f8fb; border: 0.5pt solid #dde3ec; border-radius: 1.2mm;
      padding: 2.5mm 3mm; margin: 2mm 0 3mm 0; font-size: 8.4pt; line-height: 1.45;
      white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; padding: 0; font-size: 8.4pt; }
blockquote { margin: 2mm 0; padding: 2mm 3mm; background: #fff8e6;
             border-left: 2.5pt solid #d9a021; font-size: 9.6pt; }
table { border-collapse: collapse; width: 100%; margin: 1.5mm 0 4mm 0;
        font-size: 8.6pt; page-break-inside: avoid; }
th { background: #ecf1f8; text-align: left; border: 0.5pt solid #b8c6da;
     padding: 1.3mm 1.8mm; }
td { border: 0.5pt solid #cfd8e6; padding: 1.2mm 1.8mm; vertical-align: top; }
tr:nth-child(even) td { background: #fafbfd; }
img { max-width: 100%; display: block; margin: 3mm auto 1mm auto; page-break-inside: avoid; }
p > em:only-child { display: block; text-align: center; font-size: 9pt; color: #555;
                    margin: 0 0 4mm 0; }
hr { border: none; border-top: 0.6pt solid #d8dee8; margin: 5mm 0; }
"""


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    body = markdown.markdown(
        src,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
        output_format="html5",
    )

    # ../results/figures/x.svg -> file:///C:/Users/ASUS/asan-repro/results/figures/x.svg
    # (use the ASCII junction path so the URL has no escaped characters)
    ascii_root = pathlib.Path(r"C:\Users\ASUS\asan-repro")

    def fix(match: re.Match) -> str:
        rel = match.group(1)
        target = (ROOT / "docs" / rel).resolve()
        try:
            ascii_target = ascii_root / target.relative_to(ROOT)
        except ValueError:
            ascii_target = target
        return f'src="file:///{ascii_target.as_posix()}"'

    body = re.sub(r'src="([^"]+)"', fix, body)

    html = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        "<title>Reproducing AddressSanitizer</title>"
        f"<style>{CSS}</style></head><body>{body}</body></html>"
    )
    BUILD.mkdir(parents=True, exist_ok=True)
    page = BUILD / "report.html"
    page.write_text(html, encoding="utf-8")

    if not EDGE.is_file():
        sys.exit(f"Edge not found at {EDGE}")
    if OUT.exists():
        OUT.unlink()

    subprocess.run(
        [str(EDGE), "--headless=new", "--disable-gpu", "--no-sandbox",
         "--no-pdf-header-footer", "--virtual-time-budget=8000",
         f"--print-to-pdf={OUT}", f"file:///{page.as_posix()}"],
        check=False, capture_output=True,
    )

    if not OUT.is_file():
        sys.exit("no PDF produced")
    kb = OUT.stat().st_size / 1024
    print(f"wrote {OUT.relative_to(ROOT)}  ({kb:.0f} KB)")


if __name__ == "__main__":
    main()
