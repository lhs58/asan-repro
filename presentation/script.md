# Presentation script

Five minutes, four speakers, 75 seconds each. Read at about 130 words per
minute, so each slab should land near 160 words. The counts below are what the
text actually is, so a slab that comes out long is a slab to cut, not to rush.

The same text is in the speaker notes of `slides-slim.pptx`, so presenter view
shows it while you talk. This file exists for rehearsal and printing.

Handovers are part of the timing: say the handover line, then stop. Do not
overlap with the next speaker.

---

## Speaker 1 — Pan Haodong · 0:00 – 1:15 · slides 1–2

### Slide 1 · title · 15 s · 38 words

> Good morning. We replicated AddressSanitizer from ATC 2012. Our question was
> narrow: the paper says the tool costs 73 percent, and we wanted to know
> whether that still holds on a machine from 2024.

*中文：开场只做一件事——把问题缩小到"73% 还成立吗"。*

### Slide 2 · claims · 60 s · 120 words

> Three numbers in the paper, each tied to one figure. The first is 1.73, the
> average slowdown on SPEC. The second is 3.37, the memory overhead. The third
> is 1.26, which is what you pay when only writes are instrumented.
>
> Two things we deliberately skipped. The 300 Chromium bugs need their codebase
> and ten months of fuzzing. The comparison with Valgrind and Dr. Memory is
> quoted from another paper; the authors never measured it themselves, so
> neither can we.
>
> That leaves the three numbers and one question: do they survive a modern
> compiler, a modern CPU and a container?

*中文：三个数字 → 两个不做的理由 → 把问题收回一句。别在这页解释方法。*

**Handover:** "Zhang will take the method."

---

## Speaker 2 — Zhang Qixun · 1:15 – 2:30 · slides 3–4

### Slide 3 · what we rebuilt · 40 s · 88 words

> We used the tool as shipped: clang-14 on Ubuntu 22.04 under WSL2, no patches.
> We wrote five small C programs, each aimed at an access pattern the paper
> names: allocation, pointer chasing, byte-at-a-time work, floating point, and
> text scanning. One source, three binaries: plain at O2, fully instrumented,
> and writes only.
>
> What we could not have: LLVM 3.1, which will not build on a current distro;
> SPEC, licensed and retired; and their workstation. So every absolute time
> here is ours, not theirs.

*中文：左列是我们守住的，右列是守不住的。最后一句先承认"时间不可比"，避免被问。*

### Slide 4 · the crash · 35 s · 72 words

> Before we trusted any timing, one thing had to be fixed. Eleven of forty
> instrumented runs died with no output at all. No AddressSanitizer message.
> Not a bug we missed, but a crash inside the runtime, because randomised
> addresses land on the shadow mapping. Every run now goes through setarch -R,
> and forty out of forty are clean. After that: eighteen runs per point, across
> four separate sessions.

*中文：这是全场最有说服力的一页，讲慢一点。"不是我们漏了 bug"要强调。*

**Handover:** "Haisheng has the numbers."

---

## Speaker 3 — Li Haisheng · 2:30 – 3:45 · slides 5–6

### Slide 5 · runtime · 45 s · 92 words

> This is runtime overhead across five workloads. All five together come out at
> 3.32, which looks like a failed replication. Then look at b1. It calls malloc
> and free and does almost nothing else, so the allocator cost has nothing to
> hide behind. Take it out, and the other four sit at 1.55, against the paper's
> 1.73. Writes only comes out at 1.12, against 1.26.
>
> b1 is not wrong. It is a different measurement: an upper bound on the
> allocator.

*中文：先给"失败"的数字，再拆掉 b1。这叫先承认再解释，比直接给 1.55 可信。*

### Slide 6 · memory and O level · 30 s · 66 words

> Memory is 2.25 times on peak resident set. That cannot go next to 3.37
> directly: theirs is a VmPeak figure, and VmPeak is useless now, because the
> shadow reservation alone reports twenty terabytes.
>
> The chart is the parameter the paper never changes, the optimisation level.
> The mean goes 1.39, 1.54, 1.69, 1.78. So 73 percent belongs to O2.

