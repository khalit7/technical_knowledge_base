# Checker v5: lesson 6 against the reader's EXPLAIN BACK answers

Overall: the explanations are correct; one overstatement, no contradictions. Omissions are mostly details the lesson puts in asides.

## Per section

- **Opening:** correct and complete on the two measurements and setup. Skips that 18 a second exceeds what the desk serves, and lesson 5's "about 14".
- **1 Process split:** correct and complete.
- **2 Engine loop:** correct.
- **3 Scheduler:** correct (order, preemption, admission rules, 17%/3.42 vs 51%/1.79). Skips prefix-cache lookup, chunking to the leftover budget, and why the closed loop does better (the price).
- **4 KV cache manager:** correct (three calls, naming before the step, free order, 3,072 of 3,696).
- **5 Model runner:** correct but incomplete. Skips choosing the launch, preparing attention metadata, the 28-layer forward pass, and sampling with a copy back that is not waited for.
- **6 CUDA graphs:** correct (full up to 256, piecewise up to 512, eager above, 1.0 and 1.6 ms). Skips the capture sizes and the B200 note.
- **7 Mixed-step price:** correct and strongest (head packing, 7 heads, about 4.5 reads, 16.0 / 14.5 / 12.5). Skips the worked step 496, the by-cache table, that the decodes' attention slows (not the prompt's), the full-graph reason (graphs recorded with one-token queries; only the piecewise reason is given), and eager's throughput loss.
- **8 Async:** correct and complete.
- **9 Knobs:** correct. Skips the lesson's caveats (FlashInfer; 9% in this lesson's runs).
- **10 Metrics:** mostly correct. Flag: "The 85 ms first-reply delay was the API server dumping the tokenizer to JSON". The lesson gives 79 ms to the dump and says the other 4 to 10 ms are "likely" other one-time work, not measured. It also omits that only the first log-probability request pays, not plain ones.
- **11 Kernels:** correct. Skips the Marlin failure, the FlashInfer fix (own CUDA_HOME, fresh kernel cache) and the cuobjdump/strings method.
- **Summary:** the reader's note on "about 25" vs 24.6 is accurate.


## Where the lesson itself is probably unclear

1. **Opening:** the compared rates are measured differently (whole run counted as requests; one window, answer tokens ÷ 256), beside lesson 5's "about 14". The reconciliation (13.9, 15.2, 14.5) is only in a closed aside in section 7.
2. **Section 3:** "the price" is used before section 7 defines it.
3. **Section 6:** "Graphs for every step that carries a prompt, or none at all" refers to a setting first tabulated in section 7's aside. The B200 is "the same NVIDIA generation as the RTX 5090", while section 11 uses "generation" for the major compute capability, where sm_100 and sm_120 differ.
4. **Section 7:** head packing is explained at code level (64-row tiles, max_seqlen_q == 1, line numbers) with no plain picture of why a tile reuses a loaded key-value block. The price appears as 24.3, 24.6, 25.1 and about 25 with no main-line note that these are one quantity from two fits.
5. **Section 1:** "layers split across both cards, so each holds half of every weight matrix" mixes two kinds of split.
6. **Section 4:** a block name is "a hash of the block's tokens" (lesson 4 reportedly taught a chain); nothing says what happens when a shared block is freed while others use it.
7. **Section 10:** why a log-probability needs a word-start marker is only in the aside.
8. **Section 11:** the "AT SCALE" heading has nothing under it (a real defect).
9. **Section 5:** "row" and "slot mapping" may clash with lesson 3's "slot" (the reader's note; not checkable from these two files).
