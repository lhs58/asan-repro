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
    # 第五组：四个负载按级别的平均，这样底部那行数字在图上也有对应的柱子
    for lv in LEVELS:
        ratios[("mean", lv)] = sum(ratios[(b, lv)] for b in benches) / len(benches)
    groups = benches + ["mean"]

    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 150, 120, W - 60, H - 170
    vmax = 3.2
    axis(d, (x0, y0, x1, y1), vmax, 0.5, "slowdown (x baseline at the same level)")

    # reference: the paper's -O2 average, so the reader can see who beats it
    yref = y1 - (1.73 / vmax) * (y1 - y0)
    for x in range(int(x0), int(x1), 18):
        d.line([(x, yref), (x + 9, yref)], fill=(0x99, 0x99, 0x99), width=2)
    # 标签放在 b5 组上方（那里是空的），避开最右侧的 mean 柱
    d.text((x1 - (x1 - x0) / len(groups) - 6, yref - 16), "paper 1.73x",
           font=font(22), fill=GREY, anchor="rs")

    group = (x1 - x0) / len(groups)
    barw = group * 0.18
    for gi, b in enumerate(groups):
        cx = x0 + group * (gi + 0.5)
        label = "mean" if b == "mean" else b
        d.text((cx, y1 + 26), label, font=font(26, bold=(b == "mean")), fill=INK, anchor="mm")
        for li, lv in enumerate(LEVELS):
            v = ratios[(b, lv)]
            left = cx - (len(LEVELS) * barw) / 2 + li * barw
            top = y1 - (v / vmax) * (y1 - y0)
            d.rectangle([left + 2, top, left + barw - 2, y1], fill=SHADE[lv])
            d.text((left + barw / 2, top - 10), f"{v:.2f}", font=font(19, bold=True),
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
        label = "mean" if b == "mean" else b
        d.text((cx, y1 + 26), label, font=font(26, bold=(b == "mean")), fill=INK, anchor="mm")
        for k, (vals, colour) in enumerate([(asan, (0x2F, 0x6D, 0xB5)),
                                            (wo, (0xD9, 0x82, 0x2B))]):
            v = vals[gi]
            left = cx - barw + k * barw
            top = y1 - (v / vmax) * (y1 - y0)
            d.rectangle([left + 2, top, left + barw - 2, y1], fill=colour)
            d.text((left + barw / 2, top - 10), f"{v:.2f}", font=font(19, bold=True),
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




def memory() -> Path:
    """Slide-sized chart for the C2 claim: peak-RSS increase per workload."""
    rows = list(csv.DictReader(open(ROOT / "results" / "summary.csv", encoding="utf-8")))
    benches = [r["bench"] for r in rows]
    vals = [float(r["rss_increase"]) for r in rows]
    mean = sum(vals) / len(vals)

    W2, H2 = 900, 780
    img = Image.new("RGB", (W2, H2), "white")
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 120, 80, W2 - 40, H2 - 120
    vmax = 4.0
    axis(d, (x0, y0, x1, y1), vmax, 1.0, "peak RSS (x baseline)")

    # 均值线与论文线
    for val, label, colour in ((mean, f"our mean {mean:.2f}x", (0x1F, 0x4E, 0x8C)),
                               (3.37, "paper 3.37x (VmPeak)", (0x99, 0x99, 0x99))):
        y = y1 - (val / vmax) * (y1 - y0)
        for x in range(int(x0), int(x1), 16):
            d.line([(x, y), (x + 8, y)], fill=colour, width=2)
        d.text((x1 - 6, y - 12), label, font=font(19), fill=colour, anchor="rs")

    group = (x1 - x0) / len(benches)
    barw = group * 0.5
    for i, b in enumerate(benches):
        cx = x0 + group * (i + 0.5)
        v = vals[i]
        top = y1 - (v / vmax) * (y1 - y0)
        d.rectangle([cx - barw / 2, top, cx + barw / 2, y1], fill=(0x2F, 0x6D, 0xB5))
        d.text((cx, top - 10), f"{v:.2f}", font=font(21, bold=True), fill=NAVY, anchor="mb")
        d.text((cx, y1 + 24), b.replace("_allocs", "").replace("_pointer", "")
               .replace("_int", "").replace("_float", "").replace("_string", ""),
               font=font(22), fill=INK, anchor="mm")

    path = OUT / "slide-memory.png"
    img.save(path)
    return path


if __name__ == "__main__":
    m = means()
    for p in (optlevel(m), runtime(m), memory()):
        print("wrote", p.relative_to(ROOT))
