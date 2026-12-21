# Checker v4: explanations against the lesson

Overall: explain-backs are correct and nearly complete; no outright factual error. Slips are small overstatements, skipped steps, and one reader flag that is a real lesson defect.

## Per section

**Intro.** Collapses two measurements: "handles only about 14 a second with the batch full"; the lesson gives "13.9 prompts a second" and "15.2 answers' worth ... a second". Skipped the "Where was the request?" framing.

**1 Process split.** Correct. Skipped the tensor-parallel-2 layout (4 processes) and the "Tempting, but wrong" box. The reader's A+DP+N objection is valid: the AT SCALE box omits the main line's "when there is more than one", so one GPU gives 3, not 2.

**2 Engine loop.** Correct. Overreach: "5 requests' prompt pieces"; lesson says only "some of the 5 prompts were pieces". Skipped 62.9% cache use, the 3 waiting users, the async-timing of block freeing.

**3 Scheduler.** Correct (17% vs 51%, 3.42 vs 1.79, order, preemption, stop at first request lacking blocks). Skipped the prefix-cache lookup at admission. The reader is right that "You might expect the run with more prompts per mixed step to read more prompts a second; it is the closed loop that does better" states no surprise: the closed loop is that run (3.42). Lesson defect.

**4 KV cache manager.** Correct, complete. Skipped the 64% median and 236,544 positions.

**5 Model runner.** Correct. Added "far below a 25 ms GPU step"; the lesson says only that a few ms of CPU work would idle the GPU.

**6 CUDA graphs.** Correct numbers (1.0 ms, 9%, 1.6 ms, 512/256). Skipped: capture cost (3 s, 0.37 GiB), the 768-token eager example, why attention is left out of piecewise graphs.

**7 Mixed-step price.** Correct (22.9 ms; 16.0/14.5/12.5; Triton 1.6 ms, 17.7). Quote to fix: "about 4.5 extra reads measured". The lesson infers it from slopes (17.6 vs 3.9) and says "no GPU trace was taken". Skipped: the step model's 0.099 and 30.0 terms; why no graph helps (piecewise leaves attention out; full graphs use one-token queries); that vLLM does not hold prompts back to group them.

**8 Async.** Correct (4%, 7%, 5%, placeholder, wasted token, max_tokens foreseen). Skipped "at most two steps in flight" and that the GPU still runs one step at a time.

**9 Knobs.** Correct. Skipped the A100/GB10 exception, the 160 GiB tier condition (reader says "above"), FlashInfer's 4,571, Triton faster at 1 user.

**10 Metrics.** Correct. Skipped 117 ms vs 33.5 ms, the 7 starts, that the 79 ms probably delays other streams once.

**11 Kernels.** Correct, complete. Skipped the 17-minute rebuild and that a driver upgrade would also have cured failure 1.

## Where the lesson itself is probably unclear

1. Puzzle: two ceilings (13.9, 15.2) explained only in section 7's last aside; two unrelated "13.9" values (window prompts a second; whole-run requests a second in section 7's table).
2. Section 7: the price is a growing line, then a constant 24.6 ms; that 24.6 is the line at the full batch's cache fill (169,000 tokens) appears only in the closing aside. Tile size behind "7 heads fit in one tile" never given. Near-duplicate 3.42/3.44, 1.79/1.88 in the main line.
3. Section 3: the garbled "more prompts per mixed step" sentence.
4. Section 1: A+DP+N for one GPU.
5. Section 6: how a full graph can contain attention when lengths change.
6. Section 9: Triton's gain is 12% in tokens but about 9% (17.7 vs 16.3) in section 7; "most of that gap is the price" is weakly supported; FlashInfer's equal gain unexplained.
7. Section 5: "slot" means both a request's row and the slot mapping.
8. Section 11: why CUDA 13.0, not 13.1, is never said.
