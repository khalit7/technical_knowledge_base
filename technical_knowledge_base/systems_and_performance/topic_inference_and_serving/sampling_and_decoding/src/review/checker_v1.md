# Checker report, lesson 2 (text_v1) against the reader's EXPLAIN BACK answers

Overall: every explanation is correct against the lesson. No quoted statement is wrong. The gaps are omissions, two small imprecisions and a few places where the reader's confusion points at the lesson.

## Per section

**Where we are.** Correct and complete for the opening. Skipped: the recalled numbers (39 and 359 tokens, 9.73 against 8.40 ms) and the "By the end you will be able to" list. Added nothing.

**1 Logits and softmax.** Correct. Skipped: the 12 top logits, the 399 padding rows, the 32.4% (desk) against 30.4% (full logits) discrepancy, the "95 positions over 99%" statistic (it appears only as "most steps are much more certain"), and the PyTorch snippet. Nothing added.

**2 Greedy and sampling.** Correct. Skipped: the ruler method, the Gumbel-max trick, the divergence points (tokens 26, 24, 39, and 14 with the seed), and the beam-search figure (6.7 times). The reader's "greedy gives the most likely token per step" matches the lesson. Nothing added.

**3 Temperature.** Correct: "'Compact' goes from 71.0% at T 0.5 to 2.6% at T 2, ... 0.14% to 83.5%" matches the table. Skipped: the 0.7 and 1.5 rows, the 55 times at T 0.25 aside, the kernel that skips T 0 or 1, and the Codex and DeepSeek asides. Nothing added.

**4 Truncation.** One imprecision: "At a confident step top-k still lets in 19 extra tokens, top-p keeps 1". The table gives top-p 0.8 = 1 token but top-p 0.95 = 2 at token 75, T 1. Otherwise correct. Skipped: the T 1, 1.5 and 2 counts apart from "tens of thousands", the renormalise formula, the min-p aside (the logit threshold), and top-k then top-p over "what is left". Nothing added.

**5 Processors and penalties.** Correct, and the 1.28 and 1.05 figures match. Imprecision: "the desk is started so that only explicit settings apply" compresses "--generation-config vllm, so unset requests get vLLM's own defaults (temperature 1, no cut, no penalty)". Skipped: the penalty table beyond the 1.05 row, the cost table figures (9.72 to 9.81 ms and so on), the ten-stage pipeline and bias-before-penalties, and the two asides. Nothing added.

**6 Constrained decoding.** Correct (7 tokens, "{\n" at 99.57%, 1 to 147,124 allowed, microseconds). Skipped: 19 against 23 tokens, the 99.71% / 0.28% / 0.0035% split (only the fence is named), the xgrammar and llguidance order, compile time of 6.7 ms, and the 0.7% cost figures. Nothing added.

**7 Stop conditions.** Correct. Skipped: the five-row table, min_tokens, which condition gives "length" (it only says "stop" or "length"), the stop id counting as token 38, and the "Tempting, but wrong" box. Nothing added.

**8 Incremental detokenization.** Correct. Skipped: the 13 tokens and 13 bytes, token 11162 (20 f0 9f), the 北极熊 example, and the "window of recent ids". Nothing added.

**9 Batch invariance.** Correct. Skipped: the 16-question table (14, 14, 13 of 16), 2,042 of 3,601 positions, the 11-of-16 disagreement between two runs among 64, the 22 differing matrix results, lesson 0's 346 against 359 case, the 1.9 times and 1,720 tokens/s costs at 64 users, and the Thinking Machines aside. The reader folds the seeded-noise aside into "Seeds fix the draws; batch invariance fixes the scores", which the lesson marks "not measured here". Nothing else added.

**Summary.** Correct and complete at summary level.

## Sections where the lesson itself is probably unclear (from the explanations)

1. **Section 5**, the pipeline paragraph. Four stages are unexplained (banned words, custom processor, reasoning models, forced end of thinking). The quote "bias adds, penalties scale, so the two do not commute" fits only the repetition penalty, not frequency and presence, which subtract. The cost table's 3,191 tokens/s does not match 64 ÷ 18.12 ms = 3,532, and the gap (closed-loop prefill, probably) is never said.
2. **Section 9.** It uses a batch that changes at every step ("depends on when each one started and finished") without saying so. bf16 spacing of 0.125 and 0.25 is stated without the 8-significant-bit reason. Prefix caching is switched off without a reason.
3. **Section 6, cost paragraph.** "this lesson's median of 0.92 µs per step" was never given earlier (only 0.49 to 12.7 µs and 51 µs for 19 steps). Nested parentheses blur which prompts were used. Also unsaid: whether the model sees the schema at all (only the mask is described), and why the 6.7 ms compile did not delay the first request.
4. **Section 2.** "they left greedy's text at tokens 26, 24 and 39 ... the last like greedy's" is contradictory as written: the third left greedy's text but its heading matches greedy's. The Gumbel-max sentence says "the same result" without saying as what.
5. **Section 4.** "top-p on the probabilities of what top-k kept" leaves open whether those probabilities are renormalised over the 20 first. llama.cpp is named without introduction.
6. **Section 7.** "scheduler", "front end" as a separate process from the engine, and the column "stop_reason" are new and undefined.
7. **Where we are.** "16 questions" and "the world's chat workload" are never tied to the earlier lessons. "lesson 1 ... (being built)" contradicts a reader who has read it. The reason for prefix caching being off is missing.
8. **Section 1.** The reason a model has 399 padding rows is not given, and "padding" collides with lesson 0's padding in static batches.
