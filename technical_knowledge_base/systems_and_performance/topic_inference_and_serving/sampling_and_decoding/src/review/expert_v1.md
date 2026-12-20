# Lesson 2 (sampling_and_decoding), expert review v1, 2026-12-20

## Errors
1. **"Greedy (temperature 0) 9.72 | 18.12 | 3,191"** and Sources **"this run's greedy figures, 9.72 and 18.12 ms"**. runs/l2_desk.json cost.greedy.c64 median = 18.1149 ms, so it is **18.11**. check_page.py misses it because "18.11" also appears in the JS data.
2. **Section 9 table: "13 to 153", "9 to 245", "18 to 153"**. These are 0-based indices (`first_diff` in l2_runs.py:290). Everywhere else the page counts tokens from 1 ("token 146", seeds "token 14" via l2_numbers.first_diff). They should read **14 to 154, 10 to 246, 19 to 154**.
3. **"Top-p ... needs the probabilities in sorted order and their running sum, which is why it is the expensive cut"**, and Sources **"as vLLM's sort-based code does"**. In 0.35.0, `apply_top_k_top_p` goes to `apply_top_k_top_p_triton` whenever Triton is present: the pivot-based Qrita kernel in v1/sample/ops/topk_topp_triton.py; it does not sort the vocabulary (sorting is only the fallback).
4. **Section 2: "vLLM draws ... (the Gumbel-max trick, Advanced A8), seeded per request and per position"**. The desk log says "Using FlashInfer for top-p & top-k sampling". Requests with top-k/top-p, no seed, no greedy request in the batch and raw logprobs use the fused FlashInfer sampler (v1/worker/gpu/sample/sampler.py:301-317). So the three unseeded answers, and cost rows 2 and 3 of section 5, were not Gumbel draws. Only the seeded runs and the min-p row were. A8's condition also leaves out "some request uses top-k or top-p".
5. **Section 6: "147,124 of the 152,064 rows (every token without a quote mark or a control character)"**. Tokens with no quote, backslash or control byte number 146,899 (my count, tokenizer at a09a354). The other ~225 allowed tokens close the string or escape. The token picked at that very step 8, `",\n`, contains a quote.
6. **Opening: "with the model maker's recommended settings" / "the settings in the 7B's own configuration file, which sections 3 to 5 explain"**. The runs sent T 0.7, top-k 20, top-p 0.8 with repetition_penalty 1.0 (l2_runs.py: NEUTRAL plus seeds), not generation_config's 1.05. Say "its temperature, top-k and top-p (sections 3 and 4)".
7. **Section 1: "vLLM returns at most 20 log-probabilities per token"**. 20 is the default `max_logprobs` (config/model.py:308), which a server can raise (−1 means the whole vocabulary). A8 states it correctly.

## Doubtful but defensible
- **"425 tokens of whitespace"**: the vocabulary has 422 pure-whitespace tokens. The 425 include key starters (`"name` is allowed at step 1).
- **Stop-string hold-back**: the buffer is 0 with include_stop_str_in_output (detokenizer.py:133). So "never sees a stop string" is false for that option, which the lesson's own table uses.
- **Grammar cost**: the 1-user "repeats" sent different prompts (out_len_mean 79/127/198 without a schema, 73/107/172 with one). The "3.6% spread" at 64 users comes from one outlier repeat (12.24 against 11.81 and 11.81).
- **"or alone on a machine with nothing else running"**: this also needs the same prefix-cache and chunked-prefill state. This lesson turned prefix caching off.
- **"each by one bf16 step (at most 0.0078)"**: l2_hf.json stores only the maximum difference and the count, so "one step each" is not shown.
- **A6, Anthropic**: the live Opus 5.5 migration guide now says only "Omit". The 2026-10-21 removal is on the API versions page ("returns a 400 error on every model"). "even at the parameter's default value" and "No other setting replaces it" are in neither copy; cite the versions/migration-2026-10-21 page.
- **auto backend**: it falls back to outlines only for non-Tekken Mistral tokenizers or schema features guidance does not support (sampling_params.py ~1395-1430).

## Checked and correct
- **Recomputed from polar_logits.npy** (my recheck.py): all of sections 1 to 5, including the token-150 penalties, 95/62 positions, 354/359 agreement, padding −5.53..6.53, top scores 18.1..42.3, desk top-20.
- **Runs**: seed differences 26/24/39 and 14; stops; cost deltas; batch invariance (14/14/13, 2,042, 25 ties plus 16, 11, 3,661, 3.3x/1.9x, 1,720); matmul; lesson 0 token 158.
- **Mask and detokenization**: mask walk (7/4/3/1, 99.71/0.28/0.0035/99.57%, 0.49 to 12.7 µs, total 51, median 0.92, 6.7 ms, TTFTs); detok.py (13 tokens, 20 f0 9f, 北极熊 2 tokens, ids 36418/18241).
- **vLLM 0.35.0 source**: processor order and the bias comment, temperature skip, min-p, penalty counts, check_stop, min_tokens, stop buffer, 128-request threshold, generation-config vllm, murmur3 seeding, batch-invariant mode.
- **World and published**: world numbers and Llama 3.1 70B; XGrammar 1,134 to 120 and under 40 µs; llguidance README; Codex 0.2/0.8; R1; OpenAI 100%/<40%; Thinking Machines 80/102.
