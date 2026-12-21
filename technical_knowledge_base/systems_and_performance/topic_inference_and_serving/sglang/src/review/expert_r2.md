# Lesson 7 expert review v2 (round 2, changes only)

## Errors

1. **Section 6 count.** The page says: "One prefill batch of 4,096 tokens (8 prompts of 512 sent at once to an idle SGLang) takes about 251 ms. A wave is ... 8 batches. A prompt in batch k gets its first token after about k × 251 ms."
   - In l7_batch.json, n8 was not one batch. One prompt ran alone (first token 41 ms), then 7 ran together (250 ms). So 251 ms is one prompt plus seven.
   - The n64 runs and loop repeat 1 show each wave as **9 batches: 1, then seven of 8, then 7**. They are spaced 249 to 252 ms apart; the last batch takes 213 ms (expert_l7/batch_spacing_v2.py).
   - **Fix:** take 251 ms from the n64 spacing. The median prompt is in batch 5:
     - first token ≈ 50 + 4 × 251 ≈ 1,055 ms (measured 1,057 and 1,073);
     - pause ≈ 3 × 251 + 213 + one decode step ≈ 980 ms (measured 979 and 986).
   - The answers with no pause are the last batch's 7 of 64: 28 of 256 exactly.

2. **The longest pause.** The page says: "2,008 ms ... one more than the most a wave's own batches give (7 × 251 = 1,757 ms): likely a request that also waited for a batch of the wave before (not measured)."
   - The run does measure this. The longest pause belongs to each wave's first-sent request, which is prefilled alone. In repeat 1 there are four such streams: first token 50 to 57 ms, pause 1,994 to 2,000 ms.
   - That request waits through all 8 later batches of its own wave: 7 × 251 + 213 + a decode step ≈ 1,980 ms.
   - 2,008 ms is the median of the repeats' longest gaps (1,999.5, 2,008.2, 2,010.3).
   - **Fix:** state the cause and drop "not measured".

3. **Advanced, Further reading.** It cites "Source at 1.0.1 ... sgl-router (src/policies/cache_aware.rs, admission.rs)". Those files are the legacy path. The default path is src/policies_reorg/cache_aware.rs and affinity.rs.

## Doubtful

- "Roof" remains in section 1 ("the course's motto calls it the roof") and in the Next line. Both are tied to the weight read.
- hrrn, offered as lpm's starvation guard, also falls back to fcfs past 128 waiting (rankers/hrrn.py L15).

## Checked and correct

- **Items 1, 2 and 13:** checked against source, including the fallback lines, the router's ranking and candidate cap, and balanced mode. Check-yourself stays on A.
- **Items 3, 4 and 5:** 0.891 pauses per answer, 28 of 256, median pause 986; 30.68 × 0.228 = 7.0 GiB, 0.744 of the card; scheduler.py L5774-5778.
- **Items 7 and 8:** mixed tails 144 and 150 against 120 ms, longest gaps 86 and 109 against 72; mix2048 at 230,790 tokens, 0.868; 8/s × 3.47 s ≈ 28.
- **vLLM n64:** 7.5 gaps per answer, 127 ms each.
- **Item 14:** all present.
