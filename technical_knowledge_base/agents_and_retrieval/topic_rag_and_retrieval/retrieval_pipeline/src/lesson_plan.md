# Lesson 7 of the retrieval course: plan (written before the page, 2026-12-24)

**Question.** Words and meaning miss different claims. How do you merge two ranked lists into one, and when is it worth it?

**The reader has:** BM25 and the tiny library (lesson 1), first three / recall / nDCG@10 and paired ranges (lesson 2), MiniLM, cosine and the two kinds of miss (lesson 3). Re-defined in a clause where used.

**One thread:** the CTCF claim (1st by words, 41st by meaning) and the Bcl2 claim (72nd and 1st). Every method is asked: where do the two marked abstracts land? Raw sum 1 and 54, RRF 6 and 6, weight 0.5 2 and 2.

| # | Core idea | Worked instance | Visual | The tempting wrong idea |
|---|---|---|---|---|
| 0 | opening | the two claims, wren reads three | their places cross | |
| 1 | Incomparable scores | Bcl2: 14.64 + 0.327 against 6.95 + 0.631 | stacked bars | just add them |
| 2 | Reciprocal rank fusion | birth-weight claim in the tiny library, all eight; then CTCF | stepper: stored, computed, thrown away; Python | |
| 3 | The constant k | first against tenth place; places of both claims by k | points per abstract, k chosen by the reader | a small k is better: it saves our two claims |
| 4 | Weighted fusion | CTCF against its top rival | place of both marked abstracts by weight, slider | |
| 5 | Tuning the weight | 320 claims, 21 weights; then only 10, 30, 100, 300 of them | curve and the range of chosen weights | choose it on the claims you report |
| 6 | (result) Does it pay? | 188 claims, three embedding models, wren's answers; 320 claims as a second look | nDCG@10 per search | "hybrid always helps" |
| 7 | Equal say (when merging hurts) | BM25 with a list half as good; a reordered list with MiniLM; published: 9 collections | alone against merged | a second list cannot hurt |
| 8 | (short) Which one when | table | | |

**Left to Advanced:** the family of score combinations, z-scores, margins, after a reranker (A4). Filters and duplicates do not fit this question: A6, A7.
**Still missing at the end:** merging only reorders what two quick searches guessed; nobody has read claim and abstract together: lesson 8, rerankers.
