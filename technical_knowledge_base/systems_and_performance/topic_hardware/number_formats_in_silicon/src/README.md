# Number formats in silicon: source

Lesson 5 of the hardware course (`../../src/course.md`). Build: `bash src/build.sh` (runs `lesson_numbers.py`, assembles `../index.html` from `parts/`, includes the course world's `figdata.js` and `world_draw.js` from `../../src/world`). Checks: `python3 src/check/check_embed.py` (every run number the Reading tab states matches `out/lesson_numbers.json`), plus the repo checks (`checkpage.sh`, `term_order.py` with `terms.json`, `ledger.py check`, `verify_layout.mjs`).

| File | What |
|---|---|
| `bench/m_formats.py` | The GPU runs, through the world's `bench.py` (run under the bench lock with the world's `gpu.sh`): `all` (rate, 6 s sustained and zeros runs of the 8192 matmul in nine formats; `runs/l5_formats.json`), `decode` (32 and 16 rows against 8 cycled 8192 x 8192 weights; `runs/l5_decode.json`), `zeros` (`runs/l5_zeros.json`) |
| `bench/nvfp4_example.py` | CPU: 16 weights of the 0.5B guest in NVFP4, MXFP4 and fp8, and section 1's kept values; `out/nvfp4_example.json` |
| `lesson_numbers.py` | Every number the page shows, from the runs, the example, the world's `numbers.json` and `published.json`, and the whitepaper constants it lists with sources; writes `parts/22_js_l5_data.js` and `out/lesson_numbers.json` |
| `parts/` | `20_read_a..h` the lesson, `27_js_l5.js` its figures, `30_tab_adv_a.html` and `28_js_l5_adv.js` the Advanced tab, `39_tab_more.html` Further reading; head, split, tabs and helpers copied from lesson 2 |
| `lesson_plan.md`, `terms.json`, `ledger.json`, `reading_time.txt` | The plan written before the HTML; term order; the knowledge ledger; the stated reading time |

Downloads used and not committed (in the course's data folder): the RTX Blackwell PRO v1.1 and Ada v2.1 whitepapers (RTX PRO v1.1 sha256 1ca55d8f2e87610d1cb9b2c9bda2b2221b1a16e76c1b2e758135c29758b4b676; Ada v2.1 sha256 7cbe859bf7e63e16921536042fef24788968667c967529427099e97be0805ed1), Horowitz 2014.

## Rebuilt as lesson 5 (2026-12-16 course)

New page, built 2026-12-18. Core reading time before: none (new); after: Reading 32 min (7,393 words) plus 2 in closed asides, Advanced 10 min, Further reading 1. The length comes from six core ideas each closed with a measurement; nothing is in the main line that the summary does not use.

- Measured on GPU 0 (600 W limit), three runs: per-format throughput, clock, board power and energy per FLOP over 4 s windows; the same matmuls on all-zero inputs; a decode-like matmul from DRAM in four formats. The zeros run shows the per-clock rate is unchanged below the power limit: per-tensor fp8 (cuBLAS nvjet kernel) is 69% of the 1,024 row at 495 W as at 600 W; MXFP8 (CUTLASS block-scaled) reaches 89%. The course world now states this (commit d39ae8e21) in place of its earlier power-cap explanation. Why fp8 with fp32 sums exceeds the whitepaper's 419 row is stated as unknown.
- The GeForce halving is shown on the same chip: the RTX PRO 6000 Blackwell (GB202) lists 512 multiply-adds per SM per clock for fp16 and bf16 with fp32 sums, the RTX 5090 256; the bench measured 471 against 246.
- Short-window clock readings under the power limit differ from the 4 s windows (bf16: 2,797 against 2,655 MHz for the same TFLOP/s); per-clock rates use only the 4 s windows (Advanced A1).
- MXFP4 is refused by PyTorch 2.15 on sm_120 ("only supported in CUDA for B200/B300"); recorded as a library restriction.
- Ledger: 385 units, core 297, depth 82, fat 6 (title, subtitle, date line, two menus), 0 problems; 28 units inherited from the root's old section 4 (units 17, 144 to 159, 342, 359, 412 to 416, 562, 564) and lesson 2's Advanced A10 (units 196 to 213), each keyed to where it now lives here.
- Moved to Advanced: every run with its kernel, lesson 2's formats-by-generation table with the Blackwell Ultra and Rubin breaks and the ridge per format, the whitepapers' accumulate rows (with the L40 caveat), the world's accumulation tests, formats in a training run (from the root), and the two measurement traps (L2 reuse; cuBLAS's slow 16-row bf16 kernel).

