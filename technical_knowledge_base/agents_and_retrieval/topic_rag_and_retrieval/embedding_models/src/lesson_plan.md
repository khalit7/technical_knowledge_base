# Lesson 3: Search by meaning: embeddings

Question: how can a computer find `twins` for the obesity claim, when they share no word?

Order: lesson 1's mismatch table, now with a model's closeness (1 embedding) / the cosine by hand on the first two real numbers, then all 384 (2) / one word in three sentences, before and after the network (3) / 25 token vectors of `twins` averaged (4) / the search loop on the tiny library, its cost, its code, the birth weight claim (5) / BM25, MiniLM and bge-small on the full library, paired (6) / the claims that only words and only meaning find (7) / the abstract of `twins` is cut before its conclusion (8) / no fixed scale, the prefix (9) / two subjects in one vector, then LIMIT with its dispute (10).

Core ideas (7): embedding, cosine similarity, contextual token vectors, pooling, dense retrieval (with bi-encoder and exact search), the token limit, the single-vector limit.

Left to others: how training makes the vectors (4), indexes (5), cutting documents (6), fusing two rankings (7), pair readers (8). Attention: the architecture course.

Decided by the runs: MiniLM is probably behind BM25, but we cannot be sure (in the first three of the 188 claims the stricter range ends exactly at 0.0; in nDCG@10 on the 300 we cannot tell); "names are for words" was seen on the 188 claims and not confirmed on 320 unused ones, so the page tells it as an example, not a rule; reading 512 tokens instead of 256 gives no gain that can be told from none.
