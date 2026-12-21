# Checker v2, lesson 6

Overall: every EXPLAIN BACK is correct. I found no statement that contradicts the lesson. The gaps are omissions and one overstatement.

## Per section

**Opening.** Correct. Skipped: the setup (Transformers backend, flags, loads), and that 16.3 is a whole-run figure while 13.9/15.2 come from a batch-full window. The reader's own LOST AT note shows the lesson does not make that clear until the section 6 aside.

**1 Process split.** Correct and complete for the main line. Skipped: the 702,464 vs 236,544 reasoning, the A + DP + N count. Nothing added.

**2 Engine loop.** Correct. Skipped: the "other 3 still waiting" detail and the block-release timing (aside).

**3 Scheduler.** Correct. Skipped: the computed-vs-total-tokens model and the stop-admitting-when-blocks-run-out rule (L1540).

**4 KV cache manager.** Correct. Skipped: why naming happens before the step runs.

**5 Model runner.** Correct. Skipped: the seven-step walk.

**6 CUDA graphs and the puzzle.** Mostly correct, with one overstatement. "Graphs for every mixed step or none change nothing": the lesson says the mixed-step price stays (24.6, 24.4, 23.9 ms). Throughput does drop with eager (16.3 to 15.8; 13.9 to 13.6). Skipped:
- the cached-context table (price rises with context, 17.6 vs 3.9 ms per 100k tokens);
- the evenly spaced row (12.5 a second) and its aside answer (79.9 ms per request);
- the fit's "constant about 0" and the "off by 0.5 ms" check;
- the 512-token capture limit and the B200 contrast;
- the "about 4.5 more reads" inference;
- the lesson's own caveat that no GPU trace was taken.
Nothing added.

**7 Async.** Correct. Skipped: the "at most two steps in flight" limit and the CUDA-event aside (9.73 to 9.96 ms).

**8 Knobs.** Correct. Skipped: the knob table, FlashInfer's 4,571, the 4,118/4,128/4,173 reconciliation. "Triton 12% more, mostly the mixed-step price" matches "most of that gap".

**9 Metrics.** Correct. Skipped: the symptom table and the 117 vs 33.5 ms numbers. The mechanism is paraphrased correctly.

**10 Kernels.** Correct. Skipped: Marlin, DeepGEMM, the CUDA_HOME fix, cuobjdump.

**Summary.** Correct as a gist. Skipped: the formulas and the puzzle table.

## Where the lesson itself is probably unclear

1. **Section 6 puzzle (most serious).** The reader's explanation drops the cached-context table and the evenly spaced check, the two hardest parts, and softens the eager result. This suggests that sub-part is hard to hold. The slope (17.6 ms per 100k) times the stated 169,000 cached tokens gives about 29.7 ms, not 24.6, so an intercept is implied but never stated. The summary formula repeats this without the intercept.
2. **Opening comparison.** Whole-run 16.3 against a batch-full window, and the averaging of 13.9 and 15.2 into 14.6, are asserted without a reason in the main line.
3. **Section 3 "Why the two differ".** The explanation is one dense note under the table. The table's own figures (0.17 x 4.4 against 0.51 x 1.8 prompts per step) seem to point the other way until section 6.
4. **Why attention is excluded from graphs, and why vLLM makes one call per layer.** The reader's questions show the lesson gives no reason why packing needs one-token queries. The explanation restates the claim without the reason.
5. **Section 9 log-probability sentence.** It is long and stacks SentencePiece, the marker and the JSON serialisation. The explanation compressed it correctly but needed the "why JSON" step supplied.
6. **Section 10 FlashInfer row.** Driver, runtime library and compiler are never separated, so "second copy of CUDA" is weakly grounded.
7. **Section 8.** The check column uses /metrics names before section 9 introduces them.
