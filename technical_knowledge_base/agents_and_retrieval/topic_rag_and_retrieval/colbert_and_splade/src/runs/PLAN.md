# Plan of lesson 9's runs, written on 2026-12-24 BEFORE any of the numbers below existed

**Known already.** The page as it was before the course measured answerai-colbert-small-v1 on SciFact's 300 (nDCG@10 0.744 over the whole library, 0.745 over BM25's first 100, 45,245 bytes an abstract, 0.740 after compression) and a sparse model that had SciFact and NFCorpus in its training set (0.708). The world's numbers for BM25, MiniLM, bge-small, Qwen3-Embedding and the two rerankers were seen. Everything else is new.

**Models, and what they have seen** (cards read 2026-12-24; revisions in models.json)
- *ColBERT-small*: answerdotai/answerai-colbert-small-v1, 33 M, 96 numbers a token, Apache 2.0. Started from an average of MiniLM, gte-small and bge-small; trained on MS MARCO, HotpotQA, TriviaQA, FEVER and Natural Questions. Its maker picked settings on NFCorpus's development questions: its NFCorpus number is flattered, by how much nobody knows. No SciFact in the list; what gte-small and bge-small had seen is not fully published.
- *ColBERTv2*: colbert-ir/colbertv2.0, 110 M, 128 numbers a token, MIT. MS MARCO only: the clean check.
- *SPLADE kind, model on both sides*: opensearch-project/opensearch-neural-sparse-encoding-v1, 133 M, Apache 2.0, MS MARCO only.
- *SPLADE kind, no model for the question*: opensearch-project/opensearch-neural-sparse-encoding-doc-v1, 133 M, Apache 2.0, MS MARCO only. Same maker, size and training set as the one above.
- Not used: naver/splade-v3 and splade-cocondenser (non-commercial licences); the old page's opensearch doc-v3-distill (its card lists SciFact and NFCorpus among the training sets).

**Claims.** The 300 for nDCG@10, the 188 for "a marked abstract in the first three", the 320 unused training claims as a second look, NFCorpus's 323 test questions. Ranges: 95%, paired, 10,000 draws; on SciFact claims that share a marked abstract are drawn together (these decide), the plain range beside them; on NFCorpus plain only (nearly all questions are linked).

**Questions**
1. *Does late interaction beat one vector?* ColBERT-small over the whole library against bge-small (same size, partly the same starting weights), MiniLM and BM25. Main number: nDCG@10 on the 300.
2. *Search or reorder?* ColBERT-small over BM25's first 100 against the whole library; and against the small reranker (MiniLM-L6 cross-encoder) and the large one (Qwen3-Reranker-0.6B) on the same 100.
3. *Is the picture the same with ColBERTv2?* Same comparisons.
4. *What does compression cost?* Nearest centre plus a remainder of 2 bits, and of 1 bit, for each number; centres by k-means on the library's own token vectors; against the full vectors.
5. *Does the SPLADE kind beat BM25?* Both models against BM25; the one without a query model against the one with.
6. *A good single vector and a reranker:* bge-small's first 100 through the small reranker, Qwen3-Embedding's through the large one (world), beside the above.
7. *Descriptive, no test:* bytes, vectors, weights a text; share of weights on words that are not in the text; how often a claim word's best match is another word; the score with and without the blank tokens; times on the CPU (4 threads) and the card.

Examples for the page (tiny library, a real claim) are chosen by looking, and the page says so.

**Changed or added after the plan was written.** ColBERTv2 was first encoded at the 180 tokens of its file, then at 300 (what its authors use on BEIR) before any of its results were computed; only the 300 are reported. Added: 4 bits and centres alone; the two token models over bge-small's first 100. The card was held twice: a wrong path stopped the second script of the first hold.

**Looked at after the first review, not planned (extra.py, extra.json).** nDCG@10 of ColBERT-small against bge-small on the 188 (the plan had the 188 only for the first three). The sparse model for abstracts only with every added word struck out. Both measures on the same claims (the 188 and the other 112). ColBERT-small over the first 10 and the first 100 of lesson 7's merged list, against that list and against the large reranker over its first 10. All of it is reported, with its ranges, in extra.json; none of it was dropped. places.py (after the second review) reads from the saved scores where the two opening abstracts stand when 10, 20 or 100 of the merged list are put in order. fit.py (after the third) gives the scores of one word in one sentence.
