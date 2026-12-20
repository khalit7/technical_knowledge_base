# Lesson 2 (sampling_and_decoding), expert review v6, 2026-12-20 (round 6: changes only)

## Errors
1. **Section 4: "And it keeps few tokens at any temperature: 26 at T 2."**
   - This is false at high T.
   - Count at token 146 (polar_logits.npy row 145; expert_l2/minp_v6.py), min-p 0.1:

     | T | Tokens kept |
     |---|---|
     | 1 | 7 |
     | 2 | 26 |
     | 3 | 96 |
     | 5 | 1,094 |
     | 10 | 141,860 |

   - Fix: "few tokens at usual temperatures (26 at T 2; 1,094 at T 5)".
2. **Section 5: "the whole sampler costs under 1% of a decode step: ... and the penalty about 0.01 and 0.04 ms more."**
   - At 64 users, greedy took 18.115 ms and qwen_full 18.306 ms (l2_desk.json). That is 0.191 ms, or 1.05%.
   - The run measures sampled minus greedy, not the whole sampler.
   - Fix: "sampling instead of greedy costs under 1% (0.08, 0.15 ms); with the penalty about 1%".

## Doubtful but defensible
- **Section 2: "A seed repeats an answer only when the same other requests share its pass"**: this is the guarantee, not a necessary condition. 2 of the 16 greedy answers survived among 64. Better: "is guaranteed to repeat only when".
- **Section 5: "so only ' Polar' is penalised"**: every token already seen is divided. Better: "of the two, only ' Polar'".
- **Section 1, the drift "layer after layer"**:
  - The HF run also has a different shape: one pass over all 398 positions (l2_runs.py:357-359), against one decode step per token on the desk.
  - The growth from layer to layer is plausible but was not measured.
- **Section 9, split-K**: consistent with the page's matmul test, where n=1 differs from n≥2 in 22 outputs by one bf16 step. Tile choice and attention's own split are further causes.
- **Section 8: "first event or two may be empty"**: holds for "Arctic". Longer stop strings empty more.

## Checked and correct
- **" Their" (10964)** appears in none of the 39 prompt ids or the 359 answer ids. " Polar" (55896) is at answer indices 27, 149, 193 and 305. The table's ratios fit " Their" untouched: 67.6/21.3 = exp(26.75 − 25.595); 54.0/37.1 = exp(0.375). The 1.28 drop is right.
- **Any spacing by default**: `disable_any_whitespace=False` (config/structured_outputs.py:22) gives xgrammar `any_whitespace=True` (backend_xgrammar.py:137,143). The desk's command sets no override. The quote came with ␣" (id 330, l2_mask.json step 2).
- **A request waits for its grammar**: grammar_init submits to a ThreadPoolExecutor (structured_output/__init__.py:176). The request stays WAITING_FOR_STRUCTURED_OUTPUT_GRAMMAR until the Future is done (scheduler.py:3875-3888). The 6.7 ms is compile_ms 6.717, xgrammar alone; the main line and the aside agree now.
- **Mask fill**: 0.49 to 12.69 µs, median 0.92, total 50.8 µs. A schema at 64 users gives 11.894 against 11.811 ms, inside the 11.81 to 12.24 spread. 512 MiB is right.
- **Two samplers**: without the fused path, a Triton top-k/top-p kernel (topk_topp_triton.py, pivot search, no sort) is followed by gumbel_sample. "Separate passes" is the right reason; "avoids a sort" would be wrong on 0.35.0. The eligibility conditions match sampler.py:300-322.
- **Order**: processors, temperature, min-p, then top-k/top-p (sampler.py:223-273). This matches the opening's box list and the sd-map figure.
- **Hardware lesson 0, section 5** is "Kernels and launch overhead", the CUDA graph section.
- **Chunked prefill 2,048**: world README; the desk does not override it.
- **0.75 drift**: l2_hf.json, about 6 bf16 steps near 20; 354 of 359 positions agree.
- **The inferred-" can" clause and the cost figures**: 9.72/9.80/9.81 and 18.115/18.264/18.306 ms.
