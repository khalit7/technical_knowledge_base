# Checker v5: explanations against lesson 2

Overall: the explanations are correct, with one misstatement and no invented claims. They are incomplete mostly in sections 5 to 9, where they list outcomes and skip mechanisms.

## Section by section

**Where we are.** Correct. Skipped: the opening's "the changed answers are not wrong"; the seed giving one answer three times is not stated.

**1 Logits.** Correct, nearly complete. Skipped: the 32.4% vs 30.4% aside.

**2 Greedy and sampling.** Correct. Skipped: the two draw methods (Gumbel-max vs FlashInfer) and which run used which. Also skipped: the caveat that a seed repeats an answer only with the same batch, machine and version. "A seed fixes the draws" is stronger than the lesson.

**3 Temperature.** Correct and complete; figures match the table.

**4 Truncation.** Correct. Skipped: the high-T top-p counts (only "tens of thousands" is given) and the precise "top-p over what top-k kept". Nothing added.

**5 Processors.** One error. Quote: "the 7B's own 1.05 turns ' Polar' (49.3%) into ' Their' (67.6%)". Per the lesson, " Polar" falls 49.3% to 21.3%, and " Their" rises 43.5% to 67.6%; the sentence merges the two. Skipped:
- the repetition penalty's dependence on a logit's absolute size
- the rule for negative logits
- why bias precedes the penalty
- the frequency/presence figures (37.1% / 54.0%)
- the repetition penalty counting the prompt while the others count only the answer
- the "what else runs" aside

**6 Constrained decoding.** Correct. Skipped:
- the character-by-character test of whether a token is allowed
- the per-step counts (7, 4, 3, 147,124, 425, 1)
- the 23-token fenced answer vs the 19-token clean one
- the 0.0035% of probability on the allowed openings

**7 Stop conditions.** Correct but thin. Skipped: the five-row table, the stop id counting as a token whose text is not sent, the leading-space match of " Arctic", include_stop_str_in_output, min_tokens, and "length" meaning an incomplete answer.

**8 Detokenization.** Correct. "The bear appears only after its third token" is vague (the lesson: after two silent tokens, when the third completes the bytes). Skipped:
- the 13-token, 36-byte example
- the Chinese-character contrast
- why whole-answer decoding is rejected
- the rolling window of the stop-string hold
- the no-parser caveat
- that include_stop_str_in_output removes the hold

**9 Batch invariance.** Correct. Skipped:
- the tie-to-lower-id rule
- the token-201 numbers
- the 64-user cost (34.7 vs 18.1 ms; 1,720 vs 3,191 tokens/s)
- the 41-across-three-runs count
- that two runs among 64 differ from each other
- that a seed needs invariance too

**Summary.** Correct. "Random draws fixed by a seed" loosely compresses "unseeded draws differ, a seed repeats them". It omits that most stages are skipped unless requested.

## Where the lesson is probably unclear

1. **Section 5.** The explanation is rules without reasons and garbled the Polar/Their numbers. The main line packs too many points, and the order paragraph is dense.
2. **Section 9.** The effect came through but the mechanism did not: the tie-break rule, the split-K reason (only in the closed aside) and seeds needing invariance (closed check).
3. **Section 6.** The "allowed" test and the step counts did not carry through; the counts are buried in prose.
4. **Section 8.** The stop-string hold paragraph (rolling window, empty events, parsers, benchmark client) vanished from the explanation, so it is too dense to retain.
5. **Section 2.** The seed's dependence on the batch sits in a parenthesis and was missed.
6. **Section 7.** The measured table was not absorbed.
