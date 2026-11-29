#!/usr/bin/env python3
"""Draw slide-sized figures that stay readable on a projector.

The report figures are sized for paper: 920x470 pt with 10 pt labels. Scaled to
a slide and thrown on a wall, that is unreadable, and the -O figure plotted all
five workloads, so b1 at ~10x squashed the other four into slivers.

This script reads the same CSVs and draws for the screen instead:
    results/figures/slide-optlevel.png   b2..b5 x -O0..-O3, grouped bars
    results/figures/slide-runtime.png    five workloads, ASan vs writes-only

    python3 presentation/make_slide_figures.py
"""

from __future__ import annotations

import csv
import glob
import statistics
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "figures"

W, H = 1760, 800
NAVY = (0x1B, 0x2B, 0x45)
INK = (0x25, 0x25, 0x25)
GREY = (0x70, 0x70, 0x70)
GRID = (0xE2, 0xE2, 0xE2)
LEVELS = ["O0", "O1", "O2", "O3"]
# light -> dark, so -O0 reads as "cheapest" without a separate legend lookup
SHADE = {"O0": (0xBD, 0xD3, 0xEE), "O1": (0x84, 0xAE, 0xDC),
         "O2": (0x4A, 0x82, 0xC4), "O3": (0x1F, 0x4E, 0x8C)}

FONTS = ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
FONTS_R = ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for path in (FONTS if bold else FONTS_R):
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def means() -> dict[tuple[str, str, str], float]:
    acc: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for path in sorted(glob.glob(str(ROOT / "results" / "ext" / "opt-*.csv"))):
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                acc[(row["bench"], row["level"], row["mode"])].append(float(row["wall_s"]))
    return {k: statistics.mean(v) for k, v in acc.items()}


def axis(d: ImageDraw.ImageDraw, box, vmax: float, step: float, unit: str):
    x0, y0, x1, y1 = box
    v = 0.0
    while v <= vmax + 1e-9:
        y = y1 - (v / vmax) * (y1 - y0)
        d.line([(x0, y), (x1, y)], fill=GRID if v else INK, width=2 if not v else 1)
        d.text((x0 - 16, y), f"{v:g}", font=font(24), fill=GREY, anchor="rm")
        v += step
    d.line([(x0, y0), (x0, y1)], fill=INK, width=2)
    d.text(((x0 + x1) / 2, y1 + 54), unit, font=font(26), fill=INK, anchor="mm")


def optlevel(m: dict[tuple[str, str, str], float]) -> Path:
    benches = ["b2_pointer", "b3_int", "b4_float", "b5_string"]
    ratios = {(b, lv): m[(b, lv, "asan")] / m[(b, lv, "base")]
              for b in benches for lv in LEVELS}

    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 150, 120, W - 60, H - 170
    vmax = 3.2
    axis(d, (x0, y0, x1, y1), vmax, 0.5, "slowdown (x baseline at the same level)")

    # reference: the paper's -O2 average, so the reader can see who beats it
    yref = y1 - (1.73 / vmax) * (y1 - y0)
    for x in range(int(x0), int(x1), 18):
        d.line([(x, yref), (x + 9, yref)], fill=(0x99, 0x99, 0x99), width=2)
    d.text((x1 - 8, yref - 14), "paper 1.73x", font=font(22), fill=GREY, anchor="rs")

    group = (x1 - x0) / len(benches)
    barw = group * 0.16
    for gi, b in enumerate(benches):
        cx = x0 + group * (gi + 0.5)
        d.text((cx, y1 + 26), b, font=font(26), fill=INK, anchor="mm")
        for li, lv in enumerate(LEVELS):
            v = ratios[(b, lv)]
            left = cx - (len(LEVELS) * barw) / 2 + li * barw
            top = y1 - (v / vmax) * (y1 - y0)
            d.rectangle([left + 2, top, left + barw - 2, y1], fill=SHADE[lv])
            d.text((left + barw / 2, top - 10), f"{v:.2f}", font=font(22, bold=True),
                   fill=NAVY, anchor="mb")

    # legend
    lx = x0 + 10
    for lv in LEVELS:
        d.rectangle([lx, y0 - 74, lx + 26, y0 - 48], fill=SHADE[lv])
        d.text((lx + 34, y0 - 61), f"-{lv}", font=font(24), fill=INK, anchor="lm")
        lx += 120
    d.text((x1, y0 - 61), "b1_allocs omitted: 9-12x would flatten the rest",
           font=font(22), fill=GREY, anchor="rm")

    path = OUT / "slide-optlevel.png"
    img.save(path)
    return path


def runtime(m: dict[tuple[str, str, str], float]) -> Path:
    """Reuse the committed summary so slide 5 and the report cannot disagree."""
    rows = list(csv.DictReader(open(ROOT / "results" / "summary.csv", encoding="utf-8")))
    benches = [r["bench"] for r in rows]
    asan = [float(r["slowdown"]) for r in rows]
    wo = [float(r["slowdown_write_only"]) for r in rows]

    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 150, 120, W - 60, H - 170
    vmax = 11.0
    axis(d, (x0, y0, x1, y1), vmax, 2.0, "slowdown (x clang -O2 baseline)")

    yref = y1 - (1.73 / vmax) * (y1 - y0)
    for x in range(int(x0), int(x1), 18):
        d.line([(x, yref), (x + 9, yref)], fill=(0x99, 0x99, 0x99), width=2)
    d.text((x1 - 8, yref - 14), "paper 1.73x", font=font(22), fill=GREY, anchor="rs")

    group = (x1 - x0) / len(benches)
    barw = group * 0.24
    for gi, b in enumerate(benches):
        cx = x0 + group * (gi + 0.5)
        d.text((cx, y1 + 26), b, font=font(26), fill=INK, anchor="mm")
        for k, (vals, colour) in enumerate([(asan, (0x2F, 0x6D, 0xB5)),
                                            (wo, (0xD9, 0x82, 0x2B))]):
            v = vals[gi]
            left = cx - barw + k * barw
            top = y1 - (v / vmax) * (y1 - y0)
            d.rectangle([left + 2, top, left + barw - 2, y1], fill=colour)
            d.text((left + barw / 2, top - 10), f"{v:.2f}", font=font(22, bold=True),
                   fill=NAVY, anchor="mb")

    lx = x0 + 10
    for colour, label in [((0x2F, 0x6D, 0xB5), "all accesses"),
                          ((0xD9, 0x82, 0x2B), "writes only")]:
        d.rectangle([lx, y0 - 74, lx + 26, y0 - 48], fill=colour)
        d.text((lx + 34, y0 - 61), label, font=font(24), fill=INK, anchor="lm")
        lx += 230

    path = OUT / "slide-runtime.png"
    img.save(path)
    return path


if __name__ == "__main__":
    m = means()
    for p in (optlevel(m), runtime(m)):
        print("wrote", p.relative_to(ROOT))
