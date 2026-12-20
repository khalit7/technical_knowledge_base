# Lesson 1 plan: Generating text: prefill, decode and the KV cache

Course: `../../src/course.md` (row 1). World: `../../src/world/README.md`. Runs: `runs/l1_toy.json`, `runs/l1_vllm.json` (this page), world `numbers.json`.
Slogan: "Prefill is a matmul; decode is a memory read."

## Opening
- Where we are: lesson 0 traced one request on the desk: front end 1.96 ms, prefill 33.1 ms for 512 tokens, 255 decode steps of 9.73 ms; a step reads 14.14 GB (floor 8.40 ms). It took two facts on trust: prefill handles 512 tokens for the price of a few; a decode step only adds the newest token because "earlier passes keep" something.
- Puzzle (desk and toy): the 512-token prompt costs 33.1 ms, 0.065 ms a token; each answer token 9.73 ms, 150 times more. The course's toy server, built by hand in PyTorch, without its cache spends 117 ms on the token at position 8,192, with it 14.3 ms. Why is a prompt token 150 times cheaper than an answer token, what does the model keep between steps, and what does keeping it cost in memory?
- At the end: write the generation loop with and without a cache; predict a prefill's time for any prompt length and a decode step's for any context on the desk; compute a model's KV bytes per token and how many users' caches fit on a card; read TTFT, TPOT and ITL from a benchmark or an engine and know which one a promise is about.
- Core ideas (6): autoregressive generation; the KV cache; prefill (compute-bound); decode (memory-bound); KV cache size; latency metrics: TTFT, TPOT, ITL.
- You need: lesson 0; hardware lesson 4 (the roofline); The transformer from zero (attention: queries, keys, values).

## 1. Autoregressive generation: why does each token cost more the longer the text gets?
- Def: generating one token at a time, each predicted by a forward pass over all tokens so far, then appended.
- Instance: toy server introduced (guest 0.5B, plain PyTorch, world `toy/`). `s1_no_cache.py` quoted: the whole sequence every step. Step at position n (runs/l1_toy.json, median of 3): 64: 6.25 ms; 256: 6.49; 512: 8.37; 1,024: 11.5; 2,048: 19.0; 4,096: 41.7; 8,192: 117. Flat at first: the 0.5B is overhead-bound (hardware lesson 4), about 6.2 ms whatever it computes. Whole answer 512 + 256: 2.30 s.
- Idea: every step recomputes, for every earlier token, what the last step already computed. Count: 512 + 256 request: 163,712 token-passes against 767.
- Formula: positions processed without a cache = sum over steps of (P + t) = N P + N(N-1)/2.
- Wrong idea: "the model needs the text again every step"; it needs each earlier token's keys and values, not a recomputation.
- Check: total token-passes for 512 + 256 (answer 163,712 vs 767; 213 times).
- Recap; next: which part of the recomputation is identical every step?

## 2. The KV cache: what does the model have to remember?
- Def: per token, per attention layer, its key and value vectors, kept in GPU memory; a step computes Q, K, V only for the newest token, appends K and V, attends over all kept ones.
- Instance: `s2_kv_cache.py` and `GrowingCache.update` quoted. With the cache the toy's step is 6.24 ms from 64 to 1,024 positions, 6.99 at 2,048, 9.40 at 4,096, 14.3 at 8,192 (vs 117). Whole answer 1.60 s vs 2.30 s. The long-context rise: each step reads the whole cache for attention, and the toy copies it every step (torch.cat) and repeats its 2 key-value heads to 14 (repeat_interleave): not timed apart.
- Why valid (aside): causal masking: position i's input to every layer depends on tokens up to i only, so its K and V never change; only the newest position's output is needed, so only its query.
- Same output: float32 token for token equal (world toy test); bf16 differs after a few tokens on random prompts (aside: different arithmetic, rounding; world test 5 of 6 equal on chat prompts).
- Wrong idea: "the cache stores the past tokens or outputs"; it stores per-layer keys and values, 12 KiB a token for the 0.5B against a 4-byte id.
- Check: in a decode step, which vectors are computed for the newest token and which are read?
- At scale: every engine; DeepSeek keeps caches on disk across requests (56.3% hits), lesson 4.
- Recap; next: so the prompt is one pass and each answer token one pass: why is the one pass over 512 tokens only 3.4 times a one-token pass?

