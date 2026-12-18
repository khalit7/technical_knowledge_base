# Power, clocks and heat: source

Build: `bash src/build.sh` (runs `lesson_numbers.py`, assembles `../index.html` from `parts/`, includes the course world's `figdata.js` and `world_draw.js` from `../../src/world`). Checks: `python3 -B check/check_numbers.py` (the Reading tab's hand-written numbers against `out/l7_numbers.json`), then the usual `checkpage.sh`, `ledger.py check`, `term_order.py`, `verify_layout.mjs`.

- `bench/m_l7.py`: every measurement (modes counters, idle, warm, data, duty, limit, tokens), run through the world's lock (`../../src/world/gpu.sh`), GPU 0 only; writes `runs/l7_<mode>.json`.
- `lesson_numbers.py`: runs + world `numbers.json` + lesson 5's `l5_formats.json` and `l5_zeros.json` (read only) + the dated published figures in it, to `parts/22_js_l7_data.js` (window.L7) and `out/l7_numbers.json`.
- `parts/`: 01_head, 02_split, 05z_errbox, 21_js_rd_common, 99_js_tabs copied from lesson 3 (title and tab key changed); 20_read_a..i the Reading tab; 27_js_l7.js every figure; 30_tab_adv_a..c Advanced (A1 to A7); 39_tab_more Further reading.
- `terms.json` (term order, 0 problems), `ledger.json` (36 units), `lesson_plan.md`, `viz_ideas.md`.

## Rebuilt as lesson 7 (2026-12-16 course)

New page, written 2026-12-18 as lesson 7 of the from-zero hardware course. It takes the chip-power part of the earlier Power, cooling and reliability page (its section 2, its unit on chips drawing 700 to 1,400 W, and the "TDP as average draw" mistake); the rack, cooling, PUE, failures and fleet energy stay there for lesson 12.

