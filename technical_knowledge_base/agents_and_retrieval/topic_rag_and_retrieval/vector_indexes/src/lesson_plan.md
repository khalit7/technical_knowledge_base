# Lesson plan: Nearest vectors, fast: IVF and HNSW (lesson 5)

**Question**: lesson 3 compared the claim with every vector. That is fine for 5,183. What about millions?
**Slogan**: Look at fewer, miss a few, and count the misses.
**Prerequisites**: a text has a vector and near vectors mean similar texts (lesson 3), recall@k over marked passages (lesson 2), the inverted index (lesson 1); each restated in a clause.

| Section | One idea | Numbers |
|---|---|---|
| 1 Exact search | cost = vectors x numbers; right, and enough for wren | wren's library timed; 62,500 to 1,000,000 paragraphs (`large/flat_ivf.py`) |
| 2 ANN recall | agreement with exact search, not quality | one real question; ANN recall beside marked paragraphs found (`large/quality.py`) |
| 3 IVF | k-means cells, open the nearest | 40 points: 5 cells, 10 comparisons find 17 and 12, miss 24 (`picture/`) |
| 4 nprobe | the dial, and the number of cells fixed at build | the million, 4,096 cells; cells for recall 0.95 |
| 5 Greedy walk | from neighbour to neighbour, gets stuck | 40 points: 1, 9, 24, 12; misses 17 |
| 6 Candidate list, ef | remember the second best | the same question: 19 comparisons, all three |
| 7 Neighbour rule | links in different directions; long links | insert of point 24: links 9 and 12; without the rule 14 points cut off |
| 8 HNSW | the same graph with a way in; layers hardly matter from about 32 numbers on | the million with and without layers; arXiv 2412.01940v3 |
| 9 Which, when | recall against time, building, memory, growth at equal recall; build dials and question dials | the million and its prefixes |

**Order of the failures**: exact is too much work; one cell misses over the border; the greedy walk gets stuck; the nearest links cut the graph up. Each repair answers the failure before it.
**The picture**: forty points in 2D, chosen (seed 4204) so that one question shows all four failures. The page says so; real vectors have 384 numbers, and each point is checked on the million.
**Asides**: many questions at once, the square root, why the search may stop, the building code, terms.
**Not here**: smaller vectors, disk, filters (lesson 6), updates and deletes (lesson 19), pgvector (Databases).
