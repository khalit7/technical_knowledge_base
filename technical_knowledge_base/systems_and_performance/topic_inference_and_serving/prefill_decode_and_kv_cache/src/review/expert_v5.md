# Lesson 1, expert review round 5 (changes since round 4 only)

## Errors

None in the changed text. Every new number traces to its source and recomputes.

## Doubtful but defensible

1. Section 5, "every stored weight, the input table and about 0.1 GB more, itemised in a closed aside below". The input table is itself a stored weight, so this counts it twice. The aside also leaves the 0.1 GB unsplit ("not split here"). Suggest: "the 14.14 GB each step multiplies by, the 1.09 GB input table and about 0.1 GB not split here".
2. Aside "Why is one gap 132 ms?": one step in 15.5 (6.5%) against about 5% from the TPOT medians. Both hold. My desk-level check confirms 1 in 15.5: 12.48 req/s × 512 ÷ 1,984 = 3.22 long steps/s, against 3,196 ÷ 64 = 49.9 steps/s; time check 46.7 × 12.1 + 3.22 × 132 = 990 ms per second. Per request the share is lower because long steps before a request's own prefill land in its TTFT, not its TPOT. The TTFT p99 of 2,117 ms is about 16 full steps: the first wave of 64 prompts. One optional clause would say this.
3. "Both say a shared read of the weights is nearly free": too strong for lesson 0's 2.5 times, since lesson 0 names three costs that grow with the batch. Suggest "cheap".
4. "a step often finds that many waiting": waves of up to 64 arrive together, so "at least that many" is more exact.

## Checked and correct

- vLLM 0.35.0 `config/cache.py`: `gpu_memory_utilization` defaults to None. It resolves to 1.0 with the extensible KV cache (on by default on CUDA), sized from memory free after CUDA-graph capture, and 0.92 otherwise. The reasons it gives to set it lower are memory vLLM does not measure, such as other processes. The page's clause is accurate.
- `arg_utils.py`: the default budget is 2,048 tokens below 70 GiB. The v1 scheduler charges running decodes to `token_budget` before waiting requests, so 64 + 1,984 is right.
- vllm_sweep.json: 512 in, 256 out. TPOT 18.33 / 19.54 ms; ITL 12.09 / 132.17 ms, max 136.3, never 142.
- l1_vllm.json: 128.05 ms at 2,048 tokens; 568.11 ÷ 4 = 142.0. Ratios 1.503, 1.520 and 1.546 at 96, 128 and 160 tokens, then 1.303 at 192, so 96 to 160 at 1.50 to 1.55 holds. The rise is 2.54 ms. TTFT − prefill: 1.53 ms (sweep) and 1.96 ms (numbers.json).
- 9.728 − 8.414 = 1.314; 9.728 − 8.397 = 1.331; 86.5%. No 8.42 or 1.32 remains.
- Lesson 3 l3.json: 9.710 and 11.242 ms in the same run, ratio 1.158. The setup is 32 + 512 tokens, so the mean context is 288. 64 × 352 × 57,344 B ÷ 1,684 GB/s = 0.77 ms, against 0.85 ms measured.
- Lesson 0: 7.77 s (naive_hf uniform64) against 3.10 s (38.6 + 255 × 11.99 ms), both through `generate()`.
- Weights: 7,615,616,512 parameters × 2 bytes = 15.23 GB, less the 1.09 GB input table = 14.14 GB. 14.28 GiB = 15.33 GB.
- Section 1: the toy is flat at about 6.2 ms up to 256 tokens, then 8.37 ms at 512 and rising. The cause given is fair.
