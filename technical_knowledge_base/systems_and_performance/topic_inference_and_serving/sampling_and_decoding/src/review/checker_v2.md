# Checker v2, lesson 2 (explanations vs text_v2)

Overall: the explain-backs are correct. I found no number the reader got wrong. The problems are one overstatement, one conflation, and some skipped steps. I did not check the figures (they are not in the text).

## Section by section

**Opening.** Correct and complete for the three observations. Added nothing wrong. Skipped: the recap numbers (39 and 359 tokens, 8.40 ms floor), and that the random-draw runs used the model's settings without the repeat penalty.

**Figure.** Correct. The reader's "misconception" is a real lesson problem: the lesson says the boxes are "numbered as its section, in the order vLLM runs them", but the run order (mask, bias, penalties, temperature, min-p, top-k/top-p) is not 1..9 (sections 5 and 6 run before 3 and 4). The lesson does not explain this, or the figure does so invisibly.

**1 Logits and softmax.** Correct and complete on the core: 152,064 = 151,665 + 399, softmax, only differences matter, 30.4% and 11.2%, vLLM against Hugging Face. Skipped: log-probability and the logprobs value (-1.19), the top-12 list, the 354 of 359 agreement, the "Tempting" box.

**2 Greedy and sampling.** Correct. Skipped: the Tempting box ("greedy is not the most likely text", beam 6.7 times as probable); that the mask acts before either family chooses; the 3 unseeded differences (tokens 26, 24, 39); the Gumbel-max against FlashInfer aside. The reader's claim that "sections 3 to 6" contradicts the summary order is wrong: 3 to 6 includes the mask.

**3 Temperature.** Correct and complete (0.14%, 11.6%, 83.5%; T 0 greedy). Skipped: the 7.4 times worked example, the vLLM kernel skipping T 0 and 1, the Codex 0.2 and 0.8 aside.

**4 Truncation.** Correct (14,959; 12; 26; vLLM order; 4 and 1 tokens). Skipped: top-k's fixed 20 letting in 19 tokens with 5% at token 75; the llama.cpp order; the min-p-without-softmax aside. The reader is right that one sentence is a run-on comma splice.

**5 Processors.** Correct (divide, multiply if negative, 26.875 / 1.05 = -1.28, flips to " Their", under 1%). Skipped: logit bias range, the frequency and presence numbers in the table, that the desk runs with `--generation-config vllm`, that bias runs before the penalty (non-commuting). Reader's catch is valid: "the penalty adds 0.01 and 0.04 ms more" but the table gives 18.31 - 18.26 = 0.05. Also 64 ÷ 18.11 ms is 3,534, not the lesson's 3,533.

**6 Constrained decoding.** Correct (99.71% fence, 7 tokens, 99.57%, 1 to 147,124, 0.49 to 12.7 µs). Skipped: why the 7 tokens, the 23 against 19 token answers, 6.7 ms compile, the invented-value consequence of a required field and the "make it optional" advice. The reader's "no measurable change" slightly drops the lesson's own "0.7% more at 64 users, inside the repeats' spread".

**7 Stop conditions.** Correct. Skipped: the counts (359, 30, 15, 38) and the min_tokens mechanism. Unanswered in the lesson, and reader rightly asks: whether the 359 includes `<|im_end|>`; whether the engine can run extra steps before the front end's drop message arrives.

**8 Detokenization.** Correct. Skipped: the Chinese example, the "window" claim, "unless the answer is finished", and that a matched stop string is never shown. Reader's question on whether a plain bear shows before the polar bear is unanswered by the lesson.

**9 Batch invariance.** Mostly correct, with two errors:
- "Only 14 of 3,601 tokens were chosen differently, each at a tie or one or two bf16 steps": the tie evidence is for the 41 first differences across three runs (25 equal, 16 at 0.125 or 0.25), not the 14. Conflation.
- "everything after them differs": overstated. The lesson says 2,042 of 3,601 positions differ.
Skipped: prefix caching off and why; 11 of 16 disagreement between the two runs among 64; "not errors"; 3,661 against 3,601 tokens; the matrix-product aside (22 differ, 0.0078); lesson 0's open case; the seed aside.

**Summary.** Correct. The reader's second "mismatch" (min_tokens, thinking budget missing from the order line) is fair but minor.

## Where the lesson is probably unclear

1. Section 6: the main line stacks three library names, the fallback rule and token notation before the point; the reader's FOLLOW is 3. The reader never mentions how a grammar decides a token is allowed.
2. Section 9: "8 significant bits ... 16 ÷ 2^7" is unexplained. No mechanism for why a kernel splits a sum differently for a different batch. The reader's picture of a static batch is changed without a bridge. The first-difference table needs rereading (FOLLOW 3).
3. Section 5: "Reading the table", with its 3,533 and lesson 0's 2.5 times, distracts from the penalties. The 0.04 against 0.05 mismatch.
4. Figure: the numbering against run order.
5. Section 8: "(13 bytes) is 13 tokens" puts two 13s side by side, so the emoji's 13 bytes is easy to read as the text's.
6. Section 7: whether the end token is in the count; the engine's extra steps after a stop string.
7. Section 1: the "Where these numbers come from" paragraph is provenance in the main line (FOLLOW 4).
