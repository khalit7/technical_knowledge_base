# The roofline (lesson 4 of the hardware course): sources and scripts

- `build.sh`: runs `code/l4_numbers.py`, then assembles `../index.html` from `parts/` (`01_head.html`, `02_split.html`, `10_header.html`, Reading `20_read_a..f,z.html`, Advanced `30_tab_adv_a.html`, `39_tab_more.html`), the course world's `figdata.js` and `world_draw.js` (`WD=../../src/world`), then every JS part in its own script, `99_js_tabs.js` last; fills the reading time from `reading_time.txt` (from `html_utils/audit_pages.mjs`, 230 words a minute).
- `bench/m_l4.py` (runs through the world's `bench.py` harness: medians of 5 repeats, the SM clock and power over each timed window, the energy counter read only at the ends): parts `rows` (the 8192 layer at 1 to 8,192 rows, then a profiler pass for the kernel names), `l2` (1 row against 8192, 4096 and 2048 weights), `add` (`c = a + b` in bf16, 2^10 to 2^28 elements, launched from Python and in a CUDA graph of 20 additions), `fuse` (`out = x + relu(h + bias)` as three PyTorch kernels and as one Triton kernel, checked bitwise equal; graphs of 10 calls). `bench/run_l4.sh` runs each part in its own process (a profiler pass slows later eager work): from `src/bench`, `sh ../../../src/world/gpu.sh rf-l4 sh run_l4.sh [parts]` (the bench lock).
- `runs/l4_rows.json`, `l4_l2.json`, `l4_add.json`, `l4_fuse.json`: the results (2026-12-18). The run log is kept outside the repo.
- `code/l4_numbers.py` (stdlib): every derived number from the world's `numbers.json`, `published.json`, `runs/roofline.json` and the runs above, each with how it was made, into `out/l4.json`, and the figures' data into `parts/22_js_rf_data.js` (`window.RF`).
- `check/check_numbers.py`: the Reading tab prints the numbers `out/l4.json` holds (16 checks).
- `terms.json` (`python3 html_utils/term_order.py <page>`: 0 problems), `ledger.json` (`python3 html_utils/ledger.py check <page>`), `lesson_plan.md`, `viz_ideas.md`.

## Rebuilt as lesson 4 (2026-12-16 course)

New page, written 2026-12-18 from the course plan (`../../src/course.md`, lesson 4) and inventory A: it takes the roofline, ridge points and their history, arithmetic intensity and the decode-bound argument from the root (Topic: hardware, section 5 and section 3's decode units) and Performance math (section 2's roofline units), and adds launch overhead, CUDA graphs and fusion, which no page measured. bf16 throughout; lesson 5 owns fp8.

- **Measured on the bench** (GPU 0, bench lock): the 8192 layer at 23 row counts (ridge crossing at 128 to 135 rows; the 16-row outlier is cuBLAS choosing a 256 x 64 tile kernel, recorded by the profiler; why that kernel is slow is not measured); an addition from 2^10 to 2^28 elements (launch-bound flat at 2.5 us, graph 0.82 to 1.02 us, DRAM 1,577 GB/s); fusion (939.5 to 402.7 MB, 2.37 times); L2-sized weights at 1 row.
- **Errors fixed from the inventory**: the three crossover numbers (295, 345, 308) explained as three different quantities (Advanced A7); the stale "no NVIDIA GPU" evidence replaced by bench runs.
- **Error found in the course world**: the 7B guest's floor counted its input embedding table (1.09 GB) as read; Qwen2.5-7B does not tie its embeddings, so the step reads one row of it. Floor 8.40 ms, not 9.05; the graphed step is at 78% of the floor's speed, not 84%; its matmuls read at 1,565 GB/s. A correction box sits in section 4; the world and lesson 0 should be updated.
- **The world's ridge of 149**: it divides by the matmul's own low-intensity bandwidth (1,470 GB/s, pulled down by the 16-row outlier); this page uses the measured memory roof (1,684 GB/s, ridge 131), as Williams et al. use a measured sustained bandwidth. Explained in a closed aside in section 3.
- **Open, not measured**: the addition sweep's middle sizes (2^22 eager above graph, 2^24 graph above eager); why the 7B decode drops from 68% to 52% between batch 16 and 32; why 1-row L2-sized weights stay at 820 to 1,243 GB/s; the fp32 lanes point at 1,024 FMAs. Each is hedged where it appears (Advanced).
- **Length** (first version): Reading 30 min core plus 4 in closed asides (6,994 and 1,006 words); Advanced 11 min plus 1. Six core ideas, eight split sections, five steppers.
- **Ledger**: 58 units (core 43, depth 9, owned 6: MFU and the 8B model-card arithmetic go to Performance math, lesson 6; full-memory reads per second, the calculator's FSDP step and the interview estimate stay on the root), problems 0, no fat units.
- **Checks**: checkpage fail=0; verify_layout (only the buddy's file:// fetch errors); term_order 0 problems; ledger 0 problems; check_numbers 16 of 16; screenshots at 1400 px light and 390 px dark read.

## Review round 1 (2026-12-18)

Fix list from the lead (cold read, checker, expert); every number rechecked against the runs, `numbers.json` and `out/l4.json`.
- **Section 5 now adds up**: the bare launch (2.63 us, a near-empty kernel from Python) and lesson 0's 4.66 us of CPU per kernel in the model's own code are named as two quantities; the eager step is the CPU's 5.61 ms of issuing plus 0.15 ms; why the floors combine as a maximum (overlap inside a kernel, asynchronous launches; CUDA C++ Programming Guide) and where not (per-kernel fixed costs on the GPU add); the graphed 2.40 ms recalled from lesson 0 section 6's split (0.168 + 0.905 + 0.313 + 1.005 + 0.012). Middle-size additions beat the DRAM line because repeats reread vectors still in the L2.
- **Prefill**: intensity is about the tokens in the pass; the world's single-prompt prefills (94 and 118, 18.4 and 96.2 TFLOP/s, memory-bound) added to the table, figure, text and summary.
- **Tiles**: the 128 in `128x64` runs along the weight's output columns (cuBLAS gets the transposed product); A2, A3 and section 3 now use 64-row tiles, which fit the measured pairs; the 160-against-256 mismatch is stated.
- **2^24 addition rerun** under the bench lock (`bench/m_l4.py add24`, `runs/l4_add24.json`): 16.19 us in a graph at 2,782 MHz against 17.46 from Python; the first run's 22.3 us point (1,447 MHz, 25% spread) was a bad measurement; `l4_numbers.py` uses the rerun for that size.
- **World fix d39ae8e21**: canonical ridge 131 and the 7B floor 8.40 ms are now the world's; `l4_numbers.py` reads the alternative 149 from its new key and asserts the canonical values match; the correction box became a one-line note, the 131-vs-149 aside a line (149 would cross at 155 rows).
- Also: the 135-row algebra shown; 78% at 128 rows replaces an unexplained 75% yardstick; MiB against MB once; intensity approaches 4,096 rather than stopping; normalisations out of the elementwise definition; the Triton code explained (the bf16 round trip makes it bitwise equal); fp8 "about doubles"; lanes' lower memory roof; 12.5 against 5.4 KB; A1's shortfall split; 57,344 bytes per position derived and the attention FLOPs behind 67 and 14.5 named; the unexplained table rows given a reason or "not profiled"; 117 moved into section 3.
- **Length**: Reading 35 min plus 4 closed (8,047 and 923 words); Advanced 12 plus 1. Ledger 58 units, problems 0; term_order 0; checkpage fail=0; check_numbers 16 of 16; verify_layout only the buddy's file:// fetches.

## Review round 2 (2026-12-18)

- Section 5: one combining rule, stated once: GPU time >= sum over kernels of [max(FLOPs / peak, bytes / bandwidth) + about 0.9 us], step >= max(GPU time, kernels x CPU cost per kernel). A table names the three per-kernel costs and their use: bare PyTorch launch about 2.5 to 2.6 us (estimate only), the 0.5B's eager code 4.66 us (issuing), the GPU's fixed cost about 0.9 us. Both 0.5B step times follow: graphed, rule floor 1.63 ms (0.59 + 1,205 x 0.866 us) against 2.40 measured, the 0.77 ms gap split from lesson 0's kernel groups (layers 0.33, attention 0.29, small kernels 0.13 over; `code/l4_numbers.py`, keys `rule05_*`); eager, 1,205 x 4.66 us = 5.61 ms of issuing sets the step (5.77 with the 0.15 ms tail).
- The bare launch is no longer called a strict floor: l4_add.json's eager additions take 2.51 to 2.59 us, below launch.json's 2.63; 3.17 ms became "about 3.0 to 3.2 ms, an estimate". Summary, recap and check updated (check now 2.5 us: about 700,000 elements).
- Section 4: the 0.5B's table is also its output layer (multiplied and read), the 7B's only looked up; prefills run eager with use_cache=False (world token_lib.Prefill), so their bytes are now the weights only and the 64-prompt intensities are 5,998 and 7,581 (were 5,444 and 7,337, which counted a KV cache the run never writes); one-prompt roofs 157.8 and 199.5. Why one prompt gives about 100, not 128 (the output layer read for one position); "launch-bound" reworded with a pointer to section 5; 4 key-value heads explained; the 7B one-prompt prefill at 48% marked not profiled.
- Section 3: the 149 ridge (219.1 / 1,470) and the lesson 0 erratum (now 15.24 GB with the cache, 9.05 ms, 84%) moved into closed asides; the 128-row point compared with the memory roof at its intensity 124 (82% of 209.0); tile stepping shortened to a pointer to A3, which now carries why a part-filled tile may cost time below the ridge (plausible, not measured) and the memsets at 160, 192, 384 and 512 rows (grid not recorded); 1 vs 12 rows: kernel change, not profiled.
- Smaller: fusion small case recounted with the bias (14.3 and 7.2 KB); A5's rerun clocks under the power cap stated; "about 1 FLOP per byte or below" for elementwise; fp32-lanes roof given its kernel and clock (97% of 112.9 at 2,595 MHz); "canonical" explained; the 128 MiB weight streams from DRAM (over the 96 MiB L2); fp8 moves the ridge up (lesson 5 computes it).
- Checks: build OK; checkpage fail=0; term_order 0; ledger 58 units, 0 problems (keys for units 13, 42, 48 updated); check_numbers 16 of 16; verify_layout only the file:// kb_index fetches. Reading 35 min plus 5 in asides; Advanced 12 plus 1.

## Review round 3 (2026-12-18)

- Section 5's rule now counts only the bytes that must come from DRAM: GPU time >= sum over kernels of [max(FLOPs / peak, DRAM bytes / bandwidth) + about 0.9 us]. The graphed additions whose bytes stay in the L2 (1,048,576 elements: 1.64 us against a DRAM time of 3.74) are the stated example. The fixed cost is "about": one tiny kernel alone takes 0.96 us on the GPU, 0.87 each in a chain of 1,000 (launch.json), and the smallest graphed addition took 0.82. The 0.5B still holds (988 MB of weights, about ten times the 96 MiB L2). The summary's copy is changed to match.
- The 0.5B graphed step is now a table: floor 0.59 + fixed costs 1,205 x 0.866 us = 1.04 gives the rule's 1.63 ms. Each group's loss is lesson 0's group time minus its floor minus its kernels x 0.866: layers' matmuls 0.33, attention 0.29, small kernels 0.13, output layer and gaps 0.02; total 2.40 ms. `code/l4_numbers.py` asserts that this closes (`rule05_over`). Eager: 5.61 ms of issuing (lesson 0's issue time) + 0.15 ms tail = 5.77; the 2.45 ms of kernels is lesson 0's eager profile, and the graph's 0.05 ms is lesson 0's issue timing.
- The eager additions are now 2.51 to 2.63 us (2.632 at 524,288 elements); the graph range is tied to sizes up to 262,144.
- Section 4: the "about 100, not 128" reason is given in the definition. The KV bytes count the 160 positions of room (counting only the filled ones would remove 0.4 MB). The three not-profiled rows are named in one sentence. Prefill's least bytes are the weights only. The 57,344 parenthesis is reworded.
- Sections 1 to 3: the one line of algebra for the 4,096 limit; section 2's slope now agrees with section 3 (the ridge at 135 rows); "the profiler" is glossed; the 16-row kernel is marked not profiled; 128 rows cost about 20% more than 1 row. A3: below the ridge the flat memory floor already explains equal times, and a second pass past it can only come from the L2.
- Intro: the clock and power columns are dropped from the puzzle table; the power cap is defined in the bench card's caption. Section 6: why a Triton launch costs more is marked not measured.
- Cuts to pay for the additions: section 5's L2 step shortened; section 4's caption clocks, its KV-limit explanation and one parenthesis trimmed.
- Checks: build OK; checkpage fail=0; term_order 0; ledger 0 problems; check_numbers 19 of 19; verify_layout reports only the file:// kb_index fetches. Reading 35 min plus 5 in asides; Advanced 12 plus 1 (core 8,049 words, against 7,988 after round 2).

## Review round 4 (2026-12-18)

- Section 4 now works one 7B decode step in full before the table:
  - FLOPs: 2 x 7,070.6 M multiplied weights + 401,408 attention FLOPs per position (28 x 28 x 128 x 2 x 2) x 129 positions = 14.19 GFLOP.
  - Bytes: 14.14 GB of weights + 160 x 57,344 B of cache + one row = 14.15 GB. All 160 reserved slots are counted because the static cache hands attention every slot, the unfilled ones masked (world token_lib.Step).
  - Intensity 1.00, floor 8.40 ms, measured 10.78 ms, 78%. Batch 64 gives intensity 62, floor 8.75 ms and 50%; the 0.5B's 86,016 attention FLOPs per position give its 11.1 M.
  - The long-context limits are now shown as (14,141 M + 401,408 S) / (S x 57,344).
- The main table keeps 6 rows; the other three runs are in a closed aside.
- One name, "of its roof" (floor time over measured time), is used throughout, including A8 and the check.
- The 9.05 ms aside is dropped.
- The "131 sequences" sentence is replaced by the KV-limit statement: 143 at 160 positions, none at 4,096. The summary and recap are changed to match.
- The 64-prompt prefill intensities sit below 8,192 because of the output layer: 8% of the 7B's bytes, and the 0.5B's whole shared table, 28%.
- Expert error, prefill activations: now estimated in `code/l4_numbers.py` (`act64_*`), counting only each layer's matmul inputs and outputs, at least about 67 GB (7B) and 15 GB (0.5B). With them the intensities would be about 1,310 and 380, still compute-bound. This is in a closed aside, with the 59 MB of looked-up rows.
- Section 5 table causes:
  - Matmuls: small matrices; lesson 0's likely cause, bytes in flight, is not measured; the 7B reaches 93%.
  - Attention: cause not measured.
  - The rule ignores L2-served bytes so that it stays a floor; lesson 3 gives the L2 a finite rate.
  - The fixed cost is now "about 0.8 to 0.9 us" everywhere, and the table uses 0.866.
- Section 2:
  - The DRAM roof bounds only kernels whose bytes come from DRAM.
  - The roofs move with the clock.
  - The compute roof is a measured rate, reached within 0.3% at 8,192 rows.
- Section 3:
  - The rounded corner: the kernels reach about 82% of the memory roof even at 2 to 12 rows.
  - Brackets added.
  - The datasheet's ridge is cut to one clause.
- Section 6:
  - A tie-back to the puzzle step: fusing can recover at most about 0.88 ms, the small kernels' fixed costs, and none of the matmul or attention losses.
  - The ReLU counted as 1 FLOP.
- Smaller items:
  - Additions "partly just above" 96 MiB.
  - The general matmul intensity is given before the figure steps.
  - "two roofs" in the bench caption reworded.
- Cuts: the prefill counting caption, the per-kernel table's sources (merged into one note), two AT SCALE boxes, the rows-far paragraph and the figure setup step.
- Core 8,382 words against 8,049 after round 3: the worked step costs more than the cuts recovered.

## Review round 5 (2026-12-18)

- Section 4's worked step is now a shapes line plus a four-step list:
  - Weights: 14,141 M FLOPs on 14.14 GB.
  - Attention: 28 layers x 28 heads x 128 x 2 products x 2 FLOPs = 401,408 FLOPs per position, x 129 positions.
  - Cache bytes: 57,344 B per position. All 160 slots are read and computed, then masked (StaticCache), so the bytes count 160 slots and the FLOPs only the 129 useful ones; with the masked slots the step would be 14.21 GFLOP.
  - Totals.
  - The formula box it replaces is gone.
- "The KV cache does not share" is now a four-step list (formula, its limit, long context, the batch-143 crossing at 160 positions); its formula box is gone.
- The So-far line now says "memory-bound"; the reason for no KV cache in prefill is given (use_cache=False); the 7B's batch-64 50% is "not explained here".
- Expert error, section 6 fusion ceiling:
  - The ceiling is now at most about 1 ms, the small kernels' time less what the fused kernels cost.
  - Merging matmuls (q, k, v; gate, up) might recover some of the 0.33 ms.
  - Eager fusion also cuts CPU issuing.
  - None of this was measured.
- Expert slip: the activations estimate also counts the gate-times-up product; the 0.5B's matmul weights are 0.23 to 8.7 MB.
- Section 5's accounting table now shows each group's measured time from lesson 0's split (0.905, 0.313, 1.005, 0.168, gaps 0.012). It also says what the small kernels are, glosses the overlap and the gaps, and adds that the L2 exception keeps the rule a floor and depends on the working set against 96 MiB (lesson 3).
- Section 2: the compute roof moves with the SM clock. The memory roof follows the memory clock (13,801 MHz in the roofline runs and this lesson's). Measured roofs can be approached or slightly exceeded. The lanes aside sentence is rewritten.
- Section 3: 131 is the bf16 tensor-core ridge, against 72 for the lanes; the 1-row kernel reaches 95%, against 82% for the 2-to-12-row kernels, with the cause not measured.
- Section 6: "overhead-bound" is defined where first used.
- Lessons 1 and 3 are linked in the opening's You need, and lesson 3 in Further reading.
- Main line 8,375 words, against 8,382 after round 4 (cuts in the wrong box, the measured-costs note and one table cell).

## Final polish (2026-12-18)

Review ended after round 6 with section 4 at 3 of 5 (the worked 7B count was dense in the main line; moved to a closed aside in the final polish, not re-reviewed).

- **Section 4:**
  - The main line keeps the two rules, why the output layer serves only the last position (serving needs only the next token's scores; training computes every position), and the 7B batch-1 totals in one paragraph with batch 64.
  - The labelled count is in "How the 7B step is counted": shapes, weights, attention, the 160-slot static cache (defined) read and computed then masked (defined), and the 0.5B's shared table.
  - Steps are judged by their least traffic (weights and cache, not activations).
  - The table's 0.5B one-prompt prefill Wall now says "held by launches".
- **Section 5:**
  - 47% is the floor over the measured time including fixed costs (0.425 / 0.905), and 56% without them is stated.
  - "Section 6" now reads "lesson 0's section 6".
  - Bytes in flight are credited to lesson 2 (Little's law), via lesson 0's likely cause.
  - The 0.82 to 1.02 clause now also covers the upper values.
- **Section 3:** the corner sentence rewritten: the points stay below the sharp corner by the same 82% the kernels show at 2 to 12 rows; the 1-row kernel at 95% (cause not measured).
- **Section 2:** the DRAM's own clock is introduced (13,801 MHz in the runs: world memory.json and roofline.json). 1,684 GB/s is 95% of the 1,766 GB/s peak at that clock, while the datasheet's 1,792 is at 14,001. The read-and-write roof is lower, cause not measured.
- **Section 6:** merged matmuls read the same input; the fp32 compute matches PyTorch's own bf16 kernels; the Performance calculator is named as the Topic: hardware tab.
- **Result:** main line 8,223 words (8,375 before); Reading 36 min plus 6 in asides; Advanced 12 plus 1.
