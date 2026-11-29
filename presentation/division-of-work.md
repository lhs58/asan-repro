# Presentation division of work

For the group meeting on **2026-11-25**. Read this together with
`presentation/outline.md`, which holds the slide-by-slide content. This file
only answers *who does what, by when*, and lists the decisions that must be
taken in the meeting.

Course rules that constrain every choice below (from the *Presentation
Instruction*):

- 5 minutes talk + 2 minutes Q&A; English; PPT or PDF; **every slide numbered**.
- **Every member must speak.** Anyone who does not speak gets no marks.
- Overtime costs marks — presentation efficiency is 25 % of the grade.
- Assessment: technical accuracy 25 %, analytical depth 25 %, efficiency 25 %,
  Q&A 15 %, systems context 10 %.

---

## 1. The split: four speakers, 75 seconds each

| Slab | Slides | Speaker | Time | Content owner |
|---|---|---|---|---|
| Intro | 1–2 | **潘昊东 Pan Haodong** | 0:15 + 1:00 = **1:15** | paper, claims C1–C3, what we did *not* test |
| Approach | 3–4 | **张启勋 Zhang Qixun** | 0:40 + 0:35 = **1:15** | what we rebuilt, what we could not, measurement trust |
| Results | 5–6 | **李海晟 Li Haisheng** | 0:45 + 0:30 = **1:15** | runtime overhead, memory, the -O sweep |
| Critical + Conclusion | 7–8 | **戚思浩 Qi Sihao** | 0:45 + 0:30 = **1:15** | verdicts, limitations, one-sentence takeaway |
| | | | **5:00** | |

Backup slides `B1`–`B4` are **not** part of the five minutes. They exist only
to answer questions; whoever owns the closest topic answers from them.

## 2. What each person owes

Per speaker, four deliverables:

| # | Deliverable | Format | Due |
|---|---|---|---|
| 1 | Spoken script for their own slabs | English, **≤170 words** (≈75 s at 130 wpm), keywords not full sentences | 11/26 Wed |
| 2 | Visuals for their own slides | PNG from `results/figures/`, or a screenshot; **no SVG** (PowerPoint renders it unreliably) | 11/27 Thu |
| 3 | Number check | every figure spoken or shown traced to the file in the slide's *Source* line | 11/28 Fri |
| 4 | Timed rehearsal | own slabs under the stated time, twice | 11/29 Sun |

Nobody writes another member's script. Exchange drafts on 11/28 and cut
overlap — with four speakers on one paper, duplicated sentences are the usual
cause of overtime.

## 3. Who owns which evidence file

Each speaker must be able to open their source file and point at the number.

| Speaker | Must know cold | File |
|---|---|---|
| 潘昊东 | C1 = 1.73×, C2 = 3.37× (VmPeak), C3 = 1.26×; what "not tested" means | `docs/claims.md` |
| 张启勋 | clang-14 vs LLVM 3.1; 27.5 % ASLR crash; n = 13 over 4 sessions | `docs/deviations.md` D1–D3, D14, D19; `results/variance.md` |
| 李海晟 | 3.32× all five vs **1.55×** excluding b1; write-only 1.12×; -O sweep 1.39× → 1.78× | `results/summary.md`, `results/ext/opt-summary.md` |
| 戚思浩 | b4 explanation withdrawn (D16/D20); redzone knob clamped (D18); VmPeak 20 TB | `docs/deviations.md` D13, D16, D18, D20 |

## 4. Decisions the meeting must take

| # | Decision | Recommendation | Why |
|---|---|---|---|
| **A** | Keep 75 s per speaker, or follow the section budget Intro 1:00 / Approach 1:00 / Results 1:30 / Critical 1:00 / Conclusion 0:30? | **Keep 75 s each** | The section budget gives Critical + Conclusion 1:30 to one speaker and Results 1:30 to another, so two people would speak 90 s and two 45 s. The only *hard* rule is that everyone speaks; 75 s each satisfies it and still totals 5:00. |
| **B** | Who assembles the deck | 潘昊东 | He owns slides 1–2 and already has the account used for the latest commits, so the file history stays in one place. |
| **C** | Rehearsal dates | full run 11/29, technical check + final run 11/30 | See the schedule below. |
| **D** | Q&A ownership | by topic, see §5 | Prevents four people answering at once, which reads as disorganised and costs Q&A marks. |
| **E** | Who brings what on 12/01 | laptop + HDMI adapter + the PDF on a USB stick | The instruction asks for the classroom connection to be tested in advance. |

## 5. Q&A split (2 minutes, 5 likely questions)

| Question | Who answers | One-line answer |
|---|---|---|
| Why not SPEC CPU2006? | 潘昊东 | Licensed and retired; we use stand-ins for the same access patterns, which the brief allows as reduced scale (D2). |
| Why is `b1_allocs` 10× when the paper says 2.6×? | 李海晟 | It is a pure allocation loop, so it is an upper bound on allocator cost, not a perlbench replica (D15). |
| Why does VmPeak read 20 TB? | 戚思浩 | Modern ASan reserves 1/8 of the address space as PROT_NONE shadow; we report peak RSS instead (D13). |
| Do the numbers survive a re-run? | 张启勋 | Between-session spread is smaller than within-session noise; the exception is `b2_pointer` at 27 % full spread (D19). |
| Does your result support the paper? | 李海晟 | C1 partially (1.55× vs 1.73×), C2 partially on a different metric, C3 supported (1.12× vs 1.26×). |

## 6. Schedule

| Date | What happens | Blocking |
|---|---|---|
| **11/25 Tue** | meeting: take decisions A–E, confirm the four slabs | this file |
| 11/26 Wed | each member's script drafted, ≤170 words | — |
| 11/27 Thu | visuals exported as PNG, deck assembled | Pillow/fonts on the assembler's machine |
| 11/28 Fri | drafts exchanged, overlap cut, numbers cross-checked; each member timed alone | scripts |
| 11/29 Sun | full run ×3, total under 4:45; commit that week's work | deck complete |
| 11/30 Mon | classroom HDMI/USB test, final run, PDF copied to USB | classroom access |
| 12/01 Tue | presentation | all of the above |

## 7. Failure modes to watch

1. **Overtime.** 25 % of the grade. If the 11/29 run exceeds 4:45, cut slide 6
   to one sentence rather than speeding up.
2. **Someone silent.** No marks for that person. Everyone gets a spoken slab by
   design; do not "help" by taking someone else's line.
3. **Unnumbered slides.** The instruction states it explicitly. Set the footer
   once in the master slide: `n / 8`, backups `B1`–`B4`.
4. **SVG in the deck.** Use the PNGs. If a figure is missing, ask before
   substituting a table.
5. **Numbers retyped from memory.** Every slide carries a *Source* line; the
   speaker must open that file during preparation.
6. **A claim we have already withdrawn.** Do not say on stage that `b4_float`'s
   cost comes from de-vectorisation — the -O sweep showed that loop was never
   vectorised (D20). Say instead: the cost is the shadow check on every scalar
   array access, and we could not isolate its exact share.
