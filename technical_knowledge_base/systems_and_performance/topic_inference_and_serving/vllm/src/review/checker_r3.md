# Checker v3, lesson 6 (Inside vLLM)

## Verdict per section (explain-back against the lesson)

Overall the explanations are correct. I found no statement that contradicts the lesson. Differences are small omissions and a few additions.

- **Intro/puzzle**: Correct. It says "answers a second" where the lesson uses requests for the closed loop and prompts or answers for the window. It does not say that 13.9 (prompts read) and 15.2 (answers finished) are two rates over one window. The lesson defers this to the section 7 aside.
- **1 Process split**: Correct and complete. It skips the process table (55 and 68 threads, memory figures), the tensor-parallel count, and the sampling settings that travel with the request. Not material.
- **2 Engine loop**: Correct. It skips "a request that arrives mid-step waits for the next turn" and the check-yourself timing (freed in step 41's schedule, or step 42's with async). Added nothing.
- **3 Scheduler**: Correct, with one broadening. "Admissions stop at the first one that does not fit" is narrower in the lesson: admissions stop when there are not enough free blocks; a budget shortfall only cuts the prompt into a piece. It skips the table's requests row (4.4 against 1.8) and the "no admissions in a step that preempted" rule.
- **4 KV cache manager**: Correct and complete. Matches the "64% of 3,696 blocks, nobody preempted" figures.
- **5 Model runner**: Correct. It omits the staged writes and the seven-step list order, which it does list loosely. Its "cannot afford milliseconds of CPU" is the lesson's argument.
- **6 CUDA graphs**: Correct. Added: the 0.5B 5.77 to 2.40 ms figure appears only in the reader's misconception line, not in the lesson (the lesson cites only 4.66 µs per launch). It skips the 9.72 against 9.70 ms comparison (default against piecewise-only) and the capture costs.
- **7 Mixed-step price**: Correct and the most complete. It skips the fitted step model (0.099 ms per decode, 30.0 ms per 512 prompt tokens, 24.6 ms once), the lone prompt at 1 user paying nothing, eager still losing throughput, Triton lifting the closed ceiling to 17.7, and the 17.6 against 3.9 slope check (about 4.5 reads). Its three arithmetic results (16.0, 14.5, 12.5) match the lesson.
- **8 Async**: Correct and complete.
- **9 Knobs**: Correct. It skips the table's per-knob detail (by design) and "Triton is also faster at 1 user, why not measured".
- **10 Metrics**: Correct. It skips the 117 ms against 33.5 ms numbers, the 7 starts, and that the 79 ms likely delays other streams.
- **11 Kernels**: Correct. It skips the three-layer definitions (driver, runtime, compiler) and the Marlin gloss. The method it reports is faithful, including the lesson's own "driver, compiler, linker".

## Where the lesson itself is probably unclear

1. **Section 7 opening**: the price is defined against "decodes and prompt tokens on their own" but how that baseline is known sits only in the closed aside. The 3.9 ms per 100,000 cached tokens has no origin in the lesson text. The explain-back reproduces the mechanism well but not the fit, which supports this.
2. **Section 2 "the same three calls"**: the step list names schedule, run model, sample and update. The sources list four calls. The summary lists a different count.
3. **Section 3 "The table looks reversed"**: the expected direction is never stated.
4. **Section 6**: why graphs save about 1.0 ms at 1 user when "the GPU seldom waits"; why piecewise-only equals the default (9.70 against 9.72); why attention cannot be in a piecewise graph.
5. **Section 11**: the method says "driver, compiler, linker", but the layers defined are driver, runtime, compiler.
6. **Section 1**: why extra threads in the engine core do not fall foul of the GIL. The 702,464 against 236,544 token-room jump is also left to the reader.
7. **Section 10**: "event loop" is used without explanation, and the "log did not slow the server" claim compares two numbers from the same logged run.
8. **Section 7 table column**: "18 a second: requests a second" mixes a ceiling (default 13.9) with a run-length effect (Triton 15.3). The aside explains this, but the main line does not.

## Factual error in the lesson text found while checking

The summary's "puzzle answered" table cites section 9 for the first-log-probability delay. It is section 10. (The reader found this too.) All other arithmetic I rechecked is consistent: 24.6 ÷ 3.42 = 7.2; 24.6 ÷ 1.79 = 13.7 to 13.8; 62.5, 69.1 and 79.9 ms per request; 61.5 ms in fours.
