# Lesson plan: Chunking (lesson 11)

**Question**: one vector cannot stand for a whole paper; where do we cut it, and how big is a piece?
**Slogan**: Cut where the author did.
**Prerequisites**: lessons 1 and 3 (BM25, vector, cosine, token), restated in a clause. Not used: fusion, rerankers. From lesson 10: headings and paragraphs survive a good parser.
**Guest**: QASPER (281 papers, 753 usable questions; 381 on the report half); back to wren's abstracts at the end.

| Section | One idea | Numbers |
|---|---|---|
| start | the vector stops before the answer; the whole paper is too much to read | 510 of 4,667 tokens; the sentence at 2,359 |
| 1 Chunk | text, vector, address | 24 chunks |
| 2 Evidence whole | what a cut destroys | 73, 191, 289, 334 of 381 |
| 3 Equal tokens read | one question scored, step by step; first 5 flatters big chunks | 57 to 261 against 141, 188, 182, 166 |
| 4 Chunk size | cosine falls as the chunk grows; how to read a range | 0.677 to 0.570 |
| 5 Own breaks | the packing algorithm on a real section; the main comparison | 182 to 250, +17.8 (12.3 to 23.4) |
| 6 Overlap | bought and paid; join before handing over | 289 to 365 whole; 182, 191, 211 |
| 7 The orphan chunk | three cures on the same sentence | `runs/out/example.json`, `score.json` |
| 8 Small finds large | whole sections flatter; a winner that did not repeat | 215, 194, 296 against 250, 234, 219 |
| The answers, what to do, wren | does it reach the answer; defaults | `answers.json`, `wren.json` |

Tempting wrong ideas: the biggest chunk is best (2); compare the first 5 chunks (3); hand over whole sections (8).
Asides: evidence counts, model tokens, semantic chunking. Advanced: all tables, real splitters, older runs.
