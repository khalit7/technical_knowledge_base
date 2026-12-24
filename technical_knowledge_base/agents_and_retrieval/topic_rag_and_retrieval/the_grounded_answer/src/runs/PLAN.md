# Plan of lesson 13's runs, written on 2026-12-24 before any of their answers existed

wren is the course's Qwen2.5-7B-Instruct, greedy, bfloat16. It reads from the merged list (BM25 and MiniLM, RRF, k = 60), as from lesson 7 on.

## What was already seen
Saved answers of lessons 0, 2 and 7 to the old prompt (the world's), on all 300 test claims, had been read before this plan: 133 of the 188 right and 84 of the 112 "Unable" with the merged list's first three. The 20 wrong verdicts among them were read one by one; in many the verdict comes first and the reason after it says the opposite (claims 1270, 249, 922, 230, 501). The idea tested here, a quote and a comparison before the verdict, comes from reading them. So a gain on the 188 alone could be partly fitted to them: the second set below decides whether it holds.

## Claims
- **Writing set** (looked at while the prompts are written): 90 of SciFact's training claims that share no marked abstract with any test claim: 30 supported, 30 contradicted, 30 without evidence. Drawn at random, seed 13. Whatever shares an abstract with them stays out of the second set.
- **The test claims**: the 188 (124 supported, 64 contradicted) and the 112 without evidence.
- **The second set**: what is left of lesson 0's 320 training claims with a verdict, and of the training claims without evidence that share no abstract with a test claim or with the writing set.

## The prompts
Up to four wordings of one new prompt are tried on the writing set. Chosen: the one with the most right answers of the 90 ("Unable" is right for the 30); a tie goes to the shorter one. Then it is frozen. The new prompt has: passages with numbers in brackets, a rule for "Unable to answer", and an answer in a fixed form: a quote with its passage number, one sentence that compares it with the claim, the verdict last.

## Questions, fixed before the run
1. **The form.** New prompt against old, first three of the merged list: right verdicts on the 188 and on the second set's claims with a verdict; "Unable" on the claims without evidence. Supported and contradicted claims apart.
2. **The place of the verdict.** The new prompt against the same prompt with the verdict on the first line and quote and comparison after it.
3. **How many passages.** New prompt, k = 1, 3, 5, 10 (first k of the merged list). Main comparison: 10 against 3. The 188 and the 112 apart, and the 300. The second set: 3 and 10.
4. **The order.** On the 188: the first marked abstract that holds evidence, placed first, in the middle or last among the merged list's highest abstracts that are not marked, with k = 3, 5, 10. Main comparisons: first against last, first against middle, at k = 10.
5. **The rule for "Unable".** The new prompt with no such rule (must choose), with the rule, and with a strict one, k = 3. What it brings on the 112 and costs on the 188.
6. **Quotes, checked by a program.** Of the answers of question 1 that give a verdict: does the number point to a passage in the prompt; is the quote in that passage word for word (letters and digits compared, case and spaces ignored); is the quoted text one of the sentences that SciFact's readers marked as evidence. How often is the verdict right when the quote is exact, and when it is not.
7. **Does the passage support the sentence?** A second prompt asks for two or three sentences, each with the numbers of its passages. ALCE's citation recall and precision, with Qwen2.5-14B-Instruct as judge (one passage or several, one sentence, "yes" or "no"). The judge is checked on 48 cases that are read and marked before its answers are opened. One real answer is counted by hand on the page; it is chosen because it shows both kinds of error, and the page says so.
8. **Was the cited passage used?** For the claims of the 188 whose answer (question 1, new prompt) cites a passage and gives a verdict: the same prompt without that passage (two passages left). Does the verdict stay?
9. **Passages that disagree.** (a) The made-up handbook of lesson 0, both versions of a note in one prompt with a third note, 20 questions, both orders; plain, with a rule ("If the passages disagree, say so and give both"), and with dates in the headings and a rule ("the newer one counts"). (b) 20 facts that wren gives correctly from memory, and a passage that states another value: which one does it repeat, with and without "Use only the passages"?
10. **The chain.** On the 188, for k = 1, 3, 5, 10: a marked abstract with evidence in the first hundred; in the prompt; the verdict right; and an exact quote from an abstract with evidence.

## What is reported
Differences are paired; 95% ranges from 10,000 redraws, plain and with claims that share a marked abstract drawn together. A range that holds 0 is "we cannot tell". Everything is run once. Batches: the old and the new prompt in the same batches where they are compared.

## Added on 2026-12-24, after the four wordings had been read on the writing set and before any test claim was answered
Right of the 90: old prompt 72, A 71, B 65, C 72, D 70. None is better than the old one, so the new form will hardly raise the number of right verdicts; what it can bring is something to check. But wren left the number behind the quote out in most answers (A: 13 of 70 quotes had a correct number, although most quotes were exact). So two more wordings, E (from C) and F (from A), give the passage number a line of its own. Chosen between them by the same rule, provided that the number is there in at least 9 of 10 answers with a verdict. No other wording is tried.
Result: E 67, F 69 of 90; both give the number every time (52 of 52, 60 of 60). Chosen: F. It is frozen here, with 3 claims of 90 fewer right than the old prompt on the writing set.

## Added on 2026-12-24, while the runs went on
- Seen in the first answers: a long quote can use up the 220 tokens before the verdict line. Every such answer (no verdict line at all) is asked again with 700 tokens, in every arm (`2_answers.py long`). "Partially supported", a verdict that was not offered, stays what it is: not a right answer.
- Looked at after the results, not planned: the split of question 3 into claims that get their evidence only through the extra passages and claims that had it before (k = 1 against 10); how often the right abstract is the one named in question 4, with its range; citation recall and precision apart for right and wrong verdicts.
- The judge (question 7) agrees with the marks on 41 of 48 cases; the marks (`3_hand.json`) were written before its answers were opened.
- Added in review round 1, not planned: right verdicts with the right abstract first against the mean of the other two places; points at a price of 1, strict against may decline.
