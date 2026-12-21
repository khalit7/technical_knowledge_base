# Lesson 4 expert review v2 (round 2: changes only)

Read text_v2 (= index.html, 23:25) and Advanced. CPU only, no GPU or server.

## Errors

1. **Advanced, running example:** "room for about 141 conversations on average (... the shared system prompt stored once; about 71 at full length". 141 checks ((54 - 0.33) GB / (1,150 x 327,680 B) = 142). But 71 is 54 GB / 719 MiB, with nothing shared. At full length with the prompt shared it is (54 - 0.33) GB / (1,300 x 327,680 B) = 126. Fix: "about 126 at full length; about 71 if nothing were shared".
2. **Section 3, working memory:** "12.63 GiB after the weights (14.28 GiB) and vLLM's working memory (0.25 ..., 0.53 ..., 0.37 ...)". These add to 28.22 - 14.28 - 1.15 = 12.79, not 12.63. vLLM 0.35 sizes the cache after warmup: the srv_l4 logs (extensible_kv_cache.py) say "0.57 GiB kept for transient activations (0.53 allocated at peak, 0.57 torch reservation growth); 3696 blocks (12.63 GiB)", and 28.22 - 15.04 in use after warmup - 0.57 = 12.61. The cap-512 claim "activations growing from 0.53 to 1.04 GiB" explains only part of the 0.65 GiB drop: kept activations rose 0.47, and non-PyTorch memory rose 0.16 (consumed 14.53 to 14.69). Fix: cite the after-warmup line or name both causes.

## Doubtful

- Section 6: "about 128 running at once ... calculated and not measured". It was measured: l4_evict.json gauges show running median 128 to 129 and max 133; 133 x 16 = 2,128 blocks = 57.6%. Cite it as the check.
- Section 4: 0.61 s calculated against "0.57 s longer" (the wave difference, 0.568, correct). The preempted request itself ended 0.52 s after the last other one (per_request e2e, 3 repeats). It resumes as the first others finish.
- "more than twice lesson 3's 4,128 ... because ... 64-token prompts": plausible, since the 256-wave does 10,490 tok/s, so concurrency is not the cause. But it is inferred: label it.
- "vLLM hands out the named free block that was freed longest ago first" reads as named blocks being preferred. The aside is right.

## Checked and correct

- **Wave of 292 (vLLM 0.35 source):** 291 blocks free, so the newest is preempted; its 11 named blocks are untouched; on resume it hits 11 blocks and computes 1 token. 63 x 29.12 ms = 1.83 s against the 1.77 s pause. Resumed hits are kept out of the metrics. The swap reasoning holds.
- **Measured numbers:** 9.713 ms, 23.4 and 28.3 ms, 9,671, 9,451 and 8,754 tokens/s, 17.5%.
- **Section 2:** the code and its padding match paged_cache.py and paged_engine.py. The control shows 256/256 identical; 121 + 84 = 205 changed answers.
- **Prefix:** 2,056 shared tokens and the 8 after the last full block are right (tokenizer); my round-1 "2,057" was wrong.
- **At scale:** 72.66, 71.6 and 70.6 GB; 6.44 M tokens; 786 users.
- **Published sources:** Orca, 2-4 times, the NVLink-C2C label, 54 GB.
