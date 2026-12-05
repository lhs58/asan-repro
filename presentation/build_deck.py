#!/usr/bin/env python3
"""Build the 8-slide deck.

Deliberately plain: one title per slide, two or three lines of body, page number
bottom right. No repeated kicker, no repeating footer, no three-card grids, no
closing aphorism. Figures carry slide 5 and 6; the words stay out of their way.

The sentence the speaker actually says lives in the speaker notes.

    python3 presentation/build_deck.py

Output   presentation/slides-slim.pptx
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "presentation" / "slides-slim.pptx"
FIG = ROOT / "results" / "figures"

NAVY = RGBColor(0x1B, 0x2B, 0x45)
BLUE = RGBColor(0x2F, 0x6D, 0xB5)
INK = RGBColor(0x25, 0x25, 0x25)
GREY = RGBColor(0x70, 0x70, 0x70)
FONT = "Calibri"

W, H = Inches(13.333), Inches(7.5)
LEFT = 0.95          # text starts here, wider than the default template margin


def block(slide, x, y, w, h, text, size=20, colour=INK, bold=False,
          space=10, line=1.3, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for attr in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, attr, 0)
    items = [text] if isinstance(text, str) else text
    for i, t in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        p.line_spacing = line
        run = p.add_run()
        run.text = t
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = colour
        run.font.name = FONT
    return box


def page(slide, n):
    block(slide, 12.0, 6.95, 0.8, 0.3, f"{n} / 8", size=10.5, colour=GREY,
          align=PP_ALIGN.RIGHT)


def new(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def note(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def picture(slide, name, x, y, w):
    path = FIG / name
    if path.is_file():
        slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))
        return True
    return False


prs = Presentation()
prs.slide_width, prs.slide_height = W, H

# ------------------------------------------------------------------ 1 title
s = new(prs)
block(s, LEFT, 1.85, 11.4, 1.1, "Reproducing AddressSanitizer", size=44,
      colour=NAVY, bold=True)
block(s, LEFT, 3.00, 11.4, 1.0,
      ["A Fast Address Sanity Checker, USENIX ATC 2012",
       "Five workloads, 270 runs. Does the 73 % figure still hold on a 2024 machine?"],
      size=19, colour=INK, space=8)
block(s, LEFT, 5.55, 11.4, 1.0,
      ["Pan Haodong, Zhang Qixun, Li Haisheng, Qi Sihao",
       "1240010383, 1240006904, 1240009615, 1240012742",
       "github.com/lhs58/asan-repro"],
      size=13, colour=GREY, space=4)
page(s, 1)
note(s, "I'm Pan Haodong. This is our replication of AddressSanitizer from ATC "
        "2012. We kept the question small: the paper says the tool costs 73 "
        "percent on average, and we wanted to know whether that still holds on a "
        "machine from 2024. Five workloads, 270 runs, four of us.")

# ------------------------------------------------------------- 2 claims
s = new(prs)
block(s, LEFT, 0.95, 11.4, 0.7, "What the paper claims", size=32, colour=NAVY, bold=True)
block(s, LEFT, 2.05, 11.4, 2.9,
      ["1.73×  average slowdown, Fig. 2",
       "3.37×  memory overhead, Table 1",
       "1.26×  with only writes instrumented, §4"],
      size=25, colour=INK, space=16)
block(s, LEFT, 5.05, 11.0, 1.2,
      "We did not attempt the 300 Chromium bugs, or the Valgrind and Dr. Memory "
      "comparison the authors quote from someone else.",
      size=16, colour=GREY, line=1.35)
page(s, 2)
note(s, "Three numbers, each tied to a figure or a table. 1.73 times on SPEC, "
        "3.37 times the memory, and 1.26 when reads are left alone. We left two "
        "things out on purpose: the bug count from Chromium, which needs their "
        "codebase and ten months, and the Valgrind comparison, which they took "
        "from another paper instead of measuring.")

# ----------------------------------------------------------- 3 approach
s = new(prs)
block(s, LEFT, 0.95, 11.4, 0.7, "What we rebuilt, and what we didn't",
      size=32, colour=NAVY, bold=True)
block(s, LEFT, 2.00, 5.5, 3.2,
      ["we used clang-14 as shipped on Ubuntu 22.04 under WSL2, no patches",
       "five C workloads of our own, chosen for the access patterns the paper names",
       "one source, three builds: plain, instrumented, writes only"],
      size=17, colour=INK, space=14)
block(s, 7.15, 2.00, 5.2, 3.2,
      ["LLVM 3.1 from 2012: not buildable on a current distro",
       "SPEC CPU2006: licensed and retired",
       "their Z600 workstation, so absolute times cannot match"],
      size=17, colour=GREY, space=14)
block(s, LEFT, 5.75, 11.2, 0.9,
      "One thing we did not have to give up: the checksums match across all three "
      "builds, so the instrumented binaries compute the same answer.",
      size=16, colour=NAVY, line=1.35)
page(s, 3)
note(s, "Left: what we held fixed. Right: what we could not. The compiler is the big "
        "one, because 2012 LLVM does not build on a modern distribution, so the "
        "tool itself changed under us. SPEC is retired, so we wrote five small "
        "programs for the same patterns. And the checksums agree: the checks did "
        "not change the answers.")

# ------------------------------------------------------------- 4 the crash
s = new(prs)
block(s, LEFT, 0.95, 11.4, 0.7, "A silent crash we had to fix first",
      size=32, colour=NAVY, bold=True)
block(s, LEFT, 1.95, 11.2, 1.1, "11 of 40", size=40, colour=BLUE, bold=True)
block(s, LEFT, 2.95, 11.2, 1.5,
      "instrumented runs died with no output at all. Not a detected bug: a "
      "SIGSEGV inside the runtime, because address randomisation lands on the "
      "shadow mapping.",
      size=18, colour=INK, line=1.35)
block(s, LEFT, 4.55, 11.2, 1.0,
      "Every run now goes through setarch -R. None have crashed since.",
      size=18, colour=INK, line=1.35)
block(s, LEFT, 5.65, 11.2, 1.2,
      "After that: 18 runs per point over four sessions, and less drift between "
      "sessions than inside one.",
      size=16, colour=GREY, line=1.35)
page(s, 4)
note(s, "This cost us an evening. Eleven runs out of forty disappeared, no message, "
        "nothing. It looks exactly like a bug we failed to catch. It wasn't: the "
        "kernel hands out randomised addresses and one lands on the shadow memory. "
        "setarch -R fixed it; forty out of forty since. Then 18 samples per point, "
        "across four evenings.")

# -------------------------------------------------------------- 5 runtime
s = new(prs)
block(s, LEFT, 0.95, 11.4, 0.7, "Runtime overhead", size=32, colour=NAVY, bold=True)
block(s, LEFT, 1.62, 11.4, 0.6,
      "3.32× across five; 1.55× across the other four — b1 excluded",
      size=18, colour=INK)
picture(s, "slide-runtime.png", LEFT, 2.30, 9.4)
block(s, 10.60, 2.55, 2.1, 2.2,
      ["paper 1.73×", "writes only 1.12×", "paper 1.26×",
       "read-check share 1.38, paper 1.37"],
      size=13, colour=GREY, space=6)
page(s, 5)
note(s, "Runtime overhead. All five workloads: 3.32. That looks like failure. "
        "It isn't: b1 only allocates, so its cost is not diluted. Drop it: 1.55 "
        "against the paper's 1.73. Writes only: 1.12 against 1.26. And the ratio "
        "between them matches the paper: 1.55 over 1.12 is 1.38, their 1.73 over "
        "1.26 is 1.37, so the read-check share is unchanged since 2012. "
        "b1 is a bound, not a replica.")

# ------------------------------------------------------- 6 memory and -O
s = new(prs)
block(s, LEFT, 0.95, 11.4, 0.7, "Memory, and optimisation level",
      size=32, colour=NAVY, bold=True)
block(s, LEFT, 1.66, 5.0, 0.3, "MEMORY (C2)", size=11.5, colour=GREY, bold=True)
picture(s, "slide-memory.png", LEFT, 2.02, 4.8)
block(s, LEFT, 6.26, 5.0, 0.6,
      "Peak RSS is 2.25x the baseline; the paper's 3.37x is VmPeak, a different measure.",
      size=12.5, colour=GREY, line=1.25)
block(s, 6.30, 1.66, 6.2, 0.3, "OPTIMISATION LEVEL (EXTENSION)", size=11.5, colour=BLUE, bold=True)
picture(s, "slide-optlevel.png", 6.30, 2.02, 6.3)
block(s, 6.30, 5.02, 6.3, 0.8,
      "Mean over the four: 1.39 at -O0, 1.54, 1.69, 1.78 at -O3.",
      size=14.5, colour=NAVY, bold=True, line=1.2)
block(s, 6.30, 5.62, 6.3, 0.5,
      "The paper's 1.73x is the -O2 point.",
      size=13, colour=GREY)
page(s, 6)
note(s, "Memory: 2.25 on peak RSS. Theirs is 3.37 on VmPeak, and the original runtime "
        "reserved the same shadow range, so that figure cannot include it. On the right, "
        "the optimisation level: 1.39, 1.54, 1.69, 1.78. So the paper's 1.73x is an "
        "-O2 number. Q&A, if asked why not 3.37: we measure twenty terabytes "
        "while the process touches four megabytes, so the field is the shadow "
        "reservation. The 2012 source reserves the same range, so their number "
        "cannot include it. We cannot explain why; say it cannot be reconciled.")

# ------------------------------------------------------- 7 what we can't
s = new(prs)
block(s, LEFT, 0.95, 11.4, 0.7, "What we can't back up", size=32, colour=NAVY, bold=True)
block(s, LEFT, 1.95, 6.3, 0.35, "WHAT WE WITHDRAW OR BOUND", size=12, colour=BLUE, bold=True)
block(s, LEFT, 2.45, 6.3, 3.9,
      ["b1's 10.4× is an upper bound on the allocator, not a perlbench replica",
       "b4's 2.56× is the check on every array access, not a lost optimisation",
       "the deployment claim and the Valgrind comparison are out of reach"],
      size=17, colour=INK, space=30, line=1.3)
block(s, 7.25, 1.95, 5.3, 0.35, "WHAT WE DID NOT TEST", size=12, colour=GREY, bold=True)
block(s, 7.25, 2.45, 5.3, 3.9,
      ["scalability: workloads are single-threaded",
       "compatibility: clang-14, x86-64, WSL2 only",
       "security: it finds bugs, it does not harden"],
      size=17, colour=GREY, space=22, line=1.3)
page(s, 7)
note(s, "Three things we won't defend. b1 is an allocator bound, not a perlbench "
        "replica. b4 we first explained as a lost optimisation, and our own sweep "
        "refuted that. And the deployment claim and the Valgrind comparison are "
        "out of reach. On the right, what we never tested: single-threaded "
        "workloads, one compiler, one architecture, and this is a testing tool, "
        "not a hardening mechanism.")

# --------------------------------------------------------- 8 conclusion
s = new(prs)
block(s, LEFT, 0.95, 11.4, 0.9, "Where we landed", size=32, colour=NAVY, bold=True)
block(s, LEFT, 1.95, 11.2, 0.9, "Partly reproduced, and better measured.",
      size=30, colour=BLUE, bold=True)
block(s, LEFT, 3.15, 11.2, 2.4,
      ["C1 and C3 hold at reduced scale, once the allocation loop is set aside",
       "C2 moved because the metric changed, not because the cost did",
       "the 73 % is what -O2 costs, not what the tool costs"],
      size=18, colour=INK, space=14, line=1.3)
block(s, LEFT, 5.55, 11.4, 1.3,
      ["For a practitioner: budget about 1.5x at -O2, and expect allocation-heavy code to pay far more.",
       "The checkN instruction proposed in the paper's section 5.3 has still not shipped."],
      size=15, colour=NAVY, space=6, line=1.3)
block(s, LEFT, 6.75, 11.4, 0.35,
      "If we started again we would run the optimisation sweep in week two.",
      size=13, colour=GREY)
page(s, 8)
note(s, "Partly reproduced. Two claims survive at reduced scale; the memory one "
        "moved because the metric changed; and the 73 percent belongs to one "
        "compiler setting. For a practitioner, budget about 1.5x at -O2, and "
        "expect allocation-heavy code to pay far more. The checkN instruction "
        "proposed in 2012 still has not shipped.")

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"wrote {OUT.relative_to(ROOT)} ({len(prs.slides._sldIdLst)} slides)")
