#!/usr/bin/env python3
"""Split presentation/script.md into one sheet per speaker.

Each sheet carries only that person's slabs: timing, word count, the English
text, the Chinese cue, the handover line, and the Q&A rows they answer. The
point is that nobody has to hold a four-page document or hunt for their part.

    python3 presentation/split_script.py            # writes HTML to build/script/

HTML only; the PDF step is done by the caller (headless Edge), see README.
"""

from __future__ import annotations

import html as htmlmod
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "presentation" / "script.md"
OUTDIR = ROOT / "build" / "script"

SHORT = {1: "Pan", 2: "Zhang", 3: "Li", 4: "Qi"}
CN = {1: "潘昊东", 2: "张启勋", 3: "李海晟", 4: "戚思浩"}

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: "Segoe UI","Microsoft YaHei",Arial,sans-serif; font-size: 10.5pt;
       line-height: 1.6; color:#1d1d1d; margin:0; }
h1 { font-size: 17pt; color:#1B2B45; margin:0 0 1mm 0; }
.meta { color:#6b6b6b; font-size: 10pt; margin:0 0 5mm 0; border-bottom:2pt solid #2F6DB5;
        padding-bottom:3mm; }
.slab { margin: 0 0 6mm 0; page-break-inside: avoid; }
.slab h2 { font-size: 12pt; color:#2F6DB5; margin:0 0 1.5mm 0; }
.cue { color:#555; font-size:9.5pt; margin:1.5mm 0 0 0; }
.say { background:#f6f8fb; border-left:2.5pt solid #b9c9de; padding:3mm 4mm;
       margin:1.5mm 0; font-size:10.5pt; }
.handover { margin:4mm 0 0 0; font-weight:600; color:#1B2B45; }
table { border-collapse:collapse; width:100%; font-size:9.5pt; margin:2mm 0 0 0; }
th { background:#ecf1f8; text-align:left; border:0.5pt solid #b8c6da; padding:1.5mm 2mm; }
td { border:0.5pt solid #cfd8e6; padding:1.5mm 2mm; vertical-align:top; }
h3 { font-size:11pt; color:#1B2B45; margin:6mm 0 1.5mm 0; border-top:0.6pt solid #d8dee8;
     padding-top:3mm; }
ul { margin:1.5mm 0 0 0; padding-left:5mm; }
li { margin:0 0 1mm 0; }
"""


def esc(t: str) -> str:
    return htmlmod.escape(t, quote=False)


def parse() -> tuple[dict[int, dict], list[tuple[str, str, str]]]:
    text = SRC.read_text(encoding="utf-8")

    # Q&A rows: | question | who | answer |
    qa = []
    for line in text.splitlines():
        m = re.match(r"^\|\s*(.+?)\s*\|\s*(Pan|Zhang|Li|Qi)\s*\|\s*(.+?)\s*\|\s*$", line)
        if m and not m.group(1).startswith(("Question", "---")):
            qa.append(m.groups())

    speakers: dict[int, dict] = {}
    blocks = re.split(r"^## Speaker ", text, flags=re.M)[1:]
    for blk in blocks:
        head, _, rest = blk.partition("\n")
        n = int(head[0])
        title = head[2:].strip()
        slabs = []
        parts = re.split(r"^### Slide ", rest.split("## Timing budget")[0], flags=re.M)[1:]
        for p in parts:
            first, _, body = p.partition("\n")
            say = ""
            m = re.search(r"^> (.*?)(?=\n\*中文)", body, flags=re.M | re.S)
            if m:
                say = " ".join(x.strip("> ") for x in m.group(1).splitlines()).strip()
            cue = ""
            m = re.search(r"^\*中文：(.*?)\*$", body, flags=re.M)
            if m:
                cue = m.group(1).strip()
            hand = ""
            m = re.search(r"^\*\*Handover:\*\*\s*(.+)$", body, flags=re.M)
            if m:
                hand = m.group(1).strip()
            slabs.append({"head": first.strip(), "say": say, "cue": cue, "handover": hand})
        speakers[n] = {"title": title, "slabs": slabs}
    return speakers, qa


def sheet(n: int, sp: dict, qa) -> str:
    words = sum(len(s["say"].split()) for s in sp["slabs"])
    mine = [row for row in qa if row[1] == SHORT[n]]
    out = [f'<h1>Presentation script · {n} of 4</h1>',
           f'<p class="meta">{esc(sp["title"].replace("—", "·"))}<br>'
           f'Your slab: {words} words ≈ {words / 130 * 60:.0f} s at 130 wpm. '
           f'Handover to the next speaker is part of your time.</p>']
    for s in sp["slabs"]:
        out.append('<div class="slab">')
        out.append(f"<h2>{esc(s['head'])}</h2>")
        if s["say"]:
            out.append(f'<p class="say">{esc(s["say"])}</p>')
        if s["cue"]:
            out.append(f'<p class="cue">中文提示：{esc(s["cue"])}</p>')
        if s["handover"]:
            out.append(f'<p class="handover">Handover → {esc(s["handover"])}</p>')
        out.append("</div>")
    if mine:
        out.append("<h3>If these questions come up, you answer</h3>")
        out.append("<table><tr><th style='width:38%'>Question</th><th>Two sentences, then stop</th></tr>")
        for q, _who, a in mine:
            out.append(f"<tr><td>{esc(q)}</td><td>{esc(a)}</td></tr>")
        out.append("</table>")
    out.append("<h3>Before you rehearse</h3><ul>"
               "<li>Read your slab aloud, stopwatch running, no slides. Over 80 s → cut a sentence, "
               "never speed up.</li>"
               "<li>Then read it against the slides and mark where you point; each gesture costs "
               "about a second.</li>"
               "<li>Never say “de-vectorisation”, and never say “we reproduced the paper”.</li></ul>")
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f"<style>{CSS}</style></head><body>{''.join(out)}</body></html>")


def main() -> None:
    speakers, qa = parse()
    OUTDIR.mkdir(parents=True, exist_ok=True)
    for n, sp in sorted(speakers.items()):
        path = OUTDIR / f"script-{n}-{CN[n]}.html"
        path.write_text(sheet(n, sp, qa), encoding="utf-8")
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
