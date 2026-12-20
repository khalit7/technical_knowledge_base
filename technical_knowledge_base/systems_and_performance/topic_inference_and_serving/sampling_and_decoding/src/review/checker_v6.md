# Checker v6: lesson 2 against the reader's EXPLAIN BACK answers

## Verdict by section

**Opening: correct, one gap.** The reader writes "Sampled three times with the model's own settings". The lesson says the settings are the 7B's own draw settings but explicitly "not its penalty on repeats". The reader dropped that qualifier. Nothing else is wrong.

**1 Logits and softmax: correct and complete.** The 399 spare rows, e^1 = 2.72, 30.4% and 11.6% all match. The reader skips the 32.4% vs 30.4% aside (optional).

**2 Greedy and sampling: correct, one blur.** "Search (greedy, beam) suits extraction and short facts" is not what the lesson says. Greedy suits extraction and short facts, while beam search is "rarely used" for chat models. The reader merged the two. The reader skips the seed's token-14 change and the tie rule.

**3 Temperature: correct and complete.** The reader never states that temperature does not change the ranking. The lesson does not state it either, so this is a gap in the lesson, not an error.

**4 Truncation: correct, one addition.** "19 junk tokens at a confident step": the lesson says "19 other tokens that together have 5%, the next most likely being other digits". These are not junk. Otherwise correct on the cut order and llama.cpp.

**5 Penalties: correct, and the reader caught a real lesson error.** The subtraction of 1.28 from 26.875, the flip to " Their" and the order all match. The reader's arithmetic is right: sampling +0.15 ms plus penalty +0.04 ms is 0.19 ms on 18.11 ms, which is 1.05%, and the table gives 18.31 - 18.11 = 0.20 ms, 1.1%. The lesson's "the whole sampler costs under 1% of a decode step" (main line, section 5 "So far", and the summary) is false at 64 users with the 7B's penalty. It holds only for sampling alone (0.83%) or at 1 user (0.9%).

**6 Constrained decoding: correct and complete.** The 99.71%, the 7 braces, 0.0035% and the 1 to 147,124 range match. The reader's question "how does the model know the field names?" is answered by the lesson (the prompt quoted in the main line names "name" and "age"), but the lesson never says so. The reader asks it twice, so the lesson should state it.

**7 Stop conditions: correct and complete.** All claims match.

**8 Detokenization: correct, one conflict exposed.** The reader's explanation is accurate. Their question "why hold 5 characters even when the text cannot start the stop string?" exposes a conflict in the lesson. The main line says the end waits "until they can no longer be the start of the stop string". The aside says a fixed rolling window of length-1 characters is held. These are different rules.

**9 Batch invariance: correct, with one slight gap.** The 0.125 steps, the " can"/" often" example, the 14 of 16, 14 of 3,601 and 3.3x/1.9x all match. The reader omits the lower-id tie rule and the 41-across-three-runs count. Their "all near-ties" is right for the 41.

**Summary: correct.**

## Skipped lesson steps
- Section 2: the Gumbel-max and FlashInfer aside, and the rule that a seed disables the fused sampler.
- Section 9: that the two runs among 64 differ from each other (the reader mentions it only as a question).

## Added beyond the lesson
Only the "junk tokens" word (section 4) and the greedy/beam merge (section 2). No invented numbers.

## Where the lesson is probably unclear (from the explanations)
1. **Section 9, the token 201 paragraph.** The parenthetical about which tokens the runs kept interrupts the key example. The reason for 0.125 steps arrives only afterwards (or in an aside). The reader named this the top give-up point.
2. **Section 5 cost paragraph.** "64 users" is undefined until the aside. 9.72 vs the course's 9.73 is explained only in Sources. The "under 1%" claim fails (see above).
3. **The opening.** "Three things the desk did on the same polar-bear question" is false for two of the three. "16 answers" and "48 others" are unintroduced until section 9. The reader says they stumbled and needed a reread.
4. **The 0.4% figure (section 9 and summary).** The reader flags the misreading that only 0.4% of the text changes. The 2,042 of 3,601 positions that differ sit only in an aside.
5. **Section 2: "It changed at token 14".** "It" reads as the seeded answer changing between runs, which contradicts "one answer three times".
6. **Section 6.** "␣" is never said to mean a space (also used in section 9). The "4 ways to start name" parenthetical needs the figure.
7. **Section 8.** The sentence "The text "Polar bears ..." (...)" has no verb. The stop-string hold rule conflicts between main line and aside (above).
8. **Section 2, seeds.** "A seed repeats an answer only when the same other requests share its pass" is a bare claim there. It is explained only in section 9.
