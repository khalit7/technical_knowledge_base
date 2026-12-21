# Lesson 4 expert review v3 (round 3: changes only)

Diffed text_v2 against text_v3 and read the Advanced example. CPU only: no GPU, no server. My scripts are in <review dir>/expert_l4/: r3_wave292.py (per-request timings) and r3_sim292.py (a step simulation of the 292 wave under vLLM 0.35's rules).

## Errors

1. **Section 4:** "within about 10 steps of one another ... so it waits until the first others finish, 63 positions later: 63 x 29.1 ms ... = 1.83 s". This contradicts itself. The first others were admitted up to 10 steps earlier, so they finish about 54 steps after the preemption. Simulated: preempted at step 651, first other done at 704. Measured: the others finish 20.99 to 21.21 s, about 8 steps apart. The 1.83 s matches the measured 1.77 s only because a second error cancels the first. Late in the answer a step takes about 32 ms, not the whole-answer median of 29.1 (gaps320 streams: 31.8 ms at positions 600 to 640, 26 ms early on). Fix: "the first others, admitted up to 10 steps earlier, finish about 54 steps later; at about 32 ms a step this late in the answer, about 1.7 s (calculated)". The 0.52 s is right: 54 steps alone x 9.71 ms (simulated 767 - 713).
2. **Desk card (minor):** "28.22 - 15.04 - 0.57 = 12.61 GiB ... (the logged figures are rounded)". vLLM 0.35's measure_kv_cache_bytes (extensible_kv_cache.py) subtracts 30.71 - 15.67 - 0.05 = 14.99. The 0.05 GiB is already committed to the KV cache, yet the 15.04 counts it as in use. The budget is 28.22 - 14.99 - 0.57 = 12.66, cut to whole physically mapped blocks: 3,696, 12.63. Say that instead of "rounded". At cap 512 on the same basis, memory outside the cache rose 0.18 GiB, not the profiling line's 0.16. The 0.65 total is right.

## Doubtful but defensible

- "133 x 16 = 2,128 blocks, 57.6%": the gauge's peak is 0.5716 x 3,695 = 2,112 blocks (132 x 16), 57.2%. New requests hold 15 blocks.
- **The 23.4 to 28.3 ms rise:** the two numbers come from two server starts (l4_fit 19:16, l4_fit2 22:20). The compute-roof share should use the batch vLLM actually runs: its CUDA graph sizes step by 16 above 256, so 280 runs as 288. That gives 12.5%, about 26.3 ms, not 9%.
- **Section 6,** "a band that falls between 232 and 240": this is inferred from seeing no partial hit, so label it. The mechanism holds: B frees in reverse, so prefix block 31 goes first and block 0 last, within 32 blocks.
- "The card has 31.36 GiB": that is CUDA's reported total, not the nominal 32 GB.

## Checked and correct

- **Free queue (block_pool.free_blocks, prepend_n/append_n, popleft_n; venv_fast identical to venv):** unnamed blocks go to the front, named to the back, so eviction is LRU. Blocks are freed in reverse. A hit removes a block from the queue. The preempted request's 11 named blocks survive, and its hit is capped at 704 tokens, so one token is computed.
- **Section 2 steps and figure (stack free list, `free += table[::-1]`):** B fills after 24 steps and takes 4; A takes 5, 18 steps later. C, 110 tokens, takes 6 and 7, then block 0. Every frame's fills are consistent.
- **Memory:** 31.36 - 15.67 - 0.65 = 15.04. 7.62 B x 2 B = 14.18 GiB, plus 0.10. 15.23 - 1.09 = 14.14 GB. Cap 512: 1.04 against 0.57.
- **H200:** (54 GB - 1,000 x 327,680 B) / (1,300 x 327,680 B) = 126.0. 54 GB / 719 MiB = 71.6.
- **Section 4:** 18,688 / 2,048 gives 10 admission steps (simulated 10). The preempted request is the last admitted. 0.52 s in all three repeats (520, 517, 518 ms). 0.568 s. 10,490. "Inferred" labels present.
- **Section 6:** gauges 128/129, 133 at most, 248 waiting. C hit 2,048 tokens or 0 at every filler size. 2 and 3 repeats, which agree.
- **Opening and section 1:** 554.3. 307 against 308. Orca's three reservation rules, 20.4 to 38.2%. 97.5%.