*中文：内存这块只说"口径不同"就够，不要辩解。右图是你的 extension，四个数字念清楚。*

**Handover:** "Sihao will close."

---

## Speaker 4 — Qi Sihao · 3:45 – 5:00 · slides 7–8

### Slide 7 · what we can't back up · 45 s · 79 words

> Four things we will not defend. b1's 10.4 is an allocator bound, not a
> perlbench replica. For b4 we first blamed vectorisation, and then our own
> sweep refuted it: that loop is scalar in both builds, so nothing was lost.
> The 32-byte redzone the paper tunes has been clamped in modern ASan, so we
> cannot restore it. And the deployment claim, and the Valgrind numbers, are out
> of reach.
>
> All four are in our deviation table with the evidence.

*中文：主动撤回自己的解释（b4），这是最容易得分的段落，别含糊。*

### Slide 8 · conclusion · 30 s · 58 words

> So: partly reproduced. Two claims hold at reduced scale once the allocation
> loop is set aside. The memory claim moved because we changed the metric, not
> because the cost did. And 73 percent is what O2 costs, not what the tool
> costs.
>
> If we started again, we would run the optimisation sweep in week two.
> Thank you. Questions?

*中文："partly reproduced" 要说得干脆。最后一句是自我批评，不是格言。*

---

## Timing budget

| Speaker | Slides | Words | At 130 wpm |
|---|---|---|---|
| Pan Haodong | 1–2 | 158 | 1:13 |
| Zhang Qixun | 3–4 | 160 | 1:14 |
| Li Haisheng | 5–6 | 158 | 1:13 |
| Qi Sihao | 7–8 | 137 | 1:03 |
| **Total** | 8 | **613** | **4:43** |

Four minutes forty-three leaves seventeen seconds of slack for walking, pointing
and one forgotten sentence. Do not use it to add content.

## Rehearsal

1. Read your own slab aloud once, stopwatch running, no slides. If you are over
   80 seconds, cut a sentence — never speed up.
2. Read it against the slides, and note where you point. Pointing costs about a
   second per gesture.
3. Full run, all four, in order, with handovers. Repeat until the whole thing
   lands under 4:50 twice in a row.

## Do not say

- "de-vectorisation" about b4. Our own sweep refuted it (D20). Say instead: the
  loop is scalar in both builds, so the cost is the shadow check on every array
  access, and we could not separate its exact share.
- "we reproduced the paper". Say "partly reproduced at reduced scale".
- "3.37× memory overhead" without adding that it is a VmPeak figure.
- Any number that is not on a slide or in the notes. If you cannot place it,
  point at the file instead of guessing.

---

## Q&A — two minutes

Answer in two sentences, then stop. Whoever owns the topic answers; nobody
else jumps in.

| Question | Who | Answer |
|---|---|---|
| Why not SPEC CPU2006? | Pan | It is licensed and retired, so we cannot run it. We wrote five programs that stress the same access patterns, and the course brief allows reduced scale if it is stated. (D2) |
| Why is b1 ten times when the paper says 2.6? | Li | b1 does malloc and free and nothing else, so the allocator cost is not amortised. It is a bound on allocator overhead, not a replication of perlbench. (D15) |
| Why does VmPeak read twenty terabytes? | Qi | ASan reserves one eighth of the address space as shadow at start-up, and that mapping counts in VmSize even when no page is touched. Peak RSS is the comparable number. (D13) |
| Do the numbers survive a re-run? | Zhang | Between-session drift is smaller than within-session noise, so pooling four sessions is safe. The exception is b2_pointer, at 27 percent spread, which we report without drawing a conclusion. (D19, report §4.5) |
| Does your result support the paper? | Li | C1 and C3 do, at reduced scale: 1.55 against 1.73, and 1.12 against 1.26. C2 we cannot compare, because the metric changed. |
| Why is b1 missing from the optimisation chart? | Li | At nine to twelve times it would flatten the other four, so the chart shows b2 to b5 and says so in the corner. The full numbers are in D20. |
| What would you do differently? | Qi | Run the optimisation sweep before writing any analysis. It overturned an explanation we already believed. |
