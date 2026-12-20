# Checker v3: explain-backs against the lesson (text_v3)

## Per section

Opening, 1, 2, 3, 6, 7, 8, 9 and the Summary: correct against the lesson, and nothing in them is added. Misses are small and mostly optional:
- Opening: leaves out the numbers (39 and 359 tokens).
- 2: skips the seeded answer's change at token 14 and the sampler definition (main line).
- 3: "a high temperature mostly adds noise" flattens "some of that is a rarer good word; most is noise".
- 6: skips 23 against 19 tokens, 99.57% and the 6.7 ms compile.
- 7: skips that the stop id counts as a token but its text is not sent.
- 8: shortens the emoji story. The bear is sent at the third token, then the joiner and snowflake follow and redraw it as a polar bear.
- 9: skips why bf16 steps are 0.125 and 0.25, and that invariant answers differ from the default mode's.

Sections with an error or a gap:
- 4 Truncation. Wrong: "at a confident step top-p and min-p keep one token". At token 75, top-p 0.95 keeps 2; only top-p 0.8 and min-p 0.1 keep 1. It also skips the 7B's own combination (4 tokens at token 146, 1 at token 75) and that each table column is one rule alone.
- 5 Penalties. "Which the desk ignores on purpose" is loose. The lesson says the desk runs with --generation-config vllm, so unset fields take vLLM's defaults, and every run sets its settings explicitly. It skips the cost table's numbers and the frequency against presence split.
- 1 skips the 32.4% against 30.4% aside (optional).

## Where the lesson itself is probably unclear

1. Section 9, the bf16 bridge (strongest evidence). The lesson teaches bf16 steps for numbers between 16 and 64, then applies 0.125 and 0.25 to log-probability gaps. It never says that a log-probability gap equals a logit gap or that the logits are bf16 numbers. Section 1's Sources say the full-logit runs used float32.
2. Section 9, lesson 1 references. "Lesson 1 (section 6) showed new prompts joining a step of 64" and "chunked prefill, lesson 1" were not recalled by the reader from the lesson 1 summary. No reason is given for a matrix-product program splitting its sums by batch size.
3. Sections 5 and 6, the "ms per token" figures. The 18.11 ms per token sits beside 3,191 tokens a second, and the TPOT reconciliation is only in an aside. Section 6's "9.715 against 9.719" and "11.89 against 11.81" do not say which has the schema. Its 11.8 ms at 64 users looks like a clash with section 5's 18.1 ms, and the reason is only in an aside.
4. Section 5, the repetition penalty. Section 1 says only differences between logits matter, but the penalty depends on the absolute logit. The lesson does not reconcile the two, and does not say whether a token seen several times is divided once or per occurrence.
5. Opening and section 2. Terms like "mask, edits and cuts" and the opening figure come before they are taught. The opening does not say whether "changed" answers are wrong.
6. Section 4. The table's columns are separate rules; this is said only after the table.
7. Small gaps: why a seed's repeatability depends on the other requests (deferred to section 9); the stop id " fur" against "Underfur"; whether stop strings are checked against the prompt.
