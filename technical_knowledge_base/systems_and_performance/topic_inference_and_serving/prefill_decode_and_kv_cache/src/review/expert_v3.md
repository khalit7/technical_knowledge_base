# Expert review v3: lesson 1 (round 3, changes only)

Sources: run JSONs, world files and logs, vLLM 0.35.0, MLPerf v5.1 rules and results. Script: expert_l1/r3_split.py. No GPU.

## Errors

1. Section 4: "at 32,000 tokens the cache is 1.84 of the 15.98 GB read, 12%". Unrounded: 32,000 x 57,344 B = 1.835 GB; 14.141 + 1.835 = 15.976 GB; 11.49%. Only the rounded 1.84/15.98 gives 11.5%. Write "11%" (or "about 11.5%").

## Doubtful but defensible

- MLPerf "both in its Server scenario". Matches the v5.1 rules. However, the v5.1 results label the interactive runs "Scenario Interactive", and the current rules list "Server/Interactive" as one row. published.json's v5.1 note "In v5.1 Interactive is its own scenario" contradicts the page. Suggest: "in the Server scenario's conversational and interactive categories (the v5.1 results list the second as scenario Interactive)". Reword the published.json note to match.
- A1/2 ms aside: 0.59 to 1.40 inside and 0.44 to 2.44 outside are correct as medians of the per-repeat differences. Differences of the JSON's median fields give 0.56 to 1.42 and 0.48 to 2.96 (8,192: 2.96 against 2.44). Say "median over repeats of each difference".
- "So alone, TTFT is a prefill plus about 2 ms". True at 512 tokens (1.96); the sweep gives 1.2 to 3.9 ms. Add "at 512 tokens".
- 8.42 ms. Unrounded: 8.397 + 0.0174 = 8.414, so 8.41 ms; 8.42 is the sum of the rounded parts. 1.31 ms is right. 87% is 86.5%.
- Section 2: "section 4 measures its rise as just the cache's read". Section 4 itself excepts 16,384 (0.2 ms above). Add "within 0.03 ms but at one length".
- Prefill aside: "furthest ahead of the rule (14.6 ms at 160 tokens, where the rule says 9.5)". True relatively (1.55x); in ms the gap is largest at 8,192.
- "132 ms gap is a step that also prefills other users' prompts": stated as fact. It matches a 2,048-token chunked-prefill step (128.0 ms); cite that as the reason.

## Checked and correct

- FlashAttention, main line and aside, matches Dao et al. 2022 (exact attention, tiling into SRAM, online softmax, no N x N matrix in HBM). "Version 2": the desk log says so; FA2 is the fallback on sm_120.
- The cached-KV clause is correct.
- Toy aside: 10.58/0.16/0.50 ms and the method match l1_toy_parts.json; 704.6 MB / 1,684 GB/s = 0.418 ms, so 25x.
- H200: 2.68 is 2.7; 2.95 ms, 339 tok/s, 2.85x, 4.48x; labels correct.
- MLPerf: 2,000/200 and 450/40 ms. bf16: 8 bits of precision, 7 stored.
- 118 and 94 are as given in hardware lesson 4. 1.33 and 1.31 are right. Rule at 160 tokens: 9.46.
- Decode attention: 401,408 FLOP/token, 0.21 and 12.85 GFLOP, 0.058 ms. CUDA graphs are in the log.
- 64-token blocks: 3,696 x 64 = 236,544; the room is committed at start-up (log).
- Memory aside sums to 1.31 GiB. API server and engine core are the two processes in the log. 1.12 and 0.84 ms are right.
