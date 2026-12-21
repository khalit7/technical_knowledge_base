# Lesson 6, expert review v3 (changes only)

No GPU used. Scripts: `review_work/expert_l6/r3*.py`.

## Errors (imprecise, not false)

1. **"3.42 prompts' worth (the 2,048 budget less the decodes)"** (sections 3 and 7). Mixed steps in the window hold 236 decodes, so the budget less the decodes is 1,812 tokens (3.54). The measured 1,750 is lower because their mean total is 1,986. Fix: "close to the budget less the decodes".
2. **Summary: random arrivals "pay it nearly alone"**. At 1.79 prompts' worth each pays 13.8 ms, about half the price. Fix: "about two to a step".
3. **Section 6: "changed the GPU time of those steps by under 1 ms"**. Eager mixed steps run +0.9, +0.8 and +1.1 ms at 512, 1,024 and 1,536 prompt tokens. Fix: "about 1 ms". Section 7's "price moves under 1 ms" is right (23.9, 24.4 against 24.6).

## Doubtful but defensible

- **The set behind 3.42 and 1.79**: it is section 3's batch-full window (77 and 118 mixed steps). The step model's own mixed steps (200 or more decodes) give 3.44 and 1.88, so random arrivals would come to 68.4 ms and 14.6 a second. Name the set once.
- **Packing**: FA2's gate is a code test, `max_seqlen_q == 1` (plus no window, no ALiBi, head size divisible by 8; flash_api.cpp L647). vLLM's comment (flash_attn.py L697 to L714) says FA3 and FA4 graphs do cover mixed steps (FA3's PackGQA is not limited to one-token queries). A clause would keep "fills a tile" from reading as a general limit.
- **4.5 of a possible 6 reads**: why not 6 is unexplained. L2 reuse is likely but not measured; say so.
- **"Finished 15.2 answers a second"**: this is answer tokens ÷ 256, not completions. It also sits beside "15.2 s of GPU time" (15.15 s), which invites a mix-up.
- **The evenly spaced check holds**: `l5_even.json` at 15 a second, 30 to 65 s, had 254 to 256 running, 172k cached tokens and 12.69 completions a second. "One prompt a step" is assumed: that run has no step log.

## Checked and correct

All recomputed; all match.

- **Price line**: -4.47 + 17.56 per 100k, 25.2 ms at 169k (71.3%); the decode slope of 3.89 is about one cache read.
- **Puzzle**: m = 24.59, 30.04 per 512 tokens; 62.5, 69.1 and 79.9 ms give 16.0, 14.5 and 12.5 a second; in fours, 61.5 ms.
- **Tables**: every settings cell and section 6's two tables.
- **Opening**: which run each number comes from; the 14.6 average is gone.
- **Source lines**: flash_api.cpp L647 to L653; flash_attn.py L1496 to L1502 (the FA4-named wrapper calls FA2).
- **"Likely" items**: both are hedged and not restated as fact anywhere.

## Reading (47 min): move to asides

- Section 6: "Likely why so little".
- Section 7:
  - the 169k/25.1 agreement and the 32.8 ms lone prompt;
  - the settings caption after its first sentence;
  - the second "Tempting, but wrong".
- The opening: the setup's load list.
