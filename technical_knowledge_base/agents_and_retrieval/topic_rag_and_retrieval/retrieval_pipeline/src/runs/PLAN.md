# Plan of lesson 7's runs, written on 2026-12-24 BEFORE any of the new numbers existed

**Known already** (the world, lessons 2 and 3): on the 188 test claims with evidence, reciprocal rank fusion (RRF, k 60) of BM25 and MiniLM has nDCG@10 0.858 against BM25's 0.825, recall@100 0.992 against 0.971, a marked abstract in the first three for 166 claims against 167, and wren gives 133 right answers against 125. nDCG@10 on the 300 for the merged lists with bge-small and Qwen3-Embedding was also seen (0.722, 0.734). Everything below is new.

**Lists.** The first 1,000 of BM25 and of an embedding model (MiniLM, bge-small, Qwen3-Embedding-0.6B), as the world saves them. The merged list is cut at 100.
- *RRF*: sum of 1 / (k + rank), k 60 (the world's own function and runs).
- *Weighted scores*: in each list, (score - lowest) / (highest - lowest); a document that is not in a list gets 0 there; then w x meaning + (1 - w) x words. w from 0 to 1 in steps of 0.05.

**Claims.** Test: the 188 (headline) and the 300 (beside it). Choosing w and k: only the 320 of lesson 0 (`sets()`: SciFact training claims with evidence that share no marked abstract with a test claim). Nobody checked whether the embedding models saw SciFact's training claims.

**Rule for w.** The w with the highest mean nDCG@10 on the judged claims; of several equally good, the one nearest to 0.5.

**Questions**
1. RRF against BM25 and against the embedding model alone, for the three models: nDCG@10, first three (hit@3), recall@3, recall@100. RRF was tuned on nothing, so the 320 are a second, fresh look at the same question; both are reported.
2. Weighted scores, w chosen on all 320, against RRF, BM25 and the model alone, on the test claims. Same measures. The w that would be best on the test claims is reported only as "what cheating would give".
3. How the chosen w settles: draw n = 10, 30, 100, 300 claims from the 320 with putting back (whole groups of linked claims would change n; claims are drawn singly here), choose w, look at the nDCG@10 which this w gives on the 188. 2,000 draws per n. Reported: middle, 5th and 95th percentile of w and of the test score, and the share of draws whose w scores below RRF on the test claims.
4. k: 0, 1, 10, 30, 60, 100, 300, 1000 on the 320, and on the 188.
5. When does merging hurt? Two cases chosen because I expect harm: (a) BM25 with a clearly weaker list, MiniLM without its network (lesson 3: nDCG@10 0.441 on the 300); (b) the reordered list of lesson 2 (BM25's hundred, sorted by Qwen3-Reranker) merged with MiniLM. RRF against the better of the two lists. For (a) also the weight chosen on the 320. Whatever comes out is reported.
6. Why it works, if it does: of the abstracts in both first tens, in BM25's only, in the model's only: which share is marked? (188 and 320.)
7. NFCorpus (guest): BM25 with MiniLM, bge-small, Qwen3: RRF on its 323 test questions; w chosen on its 324 development questions for MiniLM and bge-small. Plain ranges only: with 38 marked documents per question nearly all questions are linked.
8. wren: one run on the first three of the weighted list (BM25 with MiniLM, w from question 2), same prompt and batches as the world's, only if a card is free. Right of the 188 (may say "Unable"), of the 300; paired against BM25 and RRF.

**Ranges.** Paired, 95%, 10,000 draws, seed 0, plain and with claims that share a marked abstract drawn together. A conclusion must hold in both; else "we cannot tell" or "only just".

No other pair, normalisation or measure is tried for the main text. The old page's other methods stay in Advanced with their old numbers.

## Added on 2026-12-24 after questions 1 to 6 were run, before any answer of wren was made
Question 8 in detail. The rule chose w = 0.5 for BM25 with MiniLM. One GPU hold:
- (a) test claims: the weighted list's first three in place of the merged list's, in the world's order and batches of 24, so BM25's, MiniLM's and the marked abstracts' prompts are answered again (how many verdicts differ is reported; the saved answers stay the ones that count).
- (b) the 320: the first three of the RRF list, and of the weighted list, against the saved answers with BM25's three (lesson 0's `wren_train.json`). Lesson 2 made the 188 the headline of "merged against BM25" after seeing results (133 against 125); the 320 test that once more. w was chosen on these 320, on nDCG@10 and not on answers: said beside the number.
- Main measure: right verdicts, paired, merged minus BM25 on the 320. Reported whatever comes out: that, weighted minus BM25, weighted minus RRF, on the 188, the 300 and the 320, plain and linked.

## Added on 2026-12-24 after the first review of the lesson
`review.py` holds runs that were not planned: k = 1 and 5 against 60 with bge-small and Qwen3-Embedding (a reviewer had seen k = 1 ahead with bge-small on the 320 first), the settling of the weight with the 188 drawn again too, merging before against after the reordering model, which claims wren's answers gain and lose, RRF against the model alone over all 300, wren on the 112, and in which list the marked abstract stands lower where reordering first and merging afterwards costs. After round 4 also the settling with linked claims drawn together. The page calls them added after a review. Then RRF with MiniLM against the other merges (the choice of wren's search).
