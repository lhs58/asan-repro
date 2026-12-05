# Presentation Q&A prep

Predicted questions for a **junior-year, partial replication, reduced scale** standard.
Questions are in English because that is the language of the Q&A. Answers are the
minimum bar; whoever owns the topic answers, nobody else adds.

Rule for all of them: **two sentences, then stop.**

---

## 1. Fundamentals · must get right · technical accuracy 25 %

| Question | What it tests | Pass answer | Failing answer | Who |
|---|---|---|---|---|
| What does ASan add to every memory access? | mechanism | One shadow-memory read, a compare, and a branch: `(Addr>>3)+Offset`. | "It checks the memory." | Pan |
| Why is the shadow 1/8 of the address space? | the encoding idea | 8-byte alignment means only 9 states per word, so one shadow byte covers 8 bytes. | cannot say | Pan |
| What does write-only mode give up? | C3's trade-off | Out-of-bounds **reads**; write checks stay on. | "It is just faster." | Li |
| Why do your three builds print the same checksum? | instrumentation is transparent | Checks do not change the result, so the timings are comparable. | never considered it | Zhang |

## 2. Method and trust · where I would push hardest

| Question | What it tests | Pass answer | Failing answer | Who |
|---|---|---|---|---|
| You saw 11 of 40 crashes. How do you know it was the tool? | controlled comparison | Same binary, only `setarch -R` changed: 11/40 → 0/40. The program did not change. | "It looked random." | Zhang |
| Why 18 runs over four sessions? | sampling | One session measures only within-session noise; four sessions show drift, and the drift turned out smaller. | "More is better." | Zhang |
| How do I know these numbers were not cherry-picked? | honesty | Every number traces to `results/raw/*.csv`, and both means are printed: 3.32 and 1.55. | "We used the good ones." | Li |
| If b1 is excluded from the mean, why keep it? | whether you are hiding data | Keeping it is the evidence: it is the allocator upper bound, and the paper's own worst case is allocation-heavy. | "It was an outlier." | Li |

## 3. Interpreting the results · analytical depth 25 %

| Question | What it tests | Pass answer | Trap | Who |
|---|---|---|---|---|
| Your b1 is 10.4×, the paper's perlbench is 2.6×. Is the paper wrong? | attribution | b1 spends ~100 % of its time in the allocator, perlbench ~17 %. Same allocator cost, different dilution. | "Modern ASan is slower" — no evidence | Li |
| How do you know it is the allocator and not your checks? | decomposition | `asan` 10.41 vs `asanw` 10.34: removing read checks changed almost nothing. | "We think so." | Li |
| Did you reproduce the 3.37× memory figure? | honesty | No. VmPeak is now dominated by a 20 TB reservation, so we report peak RSS, 2.25×. | "2.25 is close to 3.37." | Li |
| Why is b4 slow? Is floating point not supposed to be cheapest? | willingness to retract | We blamed vectorisation; our own `-O1` point refuted it, so we withdrew the claim. | repeating the vectorisation story | Qi |
| What does the `-O` sweep actually add? | value of the extension | The paper measured only at `-O2`; we get 39 % at `-O0` and 78 % at `-O3`, so 73 % is an `-O2` number. | "It shows we were thorough." | Li |

## 4. Judgement · easy marks, attitude decides

| Question | Pass answer | Who |
|---|---|---|
| What would you do with two more weeks? | Validate on a real program instead of microbenchmarks, or compare two ASan versions to separate allocator evolution from our workload. | Qi |
| What can this replication not tell us? | The 300 Chromium bugs, the Valgrind comparison, and behaviour on a real 2012-era server. | Pan |
| If you had to bet, is 73 % still true today? | At `-O2` on program-like workloads, roughly yes (we get 55 %); as a constant of the tool, no. | Li |

---

## 5. Questions I would not ask, and how to deflect them

| Question | Why it is unfair | Deflection |
|---|---|---|
| Run SPEC CPU2006 | Licensed and retired | "SPEC is licensed and retired; the brief allows reduced scale if stated. (D2)" |
| Re-measure with LLVM 3.1 | Not buildable today | "We read the 2012 source instead; we cannot build that toolchain." |
| Reproduce the 300 bugs | Needs their codebase and months | "Not reproducible from the paper, and we said so on the second slide." |

Deflect with **one sentence of scope plus a deviation number**, not with an argument.

---

## 6. If you can only prepare one chain

Real Q&A is two minutes, so three questions. This is the most likely order:

```
Q1  Why is b1 ten times?            → "100 % of its time is the allocator; that cost is not diluted."
Q2  How do you know it is not the checks?  → "asan 10.41 vs asanw 10.34."
Q3  So did you reproduce 3.37×?     → "No. The metric is dead; we report RSS."
```

Get these three right and question competence is near full marks. Miss one and the
answer drifts towards guessing.

---

## 7. How this maps to the marking scheme

| Impression | Likely band |
|---|---|
| Cannot recall a number, but knows which file holds it | above average: honest and traceable |
| Numbers right, no explanation of differences | average: measured but not analysed |
| Numbers right, cost decomposed, limits stated | **high**: research posture |
| Numbers smoothed over ("2.25 is close to 3.37") | **penalised**: integrity issue |

The Q&A does not test knowledge so much as **whether you know what you do not know**.
Slide 7 already does that; do not break the posture under questioning.
