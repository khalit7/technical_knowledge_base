# Lesson 6 (vLLM), expert review v1

No GPU, no server: run JSONs, start-up logs, vLLM 0.35.0 (`venv_fast`), FA at the pinned 1b32c5c (`build/fa-src`). Scripts: `review_work/expert_l6/`.

## Errors

1. **"a step that mixes prompts with a full batch pays about 24.6 ms once"**, and the summary formula "+ 24.6 if the step carries a prompt". The cost is not fixed. It grows with the KV tokens the batch holds. Default server, mixed steps, the cost over a decode-only step by cached tokens: 0 to 40k cached tokens, -0.8 ms; 40k to 80k, 6.9; 80k to 120k, 14.2; 120k to 160k, 20.8; above 160k, 25.6. Fit: 17.6 ms per 100k cached tokens; a decode-only step's KV term is 3.9 (one cache read). Triton: 0.3 to 2.3 ms in every bin. The 24.6 ms holds for this workload's roughly 150k cached tokens (64% of the cache). Fix: "about 0.18 ms per 1,000 cached tokens of the decoding batch; 24.6 ms here". "the fixed price appears only when a prompt shares a step with a full batch" should say "a batch with a lot of cached context".
2. **Mechanism: "Likely, not measured", cited from a vLLM comment (flash_attn.py L700 to L705).** The rule itself is in FA2's own source: `csrc/flash_attn/flash_api.cpp` L647 to L653 in `mha_varlen_fwd`. `seqlenq_ngroups_swapped = max_seqlen_q == 1 && num_heads > num_heads_k && no window...` reshapes the 7 query heads of each KV head into one tile. vLLM makes one `varlen_fwd` call per layer for the whole step, with `max_seqlen_q` = the longest query, so one prompt turns the packing off for every request. Point 1 agrees: about 4.5 extra cache reads of a possible 6. Cite flash_api.cpp, and keep "not traced".
3. **"random arrivals at 18 a second get 15.3 requests a second instead of 13.9"** (Triton). The Triton server keeps up with 18 a second. Its batch never passes 231; TTFT median 161 ms against 325, p99 0.38 s against 3.5. So 15.3 is the arrival schedule minus fill and drain, not a ceiling, and the setup's "more than the desk can serve, so once the batch fills it stays full" is false for Triton. Fix: say that Triton keeps up at 18 a second, and compare ceilings with the closed loop (17.7 against 16.3).

## Doubtful but defensible

- "once the batch fills it stays full" (FA2): it is full for only 15.2 s of a 38.8 s run (232 of 977 steps). A 540-request run at 18 a second cannot report much above about 15 requests a second even with no queue, so 13.9 against 16.3 overstates the gap. In the full window: 13.9 prompts and 15.2 answers a second, which agrees with the model's 14.5.
- The closed loop's 4.4 prompts per step comes from all 256 users starting together, with identical lengths and only 2 requests per user (no steady state: 12.6 prompts against 21.2 answers a second in the full window). With varied answer lengths the bunching fades. Say so where "requests finish in bunches" is explained.
- The start-up log says "Using Transformers modeling backend", TransformersForCausalLM (registry.py L820 maps Qwen2ForCausalLM there in 0.35.0). The page never says the desk's model code is the Transformers backend.
- Not checked online: v0.35.0 release notes, the A + DP + N count, the tuning-guide quotes.

## Checked and correct

- The fit: n=775, a=-0.14, b=0.0992, c×512=30.0, m=24.6, error 0.49 ms. The other servers: piecewise 24.6, wide 24.4, eager 23.9, noasync 24.0 ("under 1 ms" holds), Triton 1.6. Predictions 60.9/68.9/79.9 ms and 16.4/14.5/12.5 a second. The wide server did capture piecewise graphs up to 2,048 tokens (log: 31 sizes). Default: 51 and 35 sizes, 3 s, 0.37 GiB.
- First log-probability request: 7 starts (2 with log-probabilities first), 83.1 to 88.6 ms extra (median 84.5); 116.6/33.5 ms; the CPU call takes 78.8 ms, then 0.007. get_leading_space_marker L66 runs `json.loads(backend.to_str())` and caches per tokenizer; L143; logprobs.py L162/L173. TTFT is stamped at `IterationStats()` creation (async_llm.py L911, stats.py L504/L550), applied at output_processor L811, before the log-probabilities (L868). Correct.
- Async 4%/7%/5%, scheduler L819 and L1073, core.py lines, graph savings, the default tiers (arg_utils L3005 to L3072, A100 and GB10 excluded), SM100 8,192, backends +12%, 3,072 blocks, the check answers.
