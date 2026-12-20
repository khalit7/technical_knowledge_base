# Checker v4: lesson 2 against the cold reader's EXPLAIN BACK answers

Verdict: every explanation is correct against the lesson. No statement is wrong, and nothing was added that the lesson does not say. The gaps are omissions, plus lesson problems the explanations expose.

## Per section (correct; what was skipped)

- **Opening:** Skipped the numbers (39 and 359 tokens, 16 and 48 questions) and "the changed answers are not wrong".
- **1 Logits and softmax:** Skipped the 32.4% against 30.4% desk-versus-full-logits difference and that only the last position's vector is multiplied.
- **2 Greedy and sampling:** Token numbers 26, 24, 39 match. Skipped: seed 1234 changed greedy at token 14; a seed repeats an answer only alone, same machine and software; the 30.4% / 11.2% / 11.6% split.
- **3 Temperature:** The 0.14%, 11.6%, 83.5% match. Skipped the T 0.7 row (the 7B's own) and the Codex pass@1 aside.
- **4 Truncation:** Skipped the tokens-kept table and the 7B's own combination (4 tokens at token 146, 1 at token 75).
- **5 Processors and penalties:** The 49.3% to 21.3% and 0.08 / 0.15 ms match. Skipped: the repetition penalty is the one edit that depends on a logit's absolute size; the bias-before-penalty reason fits the repetition penalty only (frequency and presence commute); the generation_config and --generation-config vllm facts.
- **6 Constrained decoding:** The 99.71%, 7 tokens, 99.57%, 1 to 147,124 match. Skipped: the 23-token fenced answer against the 19-token clean one; 6.7 ms compile; 9.715 against 9.719 ms; the character-by-character token check.
- **7 Stop conditions:** Skipped the table (max_tokens 30; the kept space in " Arctic"; stop id 18241 not firing on " Fur") and min_tokens.
- **8 Incremental detokenization:** Skipped the Chinese example, include_stop_str_in_output (nothing held back) and the byte-level aside.
- **9 Batch invariance:** The 14 of 16, 14 of 3,601, 3.3x and 1.9x match. Skipped: the bf16 spacing arithmetic (0.125, 0.25); the 41 first differences (25 ties, 16 one or two steps apart); two runs among 64 differing from each other; the one-machine, one-version limit.
- **Summary:** Correct in outline.

## Where the lesson itself is probably unclear

1. **Section 1 figure against text.** The figure's last row is "every other row" after 12 shown, but the text says the 152,044 rows outside the top 20 share 11.6%. Ranks 13 to 20 are unaccounted for. A real inconsistency.
2. **Section 7 prompt wording.** The opening quotes "...in the Arctic winter?", section 7 quotes "...in Arctic winters?". Confirmed in the text; fix or say they differ.
3. **Section 7:** "none of the five ran a token further" reads as contradicting "the engine may run a step or more"; the first is about the returned text, which is not said.
4. **Section 9:** a chain of four facts (bf16 spacing, log-prob gap equals logit gap, logits made in bf16, cast to fp32) needed a reread; one concrete flipped token would help. "Default mode" is used before the batch-invariant mode is introduced; "tile size" is undefined; the "long prompt fed in pieces" fact is assumed from lesson 1.
5. **Opening and section 5:** "this page's earlier version" means nothing to a first reader; which settings the earlier runs used (explicit, not the 7B's defaults) is easy to miss.
6. **Section 6:** "4 ways to start name" is explained only in the closed aside; it is not said whether a compiled grammar is reused.
7. **Smaller:** "vocabulary table" is used before the output layer is tied to it; "tiles" is undefined at first use (section 1); the 0.49 / 0.5 µs rounding differs between section 6 and the summary.