## 3. Prefill: why is a prompt token so cheap?
- Def: the first pass over all prompt tokens at once, filling the cache and giving the first token; with enough tokens it is compute-bound.
- Instance: desk sweep (runs/l1_vllm.json, vLLM's request_prefill_time histogram, max_tokens 1, 8 requests x 3 repeats): 1: 10.2 ms; 64: 11.2; 128: 12.8; 256: 18.2; 512: 32.8 (this run; canonical 33.1 used in the text); 1,024: 64.9; 2,048: 128.0; 4,096: 265.5; 8,192: 568.1. Log-log figure with the step-cost rule's line.
- Idea: each weight matrix multiplies an n-row matrix; one read, n uses. Below about 142 tokens the read sets the time (about 10 to 13 ms: the read plus overhead); above, arithmetic: 0.059 ms a token at 220.7 TFLOP/s. At 512: 6.68 TFLOP in 33.1 ms = 202 TFLOP/s, 92% of the card's best.
- Rule vs measured (rule 3): at 512 the rule says 30.2 ms, measured 33.1: rule explains 91%; attention's arithmetic is 0.05 TFLOP (under 1%), the rest overhead and kernels below peak, not split. At 8,192 attention's arithmetic is 13.5 TFLOP, 12% of the total.
- Formula: prefill time ≈ max(14.14 GB / 1,684 GB/s, n x 13.05 GFLOP / 220.7 TFLOP/s) + overhead. Intensity about n FLOPs per byte (hardware lesson 4), ridge 131.
- Wrong idea: "TTFT grows in proportion to the prompt": flat to about 140 tokens, then linear, then a little faster (attention).
- Check: predict 4,096: 4,096 x 0.059 = 242 ms; measured 266 ms.
- Aside: no cache on the desk: token k would be a prefill of 512 + k tokens; 768-token pass 48.9 ms; the 256-token answer about 10 s instead of 2.5 (estimate from measured prefills).
- Aside: prompts over 2,048 tokens are prefilled in pieces of 2,048 per step (vLLM's token budget; lesson 3 and 5).
- At scale: H200 ridge for bf16, 989.5 / 4.8 = 206 tokens.
- Recap; next: why can a one-token pass not be cheaper?

## 4. Decode: why does every answer token cost a whole read?
- Def: one pass for the newest token, reading every multiplied weight and the request's whole cache; at one user memory-bound.
- Instance: 14.14 GB and 14.14 GFLOP per step, intensity 1; floor 8.40, measured 9.73 (86%); 1.45 TFLOP/s, 0.66% of the card's rate, against prefill's 202: 139 times.
- Slogan: "Prefill is a matmul; decode is a memory read."
- Context growth: TPOT 9.71 (128), 9.73 (1,024), 9.82 (4,096), 9.98 (8,192), 10.46 (16,384), 10.83 (32,000). Cache read at 32,000: 1.835 GB, 1.09 ms: the rule explains 1.09 of the 1.12 ms rise; at 16,384 0.56 of 0.75 ms (the rest attention's own kernel; not split).
- Formula: decode step ≈ max((14.14 GB + context x 57,344 B) / 1,684 GB/s, 14.14 GFLOP / 220.7 TFLOP/s) + overhead.
- Wrong idea: "decode is slow because of attention over the long context"; at 512 the cache is 29 MB, 0.2% of the read.
- Check: context at which one request's cache read equals the weights' read: 246,600 tokens, beyond the 7B's 32,768 limit.
- At scale: H200 4.8 TB/s: the 7B's floor 2.95 ms (calc).
- Recap; next: the cache is cheap to read for one user; what does it cost in memory?

## 5. KV cache size: how much memory does each user's cache take?
- Def: bytes per token = 2 x layers x KV heads x head size x bytes per number; times the tokens held.
- Instance: 7B 57,344 B (56 KiB); 0.5B 12,288 B (checked on the toy's tensors: 6,291,456 B after 512 tokens). Per request 768 tokens 42 MiB; 4,096: 224 MiB; 32,768: 1.75 GiB. Desk memory: 31.84 GiB card, vLLM may use 90% (28.66 GiB): weights 14.28 GiB, the cache 12.63 GiB = 236,544 tokens (this run's log; world vllm.sweep.server.kv_tokens). 64 users x 4,096 = 262,144 tokens = 14.0 GiB: does not fit; 57 do.
- GQA: 28 query heads share 4 KV heads; one KV head per query head would be 7 times: 392 KiB a token, 64 x 4,096 = 98 GiB. Owner: attention variants page.
- Wrong idea: "the cache grows with the parameter count"; it grows with layers x KV heads x head size: Llama 3.1 70B 320 KiB, DeepSeek-V3 (671B) 68.6 KiB.
- Check: Qwen2.5-14B (48 layers, 8 KV heads of 128): 192 KiB.
- Multi-turn aside: each turn resends the conversation and prefills it again unless lesson 4's prefix cache; context limit 32,768 tokens.
- At scale: Llama 3.1 70B, 128K context = 40 GiB.
- Recap; next: how are the two times reported?

## 6. TTFT, TPOT and ITL: what exactly do engines and benchmarks report?
- Def: TTFT per request, send to first token; TPOT per request, (E2E - TTFT)/(n - 1); ITL each gap between streamed chunks; statistics over requests (TTFT, TPOT) or over gaps (ITL).
- Instance: desk one user: client TTFT 35.1 ms; vLLM's own TTFT 34.3 (from arrival at the server); prefill 33.1; TPOT 9.73; ITL median 9.73, p99 10.0. 64 users (world sweep): TPOT median 18.3, p99 19.5; ITL median 12.1, p99 132.
- Where: `vllm bench serve` (client: ttft, tpot, itl, e2el); vLLM /metrics histograms; MLPerf limits (p99 TTFT and TPOT).
- Wrong idea: "TPOT is the gap between tokens": an average per request; stalls show in ITL.
- Check: TPOT from a timeline with a stall.
- At scale: MLPerf Interactive limits for llama2-70b: 450 ms and 40 ms.
- Recap.

## Summary for later
Puzzle answered table; 6 ideas; formulas (positions without cache, KV bytes, prefill time, decode step, TPOT, KV per request); prefill vs decode table; terms; the request timeline lit on prefill and decode. What is still broken: each step picks the likeliest token (argmax) on trust: lesson 2; at one user decode leaves 99% of the arithmetic idle: lesson 3.

## Advanced
A1 the runs in full; A2 attention's arithmetic; A3 why the bf16 outputs part; A4 the old root's Llama 3.1 70B example re-derived (prefill on an H200, decode floor, 320 KiB, 128K = 40 GiB, 100 users x 4K = 125 GiB, the "141 conversations" correction); A5 the metric definitions in vLLM 0.35.0's source; A6 ways to make the cache smaller, each with its owner.

## Terms and symbols (where defined)
autoregressive generation (1), toy server, the 0.5B (1), overhead-bound (1), position (1), key, value, query (2), KV cache (2), causal mask (2 aside), prefill (3), compute-bound (3), arithmetic intensity (3), ridge point (3), token budget (3 aside), decode step (4), memory-bound (4), context (4), KV bytes per token (5), KV heads, head size, GQA (5), KiB, GiB (5), TTFT (6), TPOT (6), ITL (6), E2E (6), percentile, p99 (6), n (number of answer tokens, 6), P, N (1).
