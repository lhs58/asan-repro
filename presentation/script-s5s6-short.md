# Slides 5–6 · short script · Li Haisheng

45 seconds of speech, 75 seconds of budget. The rest is for pointing and pauses.
`//` marks a half-second stop. Do not fill it with words.

---

## Slide 5 · 24 s · 79 words

> Runtime overhead. // Five workloads, all five: **3.32**. //
> That looks like failure. It isn't. b1 only allocates. The allocator has nowhere
> to hide. //
> Drop it: **1.55**. Paper: 1.73. //
> Writes only: **1.12**. Paper: 1.26.

中文提示：先说 3.32 认账，再拆 b1。两组对比要连着报，中间别解释。

动作：说到 `b1` 指最左那根柱；说到 `1.55` 手往右划到四根小柱。

---

## Slide 6 · 21 s · 57 words

> Memory: **2.25** on peak RSS. Can't compare with 3.37 — different metric. //
> This chart is optimisation level: **1.39, 1.54, 1.69, 1.78**. //
> So 73 percent is an **O2** number. Not a constant.

中文提示：内存只给一句半，不要解释 VmPeak，那会超时。四个数字连报，像报数。

动作：报四个数字时手顺着柱子从左往右推一次，不要一根一根指。

**交接：** `Sihao will close.`

---

## Timing

| Slide | Words | Speech | With pointing |
|---|---|---|---|
| 5 | 79 | 24 s | 30 s |
| 6 | 57 | 21 s | 25 s |
| **Total** | **136** | **45 s** | **55 s** |

Budget is 75 s, so 20 s spare. Spend it on pauses, not on extra content.

---

## If you are running late · 30 s version

Only slide 5, slide 6 in one breath:

> Runtime overhead: **3.32** all five, **1.55** without b1. Paper: 1.73. Writes
> only: **1.12**. //
> Memory 2.25, and the 73 percent turns out to be an **O2** number.

**Cut slide 6 before cutting the conclusion on slide 8.**

---

## Must say / Must not say

| Must say | Why |
|---|---|
| `That looks like failure.` | Admitting it first is what earns the right to explain it |
| `Different metric.` | One phrase, and the memory question is closed |
| `Not a constant.` | The landing point of the extension |

| Must not say | Why |
|---|---|
| `Let me explain VmPeak` | 30 seconds will not cover it; you will overrun |
| `As you can see` | Two seconds of nothing |
| `Our numbers are better` | Not true — different workloads |
