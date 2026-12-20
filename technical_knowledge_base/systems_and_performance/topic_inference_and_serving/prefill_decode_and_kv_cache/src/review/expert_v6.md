# Lesson 1, expert review round 6 (changes since round 5 only)

## Errors

None in the changed text.

## Doubtful but defensible

1. Section 6 aside: "about 16 full steps, the first wave of 64 prompts (64 × 512 = 32,768 tokens, 16 steps of 2,048)". 16 is a floor. Once the first prompts finish, their decode tokens are charged to the budget first, so later steps take fewer prompt tokens. My step-by-step simulation (budget 2,048, decodes first, 4 new decoders a step) needs 17 steps, about 2.18 s at 128 ms a step. The measured 2,117 ms falls between 16 and 17. The p99 really is the first wave: n = 4 × 64 = 256 requests per repeat, so the p99 is the slowest 2 to 3, and only the first wave queues 16 or more steps deep. Suggested: "about 16 to 17 full steps", or keep "about 16".
2. Summary: "the longer of 8.40 ms and 0.059 ms per token, plus a few ms: 91 to 95% of the measured time from 512 to 4,096 tokens, 85% at 8,192". The percentages are max(...) alone against vLLM's prefill time (my recomputation: 92.4, 92.9, 93.3, 94.6, 91.2 and 85.3%). Placed after "plus a few ms", they read as if they include that overhead, which would give about 95 to 99%. Against the client's TTFT, max(...) explains 88 to 93%. Suggested: "(the longer of ...) alone gives 91 to 95% of vLLM's measured prefill time ...; the few ms of overhead cover most of the rest below 2,048 tokens".
3. The intro's "85 to 95%" is consistent with point 2 and has the same ambiguity.
4. Section 6 opening: "about as long as a 2,000-token prefill, about 128 ms". Lesson 1's 128.05 ms is for 2,048 tokens. The mixed step (64 decodes + 1,984 prompt tokens) measures about 132 ms as the ITL p99. The rounding is fine.

## Checked and correct

- 1.09 GFLOP = 2 × 152,064 × 3,584. The output layer is untied, so it is inside the 14.14 GB. 14.14 − 1.09 = 13.05.
- The crossover: 8.397 ms × 220.7 ÷ 13.05 = 142.0 tokens. The measured prefill stays flat to about 160 tokens and follows the arithmetic from 192 (l1_vllm.json).
- The 64-user numbers: ITL median 12.09 ms, ITL p99 132.17, TPOT p99 19.54, TTFT p99 2,117.4 (numbers.json, vllm_sweep.json).
- vLLM 0.35.0 serve.py:681: tpot = (latency − ttft) ÷ (output_len − 1). That gives 255 gaps, and E2E = TTFT + (N − 1) × TPOT exactly.
- The unset setting: cache.py `resolved_gpu_memory_utilization` gives 1.0 with the extensible KV cache (the CUDA default, sized from measured free memory), else 0.92. The docstring's reason for lowering it (memory vLLM does not measure) matches the page.
- 3,696 × 64 = 236,544. 12.63 × 2^30 ÷ 57,344 = 236,491.
- The cache read at 512 tokens: 0.0174 ms.
- Also correct: the new clauses in sections 1, 2 and 5 (the motto), and "at least that many" and "cheap".

Script: <scratch>
