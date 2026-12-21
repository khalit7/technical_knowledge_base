# Checker v1, lesson 7 (SGLang)

I checked the numbers the explanations repeat against the lesson. They match: 1,716 extra tokens, 79.5/74.5/78.4%, 6.3 ms, 3.5x, 228 requests. No explanation states anything wrong. They differ from the lesson only by omission and by the points below.

## Per section

**Opening and figures.** Correct and complete. Nothing added.

**1 Runtime.** Correct. Skipped: vLLM's FlashAttention 2 step time (9.73 ms) and the page-size-1 versus 64-token contrast, which is only implied. The reader adds "so every difference comes from decisions". The lesson says this, so it is not an addition.

**2 Radix cache.** Correct. Skipped: the figure's step list (the 308-token match and split, the 110 tokens computed), the 62-of-64 match, and "parent becomes a candidate once childless". Nothing added. The reader's note that real chat would reuse the answer too is the reader's inference. The lesson's aside only hints at it.

**3 Tree against blocks.** Correct. Skipped: the scarce-case detail that both engines had 18 whole-document hits and vLLM's 8 partial hits are "the whole difference". Skipped: the 14-token chat template, and 1,017 against 960 tokens for a whole-document hit. Nothing added.

**4 Scheduling.** Correct, with these gaps:
- The explanation says requests "that share an uncached 32-token start" are held back. The lesson adds a condition: only requests with 32 or fewer cached tokens.
- It leaves out fcfs at 49.0% and ceiling 92.8% at 192 questions, vLLM's 4.7 s, and dfs-weight's 90.8% at 192.
- The 85.5 against 77.5% result is explained correctly.

**5 Prefill-first.** Correct. Skipped: the figure's vLLM step, where all 8 streams get their token a little later and the new request's first token comes at the end of the same step. Skipped: "the step after is a decode step for all 9". Nothing added.

**6 Trade.** Correct on the numbers. Skipped: the closed loop's p99 gap of 12.9 ms and the 389 ms / 130.2 ms result for mixed with a 2,048 chunk. Skipped: why the waves exist (all answers have the same length). Skipped: "vLLM wins the first token, SGLang the smoothness after the pause". Nothing added.

**7 Routing.** Correct and complete on the four rules. Skipped: the "tempting" warning that chat turns of 320 to 954 tokens never become candidates, the figure's three requests, and the 1.9x / 75% against 20% result. Nothing added.

**Summary.** Faithful. It does not use the formula table, the 256-user row or the "puzzle, answered" paragraph.

## Where the lesson itself is probably unclear

1. **Section 7, pressure guard.** "Uncached tokens" means two quantities: this request's uncached tokens per replica, and a replica's waiting queue. "Blocks its cache holds" is also odd for page size 1. The reader had to read the sentence three times.
2. **Section 6, the puzzle's answer.** The 1,073 ms and 983 ms results and the 11.9 pauses are reported, not derived from a batch time. Add a worked count. A 4,096-token batch takes about 240 ms, so 8 batches take about 1.9-2.0 s, and a prompt in batch k waits k batches and then pauses for the other 8 minus k. vLLM: 64 x 512 = 32,768 tokens over 2,048-token steps.
3. **Section 6, "vLLM's numbers".** For SGLang mixed this holds for the median first token and p99 gap only. The first-token p99 (144 and 150 against 120) and longest gap (86 and 109 against 72) are worse. Qualify the claim.
4. **Section 6, "few requests decoding at once".** About 28 requests (8 a second x 3.5 s) are decoding at this load. Say what "few" means.
5. **Section 5, "a single pause is never longer than one such batch".** This contradicts "several pauses in a row" and the check-yourself answer (five batches without a token). A stream's pause is as many batches as are queued, up to a few hundred ms each.
6. **Section 4, "which is why SGLang bounds it".** This gives starvation as the reason, while the aside says bounded LPM exists for CPU cost. Pick one. State separately what limits starvation.
7. **Section 2, second turn.** "The trace's answer is not the 8 tokens the model wrote" needs the scripted-answer and 8-token setup from the aside, in the main line.
8. **Section 2, "edges carry runs" against "each node holds a run".** Make them agree.
9. **Section 2, "Here the first to go...".** It reads as if this trace evicted something, but section 3 says nothing was evicted. Say it is a hypothetical pool-full case.
10. **Section 1, "static memory fraction", "prefill chunk" and "roof".** The first two are used before they are defined. "Roof" is the weights read here, while lesson 3's roof may mean compute. The 5090's total memory is not given, so the 0.772 cannot be checked.
11. **Opening caption.** "These three wait 1.7 to 2.0 s" does not say wait for what. It is the pause after the first token.
12. **"The world".** Used in section 1's aside and section 2's aside without introduction.
13. **Section 7 check-yourself answer.** It says the guard "never compares them", which is true but redundant. It hides the real trade: B would likely finish sooner (6,200 against 9,200 tokens ahead), and that is accepted by design. Say so.