**What it teaches.** Seven core ideas, each a named heading with a definition box, a measured worked instance on GPU 0, a slogan, a formula with its code form, a tempting wrong idea, an optional check, an At scale box with a dated source, and a recap: dynamic power (the data experiment: 494 W on zeros, 597 W on random signs at about the same clock; 83.3 TFLOP/s per GHz whatever the data), static power (the idle ladder 600, 86, 62, 10.6 W; 1.6 W per degree at a fixed clock and fan), the voltage-frequency curve (burst power derived by energy accounting from runs at 100, 90 and 80% busy: power about as clock^2.7), boost and the power limit (a stepper through the first seconds of a matmul; the second, undocumented limit at about 485 W; the driver's counters), power capping (16% fewer watts, 5% less speed, 11% less energy per FLOP; Zhao et al. 2024), thermal throttling (thresholds 90, 93, 96 C; 65 C reached; no thermal time ever), energy per token (564 mJ at batch 1 to 7.1 mJ at 256, 3.0 mJ prefill; 7B 4.92 J and 108 mJ; datasheet pJ per dense bf16 FLOP by chip). A closing puts it on the course's token (235 W, 86 of them the ready floor).

**Reading time.** Reading: 38 min, plus 2 in closed asides; Advanced 11 min, plus 1 (audit_pages: 8,768 core words, 373 closed).

**Ledger.** 36 units: core 28, depth 5, fat 1, owned 2 (Horowitz's energy per bit to lesson 3; the Chip atlas to the root). ledger.py check: 0 problems.

**Moved to Advanced.** A1 every input and every busy fraction (the low-duty runs the model cannot explain); A2 how the driver's power reading behaves (why watts only over seconds); A3 the runs flagged under 600 W (L1 stream, fp16 accumulate, mxfp8); A4 watts and pJ per FLOP across nine chips from TPU v2 to B300 (MI455X dropped in round 1) (the earlier page's chart, checked), with the B300 pairing and Horowitz's figures; A5 TDP, TGP, TBP; A6 how to rerun; A7 mistakes and interview questions.

**Corrections and findings.**
- The inventory's "B300 power example mixing SKUs (12%, not 21%)" is itself wrong: GB300 NVL72 lists 360 PFLOP/s bf16 with sparsity, 180 dense, 2.5 per GPU, and NVIDIA's blog (22 Aug 2025, Table 2) gives Blackwell Ultra up to 1,400 W: 0.56 pJ against the H100's 0.71, 21% less, as the old page said. The 12% divides GB300's power by the 8-GPU B300 server's 2,250. A B200 in a GB200 NVL72 is 0.48 pJ, so Blackwell Ultra costs more per dense bf16 FLOP than Blackwell.
- The driver's "instant" power field read the same as the board average on this card, so bursts are not readable directly; the burst powers are derived (pause power 86 W assumed, 60 to 110 W tried), and only the 100, 90 and 80% runs are used in the main line.
- A second, undocumented power limit holds some kernels at about 485 W with the power-cap flag set (lesson 3's L1 stream, fp16 accumulation, mxfp8); its cause is left open.
- The world's ready idle (91 W) and this run's (86 W) differ by run; the deep idle was 10.6 W here, 10.0 in the world, 7.5 in an earlier run of this script.

**Runs.** 2026-12-18, GPU 0, driver 590.48.01, torch 2.15.0+cu132; logs in the bench's data folder (`l7_run1.log` to `l7_run3.log`); counters, idle and warm rerun with memory clock and fan logging (run 3).

## Review round 1 (2026-12-18)

Cold read 4 everywhere except sections 3 and 5 (3); the expert found 6 errors. Applied:
- Section 5 no longer calls the 80%-busy point "uncapped" (the flag was set in all three duty runs). The bench cannot set a cap; GPU 1's 575 W board was considered and rejected (a different chip with its own V-f curve). Zhao et al.'s measured A100 cap is now the main evidence; the bench's two points are labelled a model of a cap (16% fewer watts, 5% speed, 11% energy per FLOP).
- Boost and the power limit now come before the V-f curve (sections 3 and 4 swapped): the controller acts on an averaged power (612 W read before the clock fell; 19 ms bursts above 600 W left the clock unmoved), so the burst experiment tests it. What stopped the 80% run at 2,820 MHz under a 585.5 W average is stated as not shown. The k range is given per pair (100-80%: 2.6 to 2.8; 90% alone: 2.3 to 2.6; three-point fit 2.68). The voltage figure is now "at most about 7%" (5.5% if nothing is subtracted).
- The instant field leads the average by about half a second to a second in both directions, and both refresh about every 0.5 s (section 4 aside, A2, the boost figure).
- Section 6: 12 W rose at a clock 15 MHz lower. Section 1: "9% slower" (zeros 10% faster); fp32 argued from energy per tick (272 against 226 nJ); the ordering of 10% nonzero against ±1 goes in a closed aside as a likely reading; the ones and signs rows may be thermal.
- The MI455X row is dropped from A4: AMD lists 5 PFLOP/s dense bf16 but no board power. "A fifth" became "a sixth to a quarter" (B200 0.48 / 2.74 = 0.175).
- Names: "ready power" (86 W: leakage, idle clock, memory, fans, conversion) is distinct from static power; the boost clock is distinct from boost; "mostly leakage" for 1.6 W per degree; light loads stop near 2,950 MHz for a reason the driver does not report.
- The power dip at batch 8 and at 7B batch 64 is stated as not explained. Exponents are bracketed. 601 W is explained (99.9% busy). Driver, NVML, CUDA events, GPU module, Blackwell Ultra and PFLOP/s are introduced. Zhao's 4.8 C is marked as the paper's main estimate. "Summary for later". Lessons 4 and 5 are linked.
- Paid for: section 1's derivation, the input-order note and the voltage estimate became closed asides; GTX 980 voltages and the B300 against B200 comparison moved to Advanced; the opening, section 2, section 3, section 6 and the closing were tightened.
- Reading: 38 min, plus 3 in closed asides; Advanced 11 min, plus 1 (8,828 core words).

## Review round 2 (2026-12-18)

Cold read: every section at 4 or 5 except section 5 (3). Expert: no errors, 5 doubtful. Applied:

- Section 5: the bench model opens with two plain sentences (the 80%-busy burst as a job with no cap; the 600 W point as the same job under a cap 16% lower). The slider is labelled "Model's cap", and its caption says the board cannot be set above 600 W, so caps above it stand for caps on the imagined 713 W job. Zhao et al. give no default limit for the A100 or the V100 and do not say what the 60% cap is a share of (checked in arXiv 2402.18593v1: no TDP, default or maximum power is given). The page says so instead of giving defaults from another source. Their saving is about twice the model's; the paper gives no reason, and the page says so. GPU 1 is now "another RTX 5090 with a 575 W default limit, its own die and V-f curve". The temperature is now "2 to 5 C depending on the estimate" (OLS -4.78, matching -2.60, bias-adjusted -2.04).
- Closing: the 149 W is split with lesson 3's DRAM energy per byte less its idle (184 pJ, not 238, which includes the 91 W idle that the ready power already counts): 988 MB x 417 steps/s = 412 GB/s, about 76 W; 73 W not split. The labels are now "Ready power" (at working clocks, not "the idle clock") and "What the work adds"; the token figure's line follows.
- Section 1: C is all of the chip's capacitance and a is the fraction switched. For fp32, the likely reason (a 24-bit significand multiplier against bf16's 8 bits, lesson 5's square law) is marked not measured. The lower voltage is pointed to section 4, and the expert's 591 W (9 W under the limit, flag set) is noted. The +1 or -1 row's cap and the 63 C step ("section 6") are now in the table note.
- Sections 3 and 4: both power readings are introduced in section 3's main line. The 19 ms bursts are now "as section 4 will show". The figure caption points to section 3 and says "half a second to a second". The voltage is now "about 5.5 to 7.6%": the ready power was read at 45 C and the runs at 67 C, so at 1.6 W per degree about 121 W is taken off; computed in lesson_numbers.py.
- Smaller: 2,647 (10 s duty run, as lessons 2 and 6) against 2,655 (section 1's 8 s run). The per-FLOP figure is now 564 pJ on lesson 6's 0.999 GFLOP. The 7B's 457 W is explained by its DRAM rate, 14.15 GB x 93 = about 1,316 GB/s, in a closed aside. The 575 W rating is noted against the 600 W board limit. The 1.83 GHz arithmetic is given (989.5 / (132 x 4,096)), and the H100 and MI300X are introduced where first used.
- Paid for: the second-limit table moved into a closed aside in section 3, and the batch-power notes into one in section 7. The wrong-idea boxes, the driver-counts paragraph, the capping definition and the figure caption were trimmed. Reading core 8,823 words (audit) against 8,828 in round 1.

## Review round 3 (2026-12-18)

Cold read: sections 4 and 5 at 3, the rest at 4. Expert: one error (the 7B aside), three doubtful. Applied:

- Sections 4 and 5 are now built on one table. Section 4 opens with one plain sentence: a limit only picks a point on the curve, and the bench made the GPU pick higher points by running in bursts. Its one table gives clock, derived burst power, TFLOP/s in a burst and energy per FLOP for the three points (2.72, 2.91 and 3.07 pJ; each FLOP is 13% dearer at the top; `vf_rows` in lesson_numbers.py). The method's caveats are in one closed aside: the pause power, the ranges, the flag at 585.5 W and the limiter at 70% busy and below. "Flatter at the bottom, steeper at the top" is dropped. Section 5 reads its cap off section 4's table: the 80% row is the higher point on the same curve, no longer "a job with no cap". Its own table, and the sentence that did not parse, are gone. Speed falls 5% for 6% of clock because the bursty rows do about 1% less per GHz (82.5 against 83.5), probably from the first call after each pause (not measured).
- Zhao: NVIDIA's data sheets (read 2026-12-18) rate the A100 at 250, 300 and 400 W and the V100 at 250 and 300 W. A 175 W cap is a 30 to 56% cut, which is given as the likely reason the saving is about twice the model's (marked as our inference). The A100 and V100 are defined in a clause each.
- The expert's error is fixed: the 7B's DRAM rate (1,316 GB/s at 184 pJ a byte, about 242 W against 76 W) covers three quarters of the 222 W gap; the rest is not split.
- Section 1: fp32's multiplier is now "in part", with lesson 5's rates (90 x 576 = 51,840 one-bit products against 245 x 64 = 15,680 per SM per tick). Operand delivery is named as possibly as large. Ones flip the running sums' bits. The 83.3 is 96% of the datasheet's 87.0 per GHz. The activity factor a counts full charge-and-empty cycles, in both the definition and the aside.
- Section 2: power conversion is explained in a clause, and the figure caption says the first drop comes while the clock rises. Deep idle and "idle" are named in the main line.
- Smaller: 575 W against 600 W in section 3; "You need" says the clause used from each of lessons 4 to 6 is restated; "Since the driver loaded"; the thermal flags; "idle floor" is now the 86 W ready power. In the closing, lesson 3's subtracted idle (91 W at working clocks) is named and the 76 W is marked an estimate. "Lesson 6 (coming)" is kept until lesson 6 publishes.
- Paid for: section 5's table and duplicated method, section 4's main-line caveats and two clauses in section 3. Reading core 8,821 words (audit) against 8,823 in round 2.

## Review round 4 (2026-12-18)

Cold read: sections 4 and 5 at 3, the opening, sections 2 and 6 at 5, the rest at 4. Expert: no errors, three doubtful. Applied:

- Section 4: the burst method is now a four-step list. The controller sees an average; a 19 ms burst may draw more than 600 W, so 713 W is a burst's power, allowed because the limit is on the average; pauses lower the average and the clock stays up; the average and the pause power give the burst's power. "A limit decides which clock..." is replaced by "the three rows are three points on one curve". k is named in the main line before the aside uses it. The averaging window is not given as "about a second": its length is not documented and the bench did not measure it.
- Section 5: on the model's curve (k 2.68) a 30 to 56% cut would cost 12 to 27% of the speed and save 20 to 40% of the energy per FLOP (`zhao_curve_*` in lesson_numbers.py). Zhao measured 5 to 8% and 22 to 24%, so the likely reason is a job whose speed follows the clock less (memory-bound serving), marked as our inference. The per-GHz guess now says "longer pause". The slider caption is one plain sentence.
- Section 1: the 3.3 times more one-bit products against 20% more energy per tick is explained (the multipliers are only part of the energy). The bf16 figure stays at 245: that is lesson 5's bf16 run on random data; its 246 is the fp16 and zeros figure.
- The section 2/6 contradiction is fixed: section 2 now says the 10 s window was at one clock (2,932 MHz), inside the 60 s run that later stepped to 2,917.
- Section 7: the lower clock explains under 2 times of the datacenter advantage (H100 at 1.83 GHz against 2,655 MHz, raised to 1.68, gives 0.54; `h100_clock_factor`). The rest is not split. The closing links lesson 3's 91 W to this lesson's 86 W ready power.
- Smaller: the first caption explains the L1 stream and the DRAM read. A2 is retitled "The power and voltage readings", so both pointers to it are right.
- Paid for: section 6's thresholds paragraph merged into the definition, section 4's H100 watts clause, section 7's At scale sentence, and caption trims. Reading core 8,818 words (audit) against 8,821 in round 3.

## Review round 5 (2026-12-18)

Cold read: sections 4 and 5 at 3, section 6 at 5, the rest at 4. Expert: no errors, five small points. Applied:

- Section 4: the 80% run is now worked in the main line before the table. Busy fraction is defined; bursts of about 19 ms and pauses of about 5 ms (18.9 x (1/0.797 - 1) = 4.8 ms); (585.5 - 0.203 x 86) / 0.797 = 713 W. The clock held 2,820 MHz with the flag set though the average was under 600 W (cause unknown). The burst is taken to stand for continuous work under a 713 W limit. The step list says the average need not climb back to 600 W.
- Section 5: the model's cap is that 713 W point brought down to 601 W, a model, not a measurement. An administrator could set 400 to 600 W; the bench did not test it. The summary now says "in the bench's model".
- Section 1: one clause on why energy per tick sets the clock (power = energy per tick x ticks per second). bf16 stays at 245, not 246: lesson 5's bf16 run (l5_formats.json, 221.3 TFLOP/s at 2,655 MHz) gives 245.2, and lesson 5's own table prints 245; the 245.7 the expert quoted was not found in lesson 5's runs.
- Section 7: the exponent is shown as k - 1 = 1.7 with the stated k = 2.7, so (1.83 / 2.655)^1.7 = 0.53, "if the bench's curve held that far down". The rest is design: both chips are on TSMC 4N (lesson 2's chip data), and the H100 has fewer SMs (132 against 170) but 8 times the bf16 FLOPs per SM per clock (4,096 against 512 = 209.5 TFLOP/s / (170 x 2.407 GHz)). Section 4's At scale now says "wider units", and the prefill prompts are 128 tokens (l7_tokens.json).
- Smaller: 12 to 26% (k = 2.7 as stated; the script now uses 2.7 there); the Advanced link title "A2 The power and voltage readings"; "not leakage alone" on the 86 W. The closing's 76 W is in plain words, with whether 184 pJ holds at 412 GB/s marked not measured. Whether a lower clock would save the token energy is also "not measured". Lesson 6 is linked.
- Paid for: step 2's repeat, two code lines, the per-GHz parenthetical, and the wrong-idea box, Llama 3 and Google At scale trims. Reading core 8,911 words (audit) against 8,818: +93, under the worked example's net +97.

## Review round 6 and final polish (2026-12-18)

Sixth newcomer read: the opening, section 6 and the closing at 5; sections 1, 2, 3 and 7 at 4. **Sections 4 and 5 ended at 3.** Expert: no errors, four optional points (all applied). What the polish changed:

- Section 4 (ended at 3): two plain sentences now come before the step list. The curve needs only the same work at several clocks with the power each draws, and whatever makes the GPU settle on a clock, a burst at that clock still gives one point. Step 3 states the observed fact: the clock held through the pauses, 2,820 to 2,827 MHz in every sample of the 80% run, from l7_duty.json. The one assumption is stated: a burst draws what continuous work at that clock would, apart from temperature; continuous work would run hotter and leak more, so 713 W is, if anything, low (the 80% run reached 63 to 67 C). The fix list's suggested reason for k under 3 ("the voltage rises less than in proportion") was not used, because the runs contradict it. With the 86 W ready power taken off, the rest grows as the clock to 3.1 (`k_less_ready`; the voltage aside's 6.9% for 6.5% more clock). The page now says k is under 3 mostly because the ready power does not grow with the clock, and that k may differ lower down.
- Section 5 (ended at 3): the direction is plain: an imaginary board allowed 713 W, capped down to the 601 W point, a model. The slider caption says the same. A clause explains why memory-bound work follows the GPU clock less: DRAM has its own clock, which stayed at full speed under the bench's cap (section 2's table, 13,801 MHz). The per-GHz figures have their unit.
- Section 1: 24 and 8 are named as significand bits (576 and 64 one-bit products), and the rates are named as lanes against tensor cores. The count moved into a closed aside. bf16 stays 245, which the expert agreed with (221.3 / (2 x 170 x 2.655) = 245.2).
- Section 7: why k - 1 (energy per FLOP is power over a FLOP rate that grows with the clock); TSMC 4N as the chipmaker's process; 512 is the bench's half-rate dense bf16 row in FLOPs, and half of the factor 8 is the GeForce half rate. The H100 comparison moved into a closed aside, and the main line keeps "under 2 times; the rest is design".
- Closing: "(91 W, its counterpart of this lesson's 86 W)".
- Paid for: the fp32 count and the H100 arithmetic moved into closed asides. Reading core 8,938 words (audit) against 8,911: +27, under item 1's sentences.
