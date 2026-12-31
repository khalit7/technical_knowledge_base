# Lesson 7, fix list 2 (reports: coldread_v2.md, expert_v2.md; read both first)
Section 8 at 3 again, all else 4 to 5. Expert: 1 small error.

## Section 8: final shape (exact)
(1) One sentence: the result to explain (DCLM top 10% against its random control, C4 8.0 spreads at the floor).
(2) The table, with one sentence under it: every "top pages" row takes that classifier's highest-scoring pages until it holds the same 53.6M tokens as the 10% random control (so page counts differ: 20,840, 19,677, 21,984: say why in a clause), and each row is compared with that same random control; mark one-seed rows.
(3) Five numbered explanations, each one short paragraph with its numbers: 1. the positives; 2. the evaluation text; 3. the cut (keep rate); 4. repetition; 5. the text the classifier reads (extracted against WET text, pending). Add 6. sparrow's size (cannot be tested here; DCLM's gains are at 7B-scale budgets: check the size it reports) only if you can state it in one sentence with a source.
(4) Close with one verdict line per explanation, as a short list: 1 ruled out as the fix here; 2 untested at the 10% cut, weak at 30%; 3 and 4 not ruled out and tangled together; 5 pending; 6 cannot be tested here.
Cross-references by number ("explanation 3"), not "test 3".
Expert error: lesson 3's split "in point estimates, not settled". Expert note: "probably behind DCLM's top features".

## Smaller (newcomer)
- Section 2: split the push sentence into three (softmax of two labels = sigmoid of the difference; no bias; so each word's row times the difference vector gives its push); fix 175.1 against -916.9 + 1,092.1 = 175.2 (recompute from unrounded values and print what the sum gives).
- Section 3: one clause on why the two halves' scores can share one ranking (same settings and same kind of data, so their scores are on the same scale; if you checked it, say how, e.g. their score distributions match).
- Section 4: "two random 10% picks share about 5%": show it in a clause (each page is in both with probability 0.1 x 0.1 = 1%, which is ... of the union: recompute and state what the 5% is of). Check 4,538: is it both the overlap and the held-out count? Fix the copy error if there is one.
- Section 5: "the October 2026 version of this page" already introduced? If not, introduce once ("an earlier version of this page, kept in Advanced"). "as likely reference as pool" -> "as likely positive as pool".
- Section 6: one clause on why the end mark acts as a length signal (it is one token per page, so its share of the averaged vector shrinks as the page grows: check against your stepper's arithmetic).
- Section 7: split the verdict-rule sentence: pooled spread defined; then the floor; then "under 3 spreads: cannot tell".
- Summary: the .uk rates for our two classifiers must appear in the body first (section 6) or leave the summary; "(6.1 and 3.2)": name which classifier.
- Synthetic data link: lesson 14 is being rebuilt; use plain text "lesson 14, Synthetic pretraining data" without a time.

## After
Rebuild, all checks in ONE browser hold, main line at most 25 min, reports masked to src/review/, Review round 2 in src/README.md. Report in under 250 words.
