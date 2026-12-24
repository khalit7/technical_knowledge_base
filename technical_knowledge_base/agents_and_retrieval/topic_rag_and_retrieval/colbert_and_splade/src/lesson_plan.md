# Lesson plan: Between the two, ColBERT and SPLADE (lesson 9)

**Questions**: is there something between one vector per abstract and reading the pair? And can word search learn that "birthweight" has to do with "weight"?
**Slogan**: Every word of the claim looks for its best partner; the score is how well they all did.
**Prerequisites**: lessons 1 (inverted index, BM25), 3 (embeddings), 8 (reranker); nDCG@10 restated.
**Running pair**: the birth weight claim and its "birthweight" abstract (BM25 36th, MiniLM 1st); beside it the CTCF claim (1st, 41st).

| # | Idea | Worked instance | Visual | The tempting wrong idea |
|---|---|---|---|---|
| 0 | opening | two claims, two blind spots | places, four searches | |
| 1 | Late interaction | where the texts meet | stepper: apart, together, late | |
| 2 | MaxSim | 4 x 7 cells of a real pair; then the CTCF claim | matrix stepper; partners in the abstract | word search with extra steps |
| 3 | Residual compression | four numbers, centre and signs | bytes to scale | |
| 4 | Search or reorder | 100 abstracts, 25,014 stored vectors | stepper; differences with ranges | |
| 5 | SPLADE | words added to a real abstract; score by hand | heaviest words, added words | added words are synonyms |
| 6 | Sparsity | loop of lesson 1 on three texts | index filled by words or by the model | |
| 7 | Inference-free search | the claim's weights from a table | differences with ranges | |
| 8 | (short) which one when | table | four designs side by side | |

**Asides**: blanks, why the maximum, makers' numbers, ranges. **Advanced**: ColBERT's settings, PLAID, MUVERA and LateOn, SPLADE's formula and penalty, all results, models.
**Still missing at the end**: the texts were clean so far; lesson 10 gets them out of documents.
