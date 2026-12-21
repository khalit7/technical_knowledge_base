# Lesson 6, expert review v4 (changes only)

No GPU used. Script: `review_work/expert_l6/r4.py`.

## 1. Step 496: reproduces, reads well

Step 496 is row 495 of `l6_engine.json` default/p18 repeat 0, counted from 1: [1, 512, 255, 255, 78.11 ms, 69.2%], 163,700 cached tokens. The model's own coefficients (a -0.14, b 0.0992, 30.04 per 512) predict 55.20 ms, an extra of 22.91. The line gives 24.27. It is the lowest of the 24 such steps (22.9 to 25.2), which is fine. Showing the leftover before the line makes the price concrete.

**Error (imprecise).** "rises 3.9 ms per 100,000 cached tokens (the slope of a fit over decode-only steps ...)". The 3.89 is the joint fit's cached-token term for every step. A fit over decode-only steps alone gives 3.3 (3.6 with 200 or more decodes). Fix: "(the cached-token fit's term for every step; decode-only steps alone give 3.3)". 17.6 ÷ 3.3 is 5.4 extra reads, still under 6: call 4.5 approximate.

## 2. Rewordings: correct

- Section 3: the 250 reason, the 699 clause, the expectation, the waves, and "close to the budget".
- Section 4: the free queue matches block_pool.py L826 to L851.
- Section 6: "about 1 ms" and the attention clause. The 0.36 ms is the pooled median gap; the rounded 10.09 - 9.72 gives 0.37, which is harmless.
- Section 7: the FA2 test and the FA3/4 note, both hedged.

**Doubtful.** "Piecewise matches ... because attention for one token is a small part of the step." What eager costs here is 28 launches, not compute. Better: "only the 28 attention calls run eagerly, and their launches overlap the GPU's work".

## 3. Cross-references

I checked all 38. All resolve after the renumbering, including lesson 5's "section 6", where the 12.7 is.

## 4. Move to asides (49 min)

Section 7's main line is 1,320 words, the most of any section. Move these:

- **Section 7, step model paragraph:** its last sentence ("Its 3.42 and 1.79 ..."). The aside already says it.
- **Section 7, head packing paragraph:**
  - the FA3/FA4 parenthetical;
  - "the source gives no reason ... not tried";
  - "The slopes agree ... (not measured)".
  Put these in a new aside, "Why not two calls; why 4.5 reads". Keep the misconception sentence in the main line.
- **Section 7:** the decode-only 3.9 sentence and the reconciliation with lesson 1. Into the same aside.
- **Section 7:** "Holding prompts back ... not measured here".
- **Section 7, settings caption:** the first sentence. Keep the mixing sentence.
- **Section 3, table caption:** "A prompt read in two pieces counts as one request ..."
- **Opening:** the setup paragraph. Into the loads aside.
- **Section 10:** from "SentencePiece-style" to "(0.007 ms after)". Keep the cause in one line and the metric's blind spot.
