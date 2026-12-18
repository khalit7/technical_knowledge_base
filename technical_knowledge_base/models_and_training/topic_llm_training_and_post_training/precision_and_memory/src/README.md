# Precision and memory: what a training step costs (src)

Build: `bash build.sh` writes `../index.html`. It first runs `make_data.py`, which reads `out/*.json` and writes `parts/22_js_pm_0data.js` (window.PMD) and `out/page_numbers.json`; every `[[key]]` in the parts is replaced from that file (the build prints `MISSING NUMBERS` if any key has no value), so every number on the page traces to a script output. It includes the world's `../../src/world/world_draw.js` (the pipeline figure) before the page's scripts, and puts `reading_time.txt` in the header.

Measurements: `measure.py <part>`, run with the world's venv from the repo root or through `sh run_gpu.sh <python> <part> ...` (the bench lock from `.claude/skills/explainer-page/scripts/lock.sh`, one acquisition, waiting up to an hour, touching the lock every 5 minutes). Parts and outputs:

| Part | What it measures | Output |
|---|---|---|
| `formats` (CPU) | limits and gaps of fp32, bf16, fp16 with `torch.finfo` and `torch.nextafter` | `out/formats.json` |
| `ledger` | `torch.cuda.memory_allocated` at each point of the third step and the saved tensors (`saved_tensors_hooks`, counted once per storage, by module) for wren and heron in fp32, bf16 autocast, pure bf16 and bf16 with checkpointing | `out/ledger.json` |
| `underflow` | wren at birth and robin-base on wren's first batch: logit gradients and whole-model gradients in fp16 at scales 1, 1,024 and 65,536 and in bf16, against fp32 | `out/underflow.json` |
| `runs` | five 3,000-step wren runs (fp32, bf16 autocast, pure bf16, fp16 without and with GradScaler), the world's schedule and window order, seed 0, with probes of the weights' moves every 250 steps | `out/runs.json` |
| `batch` | heron's peak memory against the batch (8 to 256) for fp32, bf16, bf16 with checkpointing; step time with and without checkpointing | `out/batch.json` |
| `r1extra` | review round 1: the SM clock under a 14 s bf16 load (`nvidia-smi`) and MFU against the batch for wren and heron | `out/r1extra.json` |
| `r2` | review round 2: the unscaled fp16 run's two candidate mechanisms: a run with only the output layer in fp32, and the unscaled model's logits rounded to fp16 when scoring (with the scaled run as control) | `out/r2.json` |
| `speed` | matmul TFLOPS at 8,192 cubed; FLOPs per step with `FlopCounterMode`; step time, tokens a second and peak memory for wren, robin, heron in fp32, TF32, bf16 and bf16 with `torch.compile`; AdamW fused, foreach and loop | `out/speed.json` |

GPU time used: about 7 minutes of work in one acquisition (2026-12-16), after a first attempt that crashed within a minute; round 1 reran `runs` (now also scored in fp32, with logit probes) and `r1extra`, about 5 minutes in one acquisition. `band.py` (CPU) checks the fp16 rounding of wren's birth logit gradient (`out/band.json`). Page checks: `node src/check_page.mjs index.html <shots dir outside the repo>` from the repo root (figures drawn, the stepper's autoplay, list and last step, reduced motion, no NaN or sideways scroll in any tab).

## Rebuilt as lesson 3 (2026-12-16 course)

