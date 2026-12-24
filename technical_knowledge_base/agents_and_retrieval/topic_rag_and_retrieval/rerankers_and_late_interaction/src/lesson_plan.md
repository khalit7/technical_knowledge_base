# Lesson 8: Rerankers: read the claim and the abstract together

Plan of 2026-12-24, written before the page. Runs: `runs/PLAN.md`.

**The question.** One vector for an abstract is made before anybody asks (lesson 3). What if the model could read the claim and the abstract together? And why not do that for the whole library?
**The reader arrives with:** BM25, embeddings and cosine, recall@k, nDCG@10, first three, RRF, and two example claims (CTCF, Bcl2).
**The running pair:** the CTCF claim: 41st by meaning, 6th in the merged list, 1st when read together; one sentence of the abstract settles it.

| # | Idea | Worked instance | Visual | The tempting wrong idea |
|---|---|---|---|---|
| 0 | opening | the claim and the one sentence | places of one abstract, four ways | |
| 1 | Bi-encoder | cosine of the whole abstract against each sentence; the sentence taken out | bars per sentence | a longer vector will do |
| 2 | Cross-encoder | the same pair, 2.76, without the sentence -3.74 | apart: no line crosses; together: all cross (stepper) | |
| 3 | Retrieve, then rerank | ten pairs of the merged list; time per claim | stepper: stored, computed, thrown away; Python | |
| 4 | The ceiling | birth weight claim: places 3, 5, 11, 36 | 50 places, K chosen by the reader | buy a better reranker |
| 5 | Reranking depth | 188 claims, K = 10, 30, 100 | quality by K, four sets of claims | rerank as many as you can pay for |
| 6 | (result) Does it pay, can it hurt? | merged list, four sets; wren's answers | differences with ranges | a reranker cannot hurt |
| 7 | Relevance score | 1.88 to 0.87; opposite claims; "nothing found" | best score of full and emptied lists | 0.9 is a 90% chance |
| 8 | Language model as reranker | point by point, by list | sliding window on a real claim (stepper) | |
| 9 | (short) Which one when | table | | |

**Left to Advanced:** heads and code of cross-encoders (A2), training and distillation (A3), a third reranker and other lists (A4), evaluating (A5), calibration by Platt scaling (A6), pairwise prompts (A7). **Waiting there for other lessons:** ColBERT, PLAID, SPLADE (A8 to A10, lesson 9); abstaining (A6, lesson 13); choosing (A11, last lesson).
**Still missing at the end:** something between one vector and reading the pair: one vector per token, lesson 9.