## Review round 1 (2026-12-18)

Fix list from the cold read, checker and expert reports; every number re-derived from the run files, `nvfp4_example.py` (rerun on the CPU) or the sources. All items applied; none rejected.
- Section 5: MXFP4 now follows OCP MX v1.0 section 6.3 (largest power of two not above the block's max, divided by 4 for E2M1, clamp to 6; spec text read): scale 0.00390625, 10.1% on the 16-weight block (the earlier 0.0078125 and 13.5% came from a ceil rule that is not the spec's). NVFP4 uses the two-level scale (per tensor 1.2266 / 2,688 = 0.000456, the rule in PyTorch 2.15's vendored NVFP4 quantizer; block scale 8.69 stored as e4m3 9): 9.3%, one weight to 0. Over rows 0 to 63 (57,344 weights): NVFP4 9.4%, MXFP4 11.8%. The aside explains the [4, 8) landing and the e4m3 subnormal without a per-tensor scale (10.1%).
- Section 3: accumulation introduced before the table; full-rate and half-rate (fp32-sums) rows listed apart; tf32 moved to the half-rate group (4,096 bits per clock); fp16 with fp16 sums added to the opening table with a sums column (sums inferred from kernel names, fp8 confirmed by the world's tests); zeros aside now names the four power-capped zeros runs with their readings; ladder scoped to the A100, H100 and B200; fp32's 90 per SM per clock moved into the body.
- Section 1: normal number, exponent bias, 0.1 decoded in e4m3, 448 and 6 derived; aside on infinity against saturation and the two fp8 kinds; "about 1 part in 2^f"; the check now derives 65,504.
- Section 4: GeForce defined; the two 419 rows separated; the overflow test no longer claimed as proof of fp32 sums (12,845,056 = 49 x 2^18 is exact in bf16); the 2^16 + 2^-7 test carries it; the precision test reworded; RTX PRO 6000 fp8 with fp32 sums at full rate added.
- Section 6: world commit d39ae8e21: the 7B step reads 14.14 GB (untied input table), floor 8.40 ms; fp8 4.20 ms, NVFP4 2.36 ms (calculated); ridge per format on the bench (131, 346, 740 FLOPs per byte); 288 MiB to 1 GiB; B200 bandwidth without a direction.
- Smaller: B300 int8 wording, A100 "floating-point formats", 600 W wording (fp32 591 W), PTX and datapath defined, summary matched (2.1 to 3.3).
- Reading time: Reading 37 min (8,442 words) plus 3 in asides, Advanced 10; up 5 min from the added definitions, decoded example and split tables. Ledger: 33 units re-keyed to their corrected text, 0 problems.

## Review round 2 (2026-12-18)

All round-1 fixes were confirmed by the reviewers. This round's items, each re-derived from the run files, `nvfp4_example.py` (rerun on the CPU) or the world's `m_fp8.py`:
- Section 3 opens with the accumulate format and GeForce's half-rate rule for fp32 sums (tf32, bf16, fp16, fp8), with fp4 the exception: "NVIDIA's documents do not say why". The 137% fp8 row and the "not run" row are out of the table and explained in its caption. The opening's 18.8 times is accounted for from the runs: 1,727 against 89.7 multiply-adds per SM per clock (19.3) times the clock ratio 2,122 / 2,175 (0.98). The 19.3 is 16 from the rows (three halvings and fp4's exemption, with the lanes' 128 equal to tf32's) times 1.20 from the shares reached (84% against 70%). The same accounting is in the summary row. The "why each generation" paragraph moved to an aside.
- Section 4: per-tensor scaling defined at first use, and MXFP8 labelled. The mantissa test's inputs are named (256 x 256 and 2^-3 x 2^-4, read from the world's `m_fp8.py`). The link to fp32 sums for the timed run (bf16 output) now rests on the kernel's compute type. The fp8-beats-419 puzzle is stated as unanswerable here, with what would settle it.
- Precision test, partly not applied as worded: the lead said it used fp16 inputs, but `m_fp8.py` used e4m3 values held as fp16. The page says exactly that and no longer uses the test to justify fp8 practice. The RTX PRO fp8 row and the Ada pair moved to an aside.
- Section 6 (expert error): the step's FLOPs per byte rises with the format too. The ridge-crossing batch is 131, 173 and 208 rows in bf16, fp8 and NVFP4 (calculated). The 4.20 ms is named as the weights' read time (the floor), not the step. 14.14 GB is the weights, 14.15 GB with the KV cache. Weight tying is explained in a clause.
- Section 5 (expert error): the check now uses the real weight 0.00161 (stored as 0.5, read back 0.00205, 28% error). Blocks of 16 against 32 play no part here: the MX rule on blocks of 16 gives 11.9% (new field in `out/nvfp4_example.json`). The block direction (along the summed dimension) is stated, and the reason every block scale fits (at most 448) is derived.
- Smaller: e4m3's NaN is one pattern per sign; int8 needs a scale; the 45 nm process is explained. Energy per halving on the tensor cores is now 1.8 to 2.6 times, fp32 to bf16 (3.3) is noted as also switching to the tensor cores, and energy per FLOP at a fixed 600 W is noted as the reciprocal of speed. The zeros aside now says what the driver reported. Per-tensor fp8's 69% is added to the "84 to 96%" lines.
- Reading 38 min (8,841 words) plus 4 in asides, Advanced 10. Ledger: 9 more units re-keyed (one moved to depth), 0 problems. check_embed now checks 58 numbers.

## Review round 3

Reviewers: cold read (sections at 4, 4, 3, 3, 3, 4, 4), checker (no wrong explanation), expert (1 error). Every number re-read from the run files, `numbers.json` or the whitepapers.

- Sections 3 and 4 swapped: accumulation (3) now comes before the halving ladder (4). Files `20_read_d.html` (accumulation) and `20_read_e.html` (ladder) were rebuilt from the old ones; the "where the sums go" preview was cut. The measure (multiply-adds per SM per clock) and a new "Full-rate and half-rate rows" paragraph moved to section 3, which also says what tf32 and bf16 are half of: the RTX PRO 6000's 256 and 512 (251.9 and 503.8 TFLOP/s, PRO v1.1 Table 4; `pro_tf32` in `lesson_numbers.py`). Every cross-reference was renumbered (opening, sections 2 and 6, the summary, Advanced "Extends" lines, Further reading, JS comments), and so were the terms and the ledger keys. New terms: subnormal, full-rate and half-rate rows.
- Expert error: the fp32-sums rows are now "listed at" half rate. The bench is consistent with that for tf32, bf16 and fp16, not for fp8; the "So far" line says the same.
- fp8 puzzle: the opening's promise and the answer table say the cause is unknown. The sizing rule added is "measure your own kernel": both fp8 kernels beat 512, and neither reached 1,024 (69%, 89%).
- Precision test: the reference (float64) is named; the figures are now 1.31e-5 against 3.07e-6, 4.27 times; and "0" is explained (56% and 52% of outputs equal float64 exactly, `exact_fraction`).
- Section 2: the bench is the speed read the other way, about 2 times per halving, and does not isolate the multiplier. Section 4 answers "four times? No: two".
- Section 1: the all-zero exponent field (zero and subnormals, e2m1's 0 and 0.5), the bias rule 2^(e-1) - 1, and "twice that" in place of 2^f+1.
- Section 5: two names, stored scale (9) and effective scale (0.00411).
- Doubtful and smaller: both kernels are named (qqtst, qqsss), with their letters read, not documented; the 128 = 128 match is called a coincidence; "at or near 600 W"; per-tensor fp8 69% was added to the summary; M, K, N are named; the 7B's other 2.4 ms is tied to lesson 0's gap; "not measured why" was added for int8's read rate.
- Paid for by: shorter recaps (sections 2 to 5), the ladder's Rubin sentence (in A2), the TPU v5p repeat in section 1, the 5-repeat values (in A1), MXFP4's error text (in A1), the power-lag clause, and the int8 clause. Core words went from 8,841 to 9,034.

## Review round 4

Reviewers: cold read (sections at 4, 4, 4, 2, 3, 3, 4), checker, expert (2 errors). Every number was re-checked against `numbers.json`, the run files and the whitepapers. Core words went from 9,034 to 9,033: nothing new was added to the main line without a matching cut or move.

- **Section 3, split in three parts.**
  - Accumulation comes first. It now says the output format is separate from the accumulate format, and the "wider accumulator" aside moved into the main line.
  - Next, the measure and a table of datasheet rows per SM per clock: RTX 5090 fp32 sums, RTX 5090 fp16 sums, RTX PRO 6000 fp32 sums, and bench values. The PRO 6000 rows come from 251.9, 503.8, 1,007.6 and 2,015.2 TFLOP/s and give 256, 512, 1,024 and 2,048; the text says the PRO was not measured here.
  - Last, "What the bench shows": only fp16 tests the halving directly. For fp8 the main line now says only "above its row, cause unknown, measure". The kernel names, 703 and 907, and the zeros run moved to a closed aside; it defines per-tensor scaling and the zeros run in a clause each.
- **Expert errors, both checked and fixed:** "rounds 0.1 to 0"; "shows that the rate doubles ..., and the pattern it fits".
- **Section 4.**
  - Input bits count one input of each multiply-add's two, and are not register reads.
  - int8 sits at fp8's rate though its multiplier is the size of bf16's. That is the fixed-input-bits pattern; area sets the silicon cost, not the rate.
  - The lanes clause now notes that lesson 2's 66.5 TFLOP/s at 2,250 MHz (68%) was the world's short run.
  - The 16 in the 18.8 account is rewritten.
- **Section 5.**
  - The reason for the per-tensor scale now comes before the 2,688 derivation.
  - The block direction is tied to the example.
  - 8.69 rounds to the nearest e4m3 number.
  - Both matrices were NVFP4, with block scales of 1 (`m_formats.py`).
  - Why MXFP8's 907 beats per-tensor fp8's 703 was not measured.
- **Section 2:** only like pairs (fp32 sums on both sides), 1.9 to 2.6 times.
- **Section 6:**
  - Floors use 1,684 GB/s (lesson 0's streaming read); this section's matmuls read at 1,299 to 1,605 GB/s.
  - 4.20 and 2.36 ms are labelled as weight-read times.
  - The 7B's other 2.4 ms is now "at most about", since part of it shrinks with fewer bytes.
  - The ridge clause is rewritten.
- **Opening:** "accumulate" and e4m3 are glossed. Lesson 1 is linked here and in section 2, and lesson 3 is added to You need.
- **Wording:** "would be stored"; normal number "neither all zeros nor reserved"; loss scaling glossed.
- **Paid for by:** the shorter closing of section 3, the shorter caption of section 4, and the 70 pJ breakdown cut from section 2's box (noted in the ledger).

## Review round 5

Reviewers: cold read (opening 3, sections 1 and 2 at 4, sections 3 to 5 at 3, section 6 at 4, summary 4), expert (1 error). All numbers re-checked. The main line went from 9,033 to 9,027 core words.

**Section 3 now carries one reference table (`#l5-rows`).** It replaces section 3's small table and section 4's table.
- Columns: format and sums, RTX 5090 datasheet TFLOP/s, per SM per clock, full or half rate, bench per SM per clock with its share, and the RTX PRO 6000 whitepaper rows (Table 4, Workstation Edition; not measured).
- The two 419s are explained (both are 512 per SM per clock).
- Under the table are three "Known and not known" lines.
- Section 4 points back to the table.

**Expert error:** the summary's Accumulation row no longer says the bench bears out the halving for bf16. bf16 and tf32 only stay under their rows.

**Expert doubtful points, all applied:**
- The fp16 ratio is now 1.92, from the unrounded per-clock rates (`ma_exact` in `lesson_numbers.py`).
- Section 3's closing now says the half rate is a GeForce product choice.
- Lesson 2's 68% is the same call time read at a different clock.

**Section by section:**
- **Opening:** NVIDIA's published rows about double per halving; the bench's steps vary.
- **Section 4:** the bit product is called a regularity in the rows, consistent with a datapath of fixed width (no mechanism is claimed). It answers "why 2 times" as far as the sources go, and cites lesson 2 for the H100's 1.83 GHz.
- **Section 5:** the per-tensor scale is now motivated by the bottom of e4m3's range (0.00397 is below 2^-6), before the 2,688 rule. The aside no longer repeats this.
- **Section 1:** the bias rule is written 2^(e-1) - 1, and the reserved patterns are named in a clause.
- **Section 3, two clauses:** how the fp16-sums case ran (`allow_fp16_accumulation`; fp32 sums are PyTorch's default), and that the 23-bit test (K = 32, two non-zero products) says nothing about long K.
- **Section 6:** the estimates count weights only (the 0.01 GB KV cache is not counted). Activations were in the weight's format, under 0.5 MiB (`m_formats.py make`).
- **Smaller items:** 45 nm against 4 nm, "shifter", and "layers of adders".

**Paid for by:** the GB200 NVL72 sentence (section 5) and the B200 memory-room sentence (section 6), both moved to Advanced A2; the zeros-run numbers compressed; the full/half-rate paragraph shortened.

## Final polish

Review ended after round 6 with sections 3, 4 and 5 at 3 of 5. The half-rate rows moved from section 3 to section 4, and section 5's worked example was split into steps, in the final polish; neither change was re-reviewed. Core words went from 9,027 to 9,019.

**Section 3 is now accumulation only.** The measure, the reference table and its known-and-not-known lines, the bench's fp16 pair, the fp8 exception and its aside, the bf16 misconception box, the "Does the GeForce half rate cover fp8" aside and the PRO 6000 check all moved to section 4. They sit after the full-rate ladder.
- "Full-rate row" now has one definition: the rate the chip is listed at on the RTX PRO 6000.
- The GeForce rule is named "the GeForce half rate" in the text, the summary, the terms and Advanced A3.
- The fp8 exception is stated once, in section 4, and the summary keeps one line.
- The figure was split: section 3 shows the overflow; section 4's figure gains the "Rows by card" and "The bench's pairs" steps (`accFig` in `27_js_l5.js`).
- The table's empty PRO cells are filled from whitepaper v1.1 Table 4 (read in `dl/l5/pro.txt`): lanes 126.0 → 128, fp8 with fp16 sums 1,007.6 → 1,024, int8 1,007.6 → 1,024.

**Expert error, section 6.** The activations are exactly 0.5 MiB, now "at most 0.5 MiB per call". I did not apply the suggested "one tensor reused each call, so it stays in L2": `m_formats.py decode` builds 8 separate calls, each with its own activations, and L2 residency was not measured.

**Expert doubtful points:**
- The H100 evidence is now the 1 : 2 : 4 ratio of its dense rows (494.5, 989.5, 1,979), not the circular 1.83 GHz.
- "The rate follows the datapath's bit width" is now bounded "through the B200".
- The PRO "lists" bf16 at full rate.
- Figure labels say "published rows (each card's whitepaper)".
- "tf32 counted at its 32-bit storage" is back in section 4 and in the 18.8 split.

**Section 5.**
- The worked example is now labelled steps: per-tensor scale and why, stored block scale, effective scale and codes.
- The 448 bound moved to the aside.
- One clause says why a block's scale multiplies a whole partial sum.
- The figure gains a "Per-tensor and stored scale" step.

**Other changes:**
- Lesson 2's 68% against 70%, and its bf16 220.7 against 221.3, are each explained in a plain clause.
- Lesson 4 is linked in all five places.
- The summary's terms table gains the halving ladder, the GeForce half rate, the per-tensor scale and the stored and effective scales.
