# Plan of the run on SciFact's training claims, written on 2026-12-23 BEFORE any of its answers existed

**Why.** On the 188 test claims with a verdict, passages raise wren's score from 106 to 125 when it may abstain and from 141 to 150 when it must choose. The second gap has the interval -4 to 22: the 188 cannot tell. After the fact, an expert saw on the same 188 that contradicted claims gained (38 to 51 of 64) and supported ones did not (103 to 99 of 124). A pattern found by looking needs claims nobody looked at.

**Claims.** SciFact's 809 training claims; 505 have a verdict (332 supported, 173 contradicted). They search the same 5,183 abstracts. Looking at the claims alone (no answers) showed that they are not all new: 2 have the words of a test claim, and many are a test claim turned round ("The risk of female prisoners ..."). So:
- **Main set**: verdict claims that share no marked abstract with any of the 300 test claims and whose stems overlap less than 0.7 (Jaccard) with every test claim; of claims with the same words, the first.
- **All 505**: reported beside it, whatever it says.

**Conditions.** Four, the world's prompts word for word (`world/ragw.py`, `world/answers.py`): from memory and with BM25's top 3, each with "Unable to answer" allowed and not. Greedy, batches of 24, claims in the file's order, one condition after the other. One run.

**Two questions.**
1. When wren must choose, does the number of right verdicts rise with passages?
2. When wren must choose, do contradicted claims gain, and do supported claims not gain?

**Reported.** For each question the difference with a 95% interval: paired, 10,000 draws, seed 0. Claims about the same abstract are not independent, so the main interval draws groups of claims linked by a marked abstract; the interval that draws single claims stands beside it. Also: the same with abstaining allowed, the score of always "Supported", fixed and broken, and the mean of the two shares (supported, contradicted). Question 1 counts as answered "yes" only if the main interval on the main set lies above zero.

**Added on 2026-12-23, after the first start stopped and before any answer was read or counted.** Three long abstracts made a batch of 24 too large for the card's memory. The restart keeps batches of 24; a batch that does not fit is answered in two halves, and the output file lists which. Nothing else changed; all four conditions start again.
