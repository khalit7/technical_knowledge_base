# Expert review v1: lesson 1

Scripts: <scratch> (recompute.py; run_blocks.py ran s1/s2 on CPU: float32 cached == uncached, bf16 12,288 B/token). No GPU.

## Errors

1. Sec. 6: "time outside the engine's clock (the HTTP server and the trip to the engine's process)". A1 says the same, and the source aside says "arrival at the engine". In vLLM 0.35, arrival_time is stamped in the API-server process when the request is rendered (renderers/base.py `arrival_time = time.time()`, via v1/engine/input_processor.py). So the hop to EngineCore is inside the 34.3 ms. The 0.84 ms outside it is HTTP parsing, plus the token's way back (output processing, SSE).
2. Sec. 5: "A conversation's cache also lives only as long as its request". The desk runs with prefix caching on (log enable_prefix_caching=True; the page's own sources agree). Freed blocks stay reusable until evicted; say so.
3. Sec. 6: "1.2 ms more than its queue plus prefill". 34.264 - 0.005 - 33.143 = 1.1 ms.
4. A1: "1.3 to 4.4 ms more". l1_vllm.json gives 1.06 (192 tokens) to 4.38, so 1.1 to 4.4.
5. Sec. 3: "grows by 2.6 ms from 1 to 128 tokens". 12.763 - 10.219 = 2.5 ms.
6. Sec. 2 aside: "token i's row of the input table plus its position". Qwen2.5 adds no position vector; RoPE rotates q and k in every layer (toy model.py).
7. Opening and Summary: "predict ... a prefill of any length (the longer of 8.40 ms and 0.059 ms per token, plus a few ms)". At 8,192 tokens the rule is 84 ms short (15%), at 4,096 23 ms. Include the attention term (2 x 28 x 3,584 x n^2, which gives 545 ms against 568 measured) or limit the claim to about 2k tokens.
8. Sec. 6 sources: "serve_lib.py, function metrics". That is the Prometheus scraper; the definitions are in `summarize`. Its TPOT divides by (out_len - tokens in the first chunk), which equals vLLM's only with 1-token chunks (true here).
9. Nits:
   - "agrees within 1%": the difference is 1.1%.
   - The s1 block, "comments as in the file", silently drops `out = []` and the eos test, while s2 marks its cuts with "...".

## Doubtful but defensible

- Toy attention, 10.6 ms at 8,192 tokens, presented as reading the cache. The repeated K/V is 705 MB (100 MB before the repeat), 0.42 ms (0.06 ms) at 1,684 GB/s. The time is about 25x the read: the explicit bool mask and the one-row SDPA kernel, not bytes. Say so where the page contrasts it with the desk.
- DeepSeek: "each answer token needed a forward pass of its own". The V3 report (sec. 5.4.3) describes MTP speculative decoding at 85 to 90% acceptance. Day 6 is silent on production, so soften to "about one pass per token".
- H200: datasheet peaks (4.8 TB/s; 989.5 = the sparse 1,979 halved) compared with bench measurements. "2.9x" and "4.5x" mix peak and measured; label them.
- Memory split: the log keeps 0.57 GiB for activations (0.53 at peak). Part of the "0.16 left over" is that reservation.
- "bf16 (about 3 significant digits)": it has 8 bits of precision, about 2.4 decimal digits.
- MLPerf "conversational scenario": the rules say category; the scenario is Server.
- A7 vendor numbers (Cohere, Inferact, Cerebras) are not in published.json. Cohere's and Inferact's lines name no model.

## Checked and correct

- 7B arithmetic: 13.05/14.14 GFLOP, 14.14 GB, 8.397 ms, crossing 142, ridge 131, 0.92n.
- KV per token: 56/12/192/392 KiB.
- Positions: 163,712 against 767 (213x), and 750x.
- Prefill and decode rates, attention FLOPs, context rises, 246,600 tokens.
- Capacity: 236,544 tokens = 12.63 GiB; 57/8 users; 14.0/98/12.3 GiB; 7.22.
- 14B: 16 users.
- Llama 70B: 70.55B, 139 GB, 29 ms, 320 KiB, 40/125 GiB; A4.
- DeepSeek: MLA 68.6 KiB; 608/342/168B tokens.
- H200: 206, 223, 2.95 ms.
- MLPerf limits.
- E2E 2,516 ms; 10.4 s without a cache; about 7,200 tokens.
- Every table against l1_toy*.json, l1_vllm.json and numbers.json.
- Server: vLLM 0.35.0, FA2 (log; auto also picks FLASH_ATTN), zero prefix hits, 2,048 default budget (arg_utils.py, under 70 GiB).
- Metric definitions (serve.py, stats.py), toy_test.json, code blocks.