A new page: lesson 3 of the from-zero course (`../../src/course.md`). There was no page before, so there is no "before" reading time. Reading 34 min (closed asides and checks 2 min more), Advanced 10 min, Further reading 2 min (audit_pages, 230 words a minute). The length is what seven core ideas with a measured instance each need; mechanics (format bit layouts, GradScaler's rules, byte conventions, the activation count tensor by tensor, checkpointing variants, the speed table, FP8) sit in Advanced.

What the lesson covers, and the line with neighbouring pages (course.md): Numerical computing for ML keeps float formats and loss-scaling theory; Performance math keeps the general memory and MFU accounting. This lesson applies both to the world's wren and heron, re-defines each idea in a clause and links them, and owns the measured training-step ledger on the world and the practice (what to turn on, what it costs). OWNERS.md is unchanged.

Sections: 1 floating-point formats; 2 mixed precision and master weights (three wren runs: mixed matches fp32, pure bf16 ends 0.028 nats worse as its unchanged weights grow to 82%); 3 loss scaling (99.1% of logit gradients underflow in fp16 at birth, yet the step's direction keeps cosine 0.993; unscaled fp16 ends 1.7 nats worse, scaled matches bf16); 4 model states (heron's ledger stepper, 16 bytes per weight); 5 activation memory (40 sbh per block measured, 672 MB per heron block); 6 activation checkpointing (14.6 to 4.7 GB at 1.23 times the step time; 256 windows fit); 7 MFU (36% wren, 58% robin, 71% heron; compile and fused AdamW measured).

Inherited from the inventories: the activation formula from Distributed Training (inv_a) is derived in A5 (Korthikanti's 34 + 5as/h term by term, which the old page quoted without derivation) and set beside the measured 40 on the world's model; the float formats from Quantization (inv_b) are in section 1 and A1 with the limits computed by `torch.finfo`, linked to Numerical computing. Units the old pages still own stay there.

Ledger: 420 units: core 319, depth 98, fat 3 (the tab list with the reading-time line and the Advanced tab's two navigation sentences); `ledger.py check` 0 problems.

Untested readings, labelled on the page (as of round 2): the source of the unscaled fp16 run's last 0.08 nats (section 3); why compile lowers peak memory (section 7); that the burst ran before the power limit pulled the clock down (section 7); why AdamW foreach was the slowest on heron (section 7).

## Review round 1 (2026-12-16)

Scores: opening 5, sections 1 to 7: 4, 4, 3, 4, 4, 5, 3, summary 5; no explain-back error; the expert found 5 errors. Reports: `review/2026-12-16_{coldread,checker,expert}_v1.md`. Every number was verified against our own outputs before use (one GPU job, `runs` and `r1extra`, plus `band.py` on CPU).

- Unscaled fp16 held-out loss: the world's `heldout_loss` scores under bf16 autocast, and that run's logits drift to a mean of 696, where bf16's gap is 4. Scored in fp32 it is 3.111, not 3.555: 1.3 nats worse than bf16, not 1.7. Every run is now scored both ways (the other four agree within 0.0003); the page quotes fp32 scores and section 3 says why scoring precision matters.
- Section 3 rebuilt (it was at 3): a table in section 2 of where every tensor of the step lives under autocast; where the logit gradient becomes 16-bit (backward narrows it before the output layer's multiplication); the mechanism, measured: 96% of the pushes down on wrong rows are lost, so each position's sum is −5.9e-5 instead of 0, the logits rise together in the run (0 to 288 at step 1,000 to 696), and learning slows. That the lost pushes cause the slower learning is labelled as our reading.
- Section 1: underflow is below half of 2^-24 (3.0e-8); between that and 6.0e-8 values round up (0.88% of wren's birth gradients; the 99.1% holds); subnormals named, normal and subnormal limits kept apart; the sources of 0.02 (the world's init spread) and 0.00003 stated; the H100 gap now names the units (tensor cores against ordinary cores, TF32 494.5).
- Section 4: ZeRO's 2 + 2 + 4 + 4 + 4 is fp16 (bf16 the same size) with no fp32 gradient; pure bf16's 1.24 GB is 6 bytes per weight between steps.
- Section 5: the total adds up (16 blocks 10.76 GB, logits 273 MB, final norm 67 MB, output layer 42 MB); the 16 bytes of linear inputs named by layer; why fp32 activations are 17.6 GB, not twice 11.1; Llama 3 8B's count labelled GPT-style, the true count higher.
- Section 7 (it was at 3): a table of the peaks divided by (units, published peak, measured product) and PyTorch's TF32 setting; attention's products beyond 6N (12 × layers × T × d, 4% to 13%); the clock measured under load, 2.66 GHz at the 600 W limit, with the excess over 209.5 labelled as our reading; the batch effect measured (batch 8: MFU 11% on wren, 49% on heron); compile times for both models; the robin-base check now explained by attention (57%), not evaluation time; the foreach result with the L2 reading, labelled.
- Opening: both peaks at batch 64 (14.6 and 20.6 GB), and GiB against GB said once.

Reading 39 min after round 1 (34 before; the additions are the tensor table, the mechanism and the peaks table), Advanced 10, Further reading 2. Ledger re-keyed for the rewritten sentences: 420 units, 0 problems.

## Review round 2 (2026-12-16)

Scores: opening 5, sections 1 to 7: 4, 4, 3, 4, 4, 5, 4, summary 5; no explain-back error; the expert found 1 error. Reports: `review/2026-12-16_{coldread,checker,expert}_v2.md`. One GPU job (`measure.py r2`, about 2 minutes) tested section 3's two candidate mechanisms before teaching either.

- Section 3, new approach (at 3 for two rounds): the main line is now the problem (with the sign convention), where the gradient becomes 16-bit (the backward of a cast casts the gradient back to the input's format), the underflow (99.1% at birth, still 97% at the last step), the result (3.111 against 1.845) and the test of the two mechanisms. (a) Lost signal: a run with only the output layer in fp32, so its logit gradients cannot underflow, ends at 1.925, 94% of the way back to the scaled run. (b) Lost resolution: rounding the unscaled model's logits to fp16 (spacing 0.5) when scoring raises the loss by only 0.007 (3.197 to 3.204), and recentring gives it back. So (a) is taught as the measured cause. The row sums, the drift with its two controls (scaled fp16 at −3.35, fp32 output layer at −3.4, against 696) and the scoring precision moved into closed asides; the untraced 0.08 is said to be untraced.
- Expert error, the clock: the burst of 236 needs 2.71 GHz; the first sample read 2.87 GHz before the 600 W limit, which held the cores at 2.65 GHz; the sustained 221 TFLOPS is 96% of the 230 that clock predicts. Moved into a closed aside with the foreach reading.
- Section 7: where 12 × T × d comes from and that it counts the full T × T (as PaLM's formula and the counter do; a causal kernel skips half); a fused multiply-add is 2 FLOPs; the fp32 product at 64.5% of its peak; the changing denominator in the main line; compile's lower peak memory labelled as a reading.
- Section 1: the normal and subnormal limits moved into an aside; the gaps above 1 tied to the mantissa bits (2^-23, 2^-10, 2^-7); the gap described as stepping at powers of two; speed, not memory, as the reason for 16 bits, matching the summary.
- Section 2: master weights are the parameters themselves; what "the same error every step" means; what the fp32 .grad buys; pure bf16 does not separate weights from m and v (DeepSeek-V3 points at the weights) and is one seed.
- Section 4: what is freed before the peak (0.55 GB above the end of forward); the slogan reworded to four numbers per weight; the floor with gradient accumulation; temporary buffers defined.
- Section 5: the tensor-by-tensor split moved into an aside; why q, k and v keep separate copies; where the output projection's input is counted; which coefficient to use.
- Section 6: the 4.7 GB peak broken down (2.47 states, 1.46 kept, 0.81 temporary at the loss); every second block and gradient accumulation each in one clause, marked as not measured.
- Opening: 33.7 GB explained from `nvidia-smi` (32,607 MiB, 496 MiB reserved by the driver; `out/nvsmi_memory.txt`).

Reading 40 min (39 before), asides 5 min (2 before: material moved out of the main line), Advanced 10. Ledger re-keyed: 420 units, 0 problems.

## Review round 3 (2026-12-16)

Scores: opening 4, sections 1 to 7: 4, 4, 3, 4, 4, 4, 4; no explain-back error; the expert found 3 errors. Reports: `review/2026-12-16_{coldread,checker,expert}_v3.md`. No new runs; every number re-checked against `out/`.

- Section 3: the main line is now the problem, where gradients become 16-bit, the underflow at birth, the result (3.111 against 1.845) and one sentence of the measured cause (an fp32 output layer recovers 94% of the gap). The diagnosis moved into one closed aside, "Why is it the zeroed pushes, not the drifting logits?": both tests; that the fp32-output-layer run removes both causes at once, so the rescoring (+0.007) is what rules out the rounding, and only for the final logits; that those scores use the first 2,000 windows without autocast, unlike 3.111 on all windows; cosine defined there. Lost gradients are called zeroed pushes, never "loss".
- Expert errors: the 97% claim removed (it counted all zeros, many of which fp32 also gives with logit rows spread over about 300); the fp32 `.grad` now "sums in fp32, so small contributions are not lost"; checkpointing every second block now one scheme (recomputes half, keeps the other eight blocks' activations).
- Section 2: the tensor table moved into an aside, with why the residual stream is fp32 (a block's 16-bit output is added to the fp32 stream and the sum keeps the wider format); `param_groups` and `model(x, y)[1]` explained in the code; the FP8 box defines a scale where it uses it.
- Section 1: 0.02 named as the world's init standard deviation; where 0.00003 comes from; the relative-gap clause dropped.
- Opening: only "33.7 GB usable"; the GiB, MiB and driver-reserve detail moved to section 4's sources.
- Section 4: why the third step (the second and third measured identical); the bf16 weight copies counted once.
- Section 5: the 16-byte split of the linear inputs in the main line, with the separate-copy reason explaining only its 6; the row statistics named (the softmax's log-sum-exp).
- Section 6: the bf16 copies' place in the 4.7 GB peak; why 23% is below a third (our reading: the output layer, loss, clip and optimiser are not recomputed); the aside answers first and names the decisive case for checkpointing over accumulation.
- Section 7: the AdamW variants in plain order; counting both halves of causal attention (PaLM's convention) raises MFU by a few percent; the power limit's role labelled as a reading; the repeated memory clause removed.

Reading 39 min (40 before), asides 6 min, Advanced 10. Ledger: 420 units, 0 problems.

## Review round 4 (2026-12-16)

Every number and reason in `review/2026-12-16_*_v4.md` and the lead's list was checked against `out/` or the code before changing anything.

- Section 3, why the zeroed pushes cost so much although the softmax couples the probabilities: checked against the world's model (`lm_head` tied to the token embedding; row *j*'s gradient is the sum over positions of word *j*'s logit gradient times the hidden state). The softmax couples the probabilities but not the rows' gradients, so with the pushes down zeroed each row moves only towards its target contexts; the targets' own gradients (6.1e-5) survive. The main line now says this, names only "an aside rules out rounding of the logits", and gives the cast rule its own sentences with the chain in order, plus "every gradient between layers is 16-bit". `measure.py r4` measures the output layer's rows after the unscaled and the scaled fp16 runs (`out/r4.json`); the sentence quoting it is written by `make_data.py` (labelled as our reading when `r4.json` is absent). Result (one acquisition, about 1 minute of GPU; the unscaled run reproduced 3.1105 exactly): the rows' mean length is 8.3 unscaled against 1.4 scaled, the component all rows share is 97% of a row's length against 45%, and the correlation of a word's mean logit with its log frequency is 0.07 against 0.67: the unscaled model lost the word-frequency prior, which the main line now cites as measured.
- Section 7: the attention convention rewritten: we count every pair (PyTorch's counter, PaLM); a causal kernel does about half; counting only that half lowers MFU against the published 209.5 TFLOP/s from 71% to 70% for heron, 58% to 56% for robin and 36% to 34% for wren (`mfu_*_half`, computed in `make_data.py` from `speed.json`'s FlopCounterMode counts, which count every pair).
- Section 6: the 23% explained by time, not FLOPs: the recomputation added 33 ms to the 142 ms step, so the blocks' forward is about 33 ms and the rest about 109 ms (`batch.json`), confirming the expert's figures.
- Section 5: "after recomputing the scores from Q and K"; separate q, k, v projections; SwiGLU named.
- Section 1: fp16's limits derived in the aside (bias 15, top exponent reserved, 2^-14, subnormals to 2^-24) and pointed to; the doubled "a tenth of" unnested; 0.02 lies between 2^-6 and 2^-5.
- Section 2: which sums stay fp32 (reductions and matmul accumulation); m and v in fp32 by PyTorch's default versus DeepSeek-V3's bf16; the 82% frozen yet 0.028 worse labelled as our reading; gradients between layers are bf16.
- Opening "in 32 bits"; section 4 "one forward pass" plus the KV cache, the bars summed to two decimals (2.47 + 11.54 + 0.55 = 14.56), and "marketed as 32 GB, its chips hold 32 GiB"; section 6 the residual stream as why the block input is fp32; summary table "recompiles" defined, checkpointing risk "none to the loss; costs time".

## Review round 5 (2026-12-16)

Every number and reason in `review/2026-12-16_*_v5.md` and the lead's list was checked against `out/`, the world's code or the cited source first.

- Section 3, "Why it hurts" is now three steps. Step 1: of the output layer's gradients, row *j* gets only word *j*'s logit gradient times the hidden state (defined: the last block's output after the final layer norm); the tied input embedding (fp32 residual stream, no underflow) and weight decay also act, and neither separates right words from wrong ones (the expert's error 2, checked in `tiny_gpt.py` and `param_groups`). Step 2: the pushes up (up to about 6.1e-5) survive, a wrong word's push is lost below probability 3.0e-8 × 16,384 ≈ 1/2,000, so "almost never" moves away; only weight decay pulls back. Step 3, measured by `measure.py r5` (`out/r5.json`, one acquisition, about 1 minute of GPU; the unscaled run reproduced 3.1105): the hidden states' mean vector is 92% of their mean length unscaled against 27% scaled, and the rows' mean points along it (cosine 0.997; scaled −0.77), which is why the rows share one direction (97% vs 45%, now defined in the text). The loss of the frequency order (correlation 0.07 vs 0.67, named) is stated as measured with its cause not established: rows' length barely follows frequency (0.10). The aside's 6.1e-5 now has the same sign as the main line.
- Sections 2 and 3 (expert error 3): gradients into and out of each matrix multiplication are 16-bit, the residual stream's gradient stays fp32; section 3 relies only on the narrowed logit gradient. Section 2 also says why backward runs outside autocast, what `fused=True` does, and why bf16 *m* and *v* can work where bf16 weights fail (each step changes them by 5 to 10%, above bf16's under-0.8% gap; a late weight move is 0.15%, under half the gap at 0.02; our arithmetic, labelled, since DeepSeek-V3 states no reason).
- Section 7 (expert error 1): the duplicated sentence removed; the causal-half MFUs moved after the measured MFUs; TF32 vs plain fp32 at the same peak (59,000 vs 41,000 tokens a second on heron) explained by the measured products (115 vs 68 TFLOPS).
- Section 1: subnormal defined in the main line; the aside defines the bias and says exponent 0 is reserved (why 2^-14); the "tenth" says why (wren's peak 0.003, the schedule ends at 0.0003).
- Section 5: the table now says the fp32 copy of the logits is what backward keeps (273 MB = 64 × 256 × 4,160 × 4); heron's heads (16 of 64) given where first used; the per-call casts labelled standard autocast behaviour (it caches only weight casts) and a fused QKV would save one copy.
- Section 6: "about" 33 ms; the blocks' backward about three times their forward, after the measured 4 ms optimiser (`batch.json`) and an estimated few ms for the output layer and loss; the reason given as our reading.
- Lesson 2 linked; lesson 4 no longer "being built"; the missing full stop after 0.41 GB added.

## Review: final (2026-12-16)

Six review rounds (cold read, checker, expert in `review/`), then this final polish; the lead publishes after it.

| Round | Opening | s1 | s2 | s3 | s4 | s5 | s6 | s7 | Summary | Expert errors |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 4 | 4 | 3 | 4 | 4 | 5 | 3 | 5 | 5 |
| 2 | 5 | 4 | 4 | 3 | 4 | 4 | 5 | 4 | 5 | 1 |
| 3 | 4 | 4 | 4 | 3 | 4 | 4 | 4 | 4 | - | 3 |
| 4 | 5 | 4 | 4 | 3 | 5 | 4 | 5 | 4 | 5 | - |
| 5 | 5 | 4 | 4 | 3 | 5 | 4 | 4 | 3 | - | 3 |
| 6 | 5 | 4 | 4 | 3 | 5 | 4 | 4 | 4 | 5 | 2 |

Section 3 ("why fp16 training needs loss scaling") stayed at 3 for all six rounds. The cause was measured and narrowed down (round 1: the 1.3-nat gap rescored in fp32; round 2: an fp32 output layer recovers 94% and rounding the logits costs only 0.007; rounds 4 and 5: the output layer's rows and the hidden states measured), but each round the main line grew a longer chain from the zeroed pushes to the loss, and the reader either got lost or filled in a causal step the page does not establish. The final polish changed the approach rather than the chain: the main line is now what is lost (the pushes down below about 1 in 2,000), the measured harm (the word-frequency order of the logits: correlation 0.07 against 0.67) and the deciding test (fp32 output layer, 94%), ending in one sentence; the row and hidden-state measurements moved whole into a closed aside labelled as measured, which says what they do not show (a direction shared by every row shifts every logit equally, which the softmax ignores) and that the cause of the lost frequency order is not established.

Other final-polish changes, each checked first:
- Section 6 (expert error 2): the blocks' forward and backward timed directly with CUDA events (`measure.py r6`, `out/r6.json`, about 1 minute of GPU under the bench lock): forward 43.5 ms, backward 88.2 ms (ratio 2.0, as the FLOP count says; the round-5 "about three times" was wrong), the rest 4.2 ms, clip and optimiser 5.4 ms, step 141 ms; checkpointed, the blocks' backward is 120.7 ms, the recomputation 32.5 ms (75% of the first forward, not investigated why) and the step 23% longer, under the 33% bound. The main line leads with these times; the FLOP reasoning is in an aside.
- Section 7 (expert error 1): the TF32 product goes past its published peak (115.3 TFLOPS, 110% of 104.8), with the clock as the likely reason (the existing aside); plain fp32 shown as 67.6 TFLOPS so that 64.5% agrees.
- Section 2: the DeepSeek-V3 bf16 m and v arithmetic moved to its own aside, with "relative gap" defined; one main-line clause on why the residual stream is fp32; the summary's "most of the small moves (77%)"; the table says log-softmax keeps its own fp32 output.
- Section 1: why the normal numbers stop at 2^-14 (the all-zeros exponent is reserved for zero and the subnormals); the mantissa bit count renamed k; fp32's 3.4 x 10^38 stated before bf16's "same".
- Section 5: the log-sum-exp defined and pointed to the fused-kernel box at first use; "would save only one".
- Smaller: the logit gradient stated instead of "recall"; weight tying named and explained (in the new aside); cosine similarity defined; the ZeRO paper named (Rajbhandari et al. 2020, lesson 5).

Reading 43 min (the optional asides and checks 9 min more; Advanced 10 min).

2026-12-18 (course wiring pass): held-out loss described as TinyStories' validation stories, 30% of which also occur in training (lesson 7); ledger unit 63 and terms.json phrase updated.
