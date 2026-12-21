# Checker v6: lesson 6 against the reader's EXPLAIN BACK answers

Verdict: every explanation is correct against the lesson. I found no wrong statement and nothing added that the lesson does not say. Differences are omissions, listed below.

## Per section

- Opening: correct and complete. The reader gets 16.3 against 14.0, "always busy", and the 85 ms first reply.
- 1 Process split: correct. Skipped: the process table, the A + DP + N count, the stop-string consequence.
- 2 Engine loop: correct. Skipped: the 253 of 256 detail and the chunked-prompt explanation of 1,800.
- 3 Scheduler: correct. Skipped: the 256 cap and prefix-cache lookup in admission.
- 4 KV cache manager: correct. Skipped: the 3,072-block bound behind "nobody was preempted".
- 5 Model runner: correct. Skipped: the step's list (update slots, choose launch, prepare attention) and the copy-back without waiting.
- 6 CUDA graphs: correct. Skipped: the B200 limit and the captured sizes.
- 7 Mixed-step price: correct, including 62.5, 69.1 and 79.9 ms, which give 16.0, 14.5 and 12.5 a second. Skipped: the coefficients (0.099 ms per decode, 30.0 ms per 512 prompt tokens, 24.6 ms price), the 4.5 to 5.4 extra reads, eager at 15.8 and Triton at 17.7.
- 8 Async: correct. Skipped: "at most two steps in flight" and "on by default unless a feature is unsupported".
- 9 Knobs: correct. Skipped: the knob table itself.
- 10 Metrics: correct. Skipped: 117 ms at the client against 33.5 ms in vLLM, "7 of 7 starts", and "only the first log-probability request pays".
- 11 Kernels: correct. Skipped: the three-layer split (driver, runtime, compiler).

## Reader's own catches that I confirm are lesson faults

1. Section 7's check-yourself answer: "25.3 + 30.0 + 24.6 / 4 = about 61.5 ms". Four 512-token prompts are 2,048 tokens. With about 255 decodes only about 1,790 tokens of budget remain (section 3's rule), so four cannot share one step. The conclusion (under 70 ms) holds, but the reasoning is wrong.
2. 24.6 / 1.79 = 13.7, not the lesson's 13.8 (small).
3. Section 6 main line says graphs save launch cost, while the aside says the 1.0 ms exceeds the CPU's share (0.36 ms). The aside resolves it only with "likely".

## Sections where the lesson itself is probably unclear

1. Section 7, head packing. The reader's account is right, but its questions show the key step (7 heads treated as 7 rows of one head) and the slopes (17.6 against 3.3 to 3.9) are only in asides.
2. Section 3, window and table. The reader doubted whether the 17% and 3.42 can be trusted when the window is "not a steady state". The table's 17% x 3.42 = 0.58 prompts a step against 51% x 1.79 = 0.91 looks like the reverse of the puzzle until step lengths are considered.
3. Section 9, backends. "The price accounts for about all of" Triton's 11.6% sits beside "Triton is also faster at 1 user, why not measured". The reader asked how both can hold.
4. Section 10, the word-start marker and why a log-probability needs text. Both are only in the aside.
5. Section 6 (see fault 3) and the opening puzzle paragraph, which carries three caveats before anything is taught.
6. Section 1 AT SCALE: "data-parallel copy" and "stepping together" are undefined.
7. Section 8: why the loss is 7% at 64 users but 4% at 1 and 5% at 256 is not explained.
