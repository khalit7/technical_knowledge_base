# Lesson plan: Smaller vectors, bigger collections (lesson 6)

**Question**: lesson 5 found the nearest vectors without looking at all, but every vector had to be in memory and every passage was allowed. What if they do not fit, and what if the search may only return some?
**Slogan**: Find with small codes, decide with full vectors, and count what the filter leaves.
**Prerequisites**: cosine (lesson 3), ANN recall, opening a point, the candidate list, k-means (lesson 5), each restated in a clause.

| Section | One idea | Worked on |
|---|---|---|
| 1 Memory bill | vectors x numbers x bytes; a random read costs 700 comparisons | the million, a hundred million; a read timed past the page cache |
| 2 int8 | a byte for each number, almost free | the first number of "Noble Roman's": 78; its cosine; recall over all |
| 3 One bit | the sign is enough for a rough order; why models differ | 8 signs by eye, 384 counted; three models on wren's library |
| 4 PQ | whole pieces from a learned list | the same vector as 48 codewords; k-means in four steps; code |
| 5 Lookup table | a score is a sum of look-ups | the three first rows and the sum; the whole loop in five steps |
| 6 Rescoring | repairs the order, not what is missing | the places of the true ten by PQ and by bits |
| 7 On disk | codes steer, one read brings vector and links | 87 reads of the same question; counts; the authors' program |
| 8 Filters | first, after, inside | forty points, six allowed; the million at 1, 10, 50 in 100; owners by subject |
| 9 Deletes | a mark is a filter | half deleted against a new graph |
| 10 Which, when | the bill decides, then the filter | table |

**One vector and one question all the way**: "Noble Roman's" and lesson 5's pizza question, so that every method is seen on the same case.
**Asides**: Matryoshka, fast scan, a real filter (years), two links far.
**Advanced**: residuals (IVF-PQ), OPQ, RaBitQ, TurboQuant, ScaNN, Vamana's alpha, ACORN, scale.
**Not here**: keeping an index right (lesson 19), cost of a service (lesson 20), pgvector (Databases).
