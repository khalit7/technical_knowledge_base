# Lesson 4 expert review v4 (round 4: changes only)

I diffed v3 against v4 and checked the changes against the run JSONs, the l4_fit2 log and vLLM 0.35.0's source. CPU only, no server. Script: <review dir>/expert_l4/r4_check.py.

## Errors

1. **Desk card aside:** "28.22 - 14.99 - 0.57 = 12.66 GiB, cut down to the whole blocks that fit: 3,696 blocks, 12.63 GiB." A block is 3.5 MiB (64 x 56 KiB), so 12.66 GiB holds 3,703 whole blocks, not 3,696. In extensible_kv_cache.py, blocks_within() and physical_bytes_for() map each of the 28 layers in 2 MiB granules, and a layer's block is 128 KiB, so the granule is 16 blocks. 3,703 blocks would need 28 x 232 x 2 MiB = 12.69 GiB > 12.66, so the count drops to 3,696 = 231 x 16. Fix: "cut down to what fits when each layer's memory is mapped in 2 MiB pieces (16 blocks): 3,696 blocks, 12.63 GiB". Same for cap 512's "cut to 3,504 whole blocks" (whole blocks: 3,513).
2. **Desk card aside:** "Lessons 0 to 3's 14.14 GB is smaller because it leaves out the 1.09 GB input table ... and counts in GB (10^9 bytes), not GiB (2^30)." The unit runs the wrong way: the same bytes are a larger number in GB, so GB cannot make 14.14 smaller. 14.14 GB is 13.17 GiB; the 1.11 GiB gap to 14.28 is the input table (1.02 GiB) plus the log's 0.10 GiB. Fix: "... leaves out the 1.09 GB input table, which a step only looks up; in GiB it is 13.17, and 13.17 + 1.02 + 0.10 = 14.28."

## Doubtful but defensible

- **Opening and section 3:** "a larger cap keeps more memory for activations, so the room shrinks". That covers 0.47 of the 0.65 GiB; the other 0.18 is the engine's memory outside the cache (15.17 against 14.99). Consider "for activations and buffers".
- **Section 4 main line:** "about 32 ms". The aside says 31.4 ms (median; mean 32.5), giving 1.70 s; "about 31 ms" would match. 1.7 s holds either way.
- **Section 6, "132 requests of 16":** 2,112 = 132 x 16, but the mix at the peak is not logged; "about 132" is safer.

## Checked and correct

- **Memory accounting:** 30.71 - 15.67 - 0.05 = 14.99. The min() with headroom less the 1 GiB margin does not bind (14.72 > 13.23). At cap 512: 30.71 - 15.49 - 0.05 = 15.17, a rise of 0.18. 28.22 - 15.17 - 1.04 = 12.01. 0.47 + 0.18 = 0.65 = 12.63 - 11.98.
- **Section 4 main line and aside:**
  - The steps: 18,688 prompt tokens, 10 admission steps; position 704 is the 641st answer token; preempted at about step 650, first others done at 704: 54 steps.
  - The gaps: 31.4 ms median at positions 600 to 700 in the 6 untouched gaps320 streams.
  - The pause: measured 1,768, 1,771 and 1,770 ms.
  - Running alone: 767 - 713 = 54 steps x 9.71 ms = 0.524 s; measured 520, 517 and 518 ms.
  - The waves: 21.75 - 21.18 = 0.57 s; 9,451 / 9,671 is 2.3% fewer; 8,754 is 9.5% fewer.
  - The 0.52 s and 0.57 s are named as different delays.
- **The 256 against 291 aside:**
  - The step times: 23.38 ms (256, l4_fit) and 28.34 ms (280, l4_fit2) are the median repeats, a 21% rise.
  - CUDA graph sizes (l4_fit2 log): 256, 272, 288 ..., so 280 runs as 288: 23.38 x 288/256 = 26.3 ms, 12.5%.
  - 10,490 is the median repeat; the separate starts are stated.
- **Sections 3 and 6:** touch() removes a hit block from the free queue and a free appends it at the back; unhashed blocks go first.
- **The gauge:** 0.57158 x 3,695 (get_usage leaves out the null block) = 2,112, 57.2%; the 232-to-240 band is labelled inferred.
- **Section 2:** 1,730 against 1,112 tok/s.
- **Section 1:** Orca's Max, Pow2 and Oracle, 20.4 to 38.2% (vLLM paper, Fig. 2); "lesson 1 printed 308".
