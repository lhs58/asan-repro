# Slides 5–6 · 80-word script · Li Haisheng

**83 words total ≈ 51 seconds at 97 wpm, ≈ 60 s with pointing**, in a 75-second slot. The remaining time
is for pointing at the figure and pausing. Do not fill it with more words.

`//` marks a half-second stop. Read it at a normal pace, not fast.

---

## Slide 5 · 42 words · 26 s

> Runtime overhead. All five workloads: **3.32**. //
> That looks like failure. It isn't: b1 only allocates, so its cost is not
> diluted. //
> Drop it: **1.55** against the paper's 1.73. Writes only: **1.12** against 1.26. //
> Same order. b1 is a bound, not a replica.

中文提示：先说 3.32，再拆 b1。两组对比连着报。最后一句是防"你挑数据"的追问。

动作：说 `b1` 指最左那根柱；说 `1.55` 手往右划到四根小柱。

---

## Slide 6 · 41 words · 24 s

> Memory: **2.25** on peak RSS. Theirs is 3.37 on VmPeak, and the 2012 runtime
> reserved the same shadow range, so that figure cannot include it. //
> This chart is optimisation level: **1.39, 1.54, 1.69, 1.78**. //
> So the paper's 1.73× is an **-O2** number.

中文提示：内存只给一句半，不要解释 VmPeak。四个数字连报，像报数。

动作：报四个数字时手顺着柱子从左往右推一次，不要一根一根指。

**交接：** `Sihao will close.`

---

## Timing

| Slide | Words | Speech | With pointing |
|---|---|---|---|
| 5 | 45 | 21 s | 27 s |
| 6 | 38 | 18 s | 23 s |
| **Total** | **83** | **38 s** | **50 s** |

75-second budget, so about 25 seconds spare. **Leave it empty.** If the silence
feels long, point at the figure and wait; do not add sentences.

Full-group effect: 83 s of speech here instead of ~130 s pulls the total talk to
roughly 4:20. That is fine — the slack sits with the weakest content, not with
the conclusion.

---

## Q&A only — not spoken on stage

If someone asks why the memory figure is not reproduced (this is the most likely
question after slide 6). The answer got shorter once we read the 2012 source:

> “We measured twenty terabytes, not two gigabytes, while the process touches
> four megabytes. The 2012 source reserves the same shadow range at start-up,
> so their VmPeak cannot include it. We cannot explain why, so we report peak
> RSS and we do not claim 3.37.”

**Never say “their data is wrong”. Say “it cannot be reconciled”.**

---

## Must say / Must not say

| Must say | Why |
|---|---|
| `That looks like failure.` | Admitting it first is what earns the right to explain |
| `A different metric.` | One phrase, and the memory question is closed |
| `A bound, not a replica.` | Pre-empts "you removed the awkward workload" |
| `Not a constant.` | The landing point of the extension |

| Must not say | Why |
|---|---|
| `Let me explain VmPeak` | 18 seconds cannot cover it; you will overrun |
| `As you can see` | Two seconds of nothing |
| `Our numbers are better` | Not true — different workloads |
| Anything not on the slide | If you cannot place it, point at the file |
