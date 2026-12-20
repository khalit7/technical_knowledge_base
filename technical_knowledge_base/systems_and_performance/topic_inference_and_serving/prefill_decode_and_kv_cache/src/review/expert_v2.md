# Expert review v2: lesson 1 (round 2, changes only)

Sources: the v1/v2 diff, the Advanced tab, the run JSONs, published.json, vLLM 0.35.0 source, hardware lessons 0 and 4. No GPU.

## Errors

1. A1: "the client's TTFT (1.1 to 4.4 ms more: outside vLLM's clock, the HTTP handling and the token's way back, not split)". The 1.06 to 4.38 ms is client TTFT minus vLLM's prefill time, so it includes vLLM's own pre-queue and post-prefill time (server TTFT - queue - prefill = 0.56 to 1.42 ms in l1_vllm.json, 0.70 of the 1.53 at 512). This contradicts section 6's split. Fix: "partly inside vLLM's clock (arrival to queue, core to front end) and partly outside it (HTTP handling, the stream to the client)".
2. Section 4 At scale, H200: "2.9 times the bench ... its arithmetic is 4.5 times the bench's". Only section 3's box got the peak/measured label. These ratios set datasheet peaks (4.8 TB/s, 989.5) against the bench's measured 1,684 GB/s and 220.7 TFLOP/s. Label them; peak against peak (1,792 GB/s) the bandwidth ratio is 2.7.
3. Section 6, MLPerf: "in its Server scenario (its conversational category), and 450 ms and 40 ms ... in its Interactive category". Both limits apply in the Server scenario; the categories differ (published.json: interactive throughput is "server scenario under TTFT 450 ms"). Reword: "in the Server scenario: 2,000 ms and 200 ms for its conversational category, 450 ms and 40 ms for its interactive one". Fix published.json's "Interactive scenario" too.

## Doubtful but defensible

- Section 6: "The engine's own TTFT is 1.1 ms more than its queue plus prefill: the hop from the API server to the engine core and the token's way back". In 0.35, arrival_time = time.time() comes before render_prompts, tokenize_prompts and process_for_engine (renderers/base.py 1469 to 1486). The API server's own input processing is therefore inside the 1.1 ms; it is small here because ids are sent. Add "the API server's preparing of the request".
- "8 bits of mantissa": bf16 stores 7 bits of mantissa, with 8 bits of precision counting the implicit bit. Say "8 bits of precision".
- "the hardware course's lesson 4 rounds the same count to about 100". That lesson itself gives 118 for the 7B and 94 for the 0.5B, and uses "about 100" for both. Say that instead.

## Checked and correct

- TTFT: stats.py first_token_latency = front-end iteration_timestamp - arrival_time. 0.84 ms and 1.1 ms recomputed.
- 2.5 ms, 1.1%, 3.4x, 3.2x.
- Attention term: 61.0 ms at 8,192, total 545.4. Shares 0.8% and 11.2%.
- Toy: 705 MB repeated is 0.42 ms, so 10.6 ms is 25x. 1.08 ms at 512.
- 14.28 GiB = 15.33 GB; 1.09 GB table; 0.10 GB unexplained, as stated. 1.31 GiB; 57,344 B; 16,384 at 0.75 against 0.55 ms.
- 767; GQA 14/2; rotary; prefix caching default; lesson 0's 5.77 ms is Hugging Face with a static cache.
- DeepSeek "about one pass"; H200 989.5 = 1,979/2; summarize (serve_lib.py 606).
- s1 block matches toy/s1_no_cache.py with out = [] and "...".
