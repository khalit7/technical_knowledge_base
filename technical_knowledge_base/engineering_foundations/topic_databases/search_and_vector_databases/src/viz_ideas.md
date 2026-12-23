# Visualisation ideas: Search and vector databases

Scored 1 to 5 on teaching value (T), data reality (D), fit to the page (F). Built ones first.

| # | Idea | T | D | F | Placement | Status |
|---|---|---|---|---|---|---|
| 1 | One query, four ways on a toy vector space: brute force, IVF 1 probe, IVF 2 probes, HNSW (layered greedy walk then beam search), distance computations and recall counted | 5 | 3 (toy, but the real HNSW and k-means algorithms, exact counts) | 5 | Reading 9, before/after animation | built, then removed 2026-10-19 (overlap fix): ANN internals belong to Vector indexes from the inside, whose HNSW and IVF-PQ labs animate them on real vectors; Reading 9 links it |
| 2 | Filtered search on the same toy: post-filter, iterative scan, pre-filter | 5 | 3 | 5 | Reading 12, animation | built, then removed 2026-10-19 (overlap fix): Vector indexes from the inside owns filtered search (animation and Filter lab); Reading 12 keeps the pgvector measurements |
| 3 | Inverted index built question by question from real Postgres lexemes, then the query answered from postings, against a LIKE scan | 5 | 5 (real to_tsvector output) | 5 | Reading 3, before/after animation | built (`24_js_rd_inv.js`); replaced by the 3D stage `32_js_sc_inv.js` on 2026-11-06 (idea 15) |
| 4 | BM25 worked on six real questions with k1 and b sliders, idf table, and the tf saturation curve | 5 | 5 | 5 | Reading 4, inline | built (`25_js_rd_bm25.js`) |
| 5 | RRF of the BM25 and real cosine rankings with a k slider, formula shown per row | 4 | 5 | 5 | Reading 13, inline | built, then removed 2026-10-19 (overlap fix): The retrieval pipeline owns fusion (RRF derivation, Fusion lab); Reading 13 keeps the measured Postgres hybrid and its SQL |
| 6 | ANN lab: recall against latency (log 1-recall axis, log ms) for every measured setting (HNSW m 8/16/32, IVFFlat 523/2000 lists, halfvec, binary with re-ranking, exact), knob slider, median/p95 toggle, size and build stat tiles | 5 | 5 (measured) | 5 | Tab | built (`41_js_ann.js`, renamed `27_js_rd_ann.js` when the chart moved inline on 2026-10-24, idea 18) |
| 7 | Memory calculator from the measured bytes per vector (vector part exact, link part from the measured index) | 4 | 4 (estimate stated) | 5 | ANN lab tab | built |
| 8 | Retrievers side by side: real labelled questions, five retrievers' top 5, relevant marked, plus averages | 5 | 5 | 5 | Tab | built (`45_js_side.js`) |
| 9 | Measured tables (index settings, quantisation, filters, hybrid) drawn from the inputs | 4 | 5 | 5 | Reading 10 to 13 | built (`26_js_rd_tables.js`) |
| 10 | 2D projection (UMAP/PCA) of the real 522,931 embeddings | 2 | 4 | 2 | | rejected: projections distort neighbourhoods, so the picture would teach the wrong lesson about "near" |
| 11 | Live Lucene segment merge simulator | 3 | 2 | 3 | | rejected: the storage sibling's LSM lab already teaches the merge pattern; linked instead |
| 12 | Product quantisation codebook animation | 3 | 2 | 3 | | rejected for now: pgvector has no PQ to measure; the arithmetic is given in prose |
| 13 | Running a dedicated vector DB (Qdrant) locally for a measured comparison | 4 | 5 | 4 | | not done: time budget; the page says the dedicated-store numbers are vendor-run and tells the reader to measure |

What the methodology lacked: guidance for toys whose algorithm is real but whose data is illustrative (2D). Here the toy is labelled illustrative, the counts are exact for the toy, and the real numbers sit in the same section.

## 2026-10-24 rebuild to the teaching contract
| # | Idea | Kind | Placement | Status |
|---|---|---|---|---|
| 14 | Hero: one question through words (analyse, GIN, BM25) and meaning (embed, HNSW, cosine), fused by RRF in one SQL statement, measured numbers on the boxes | static annotated diagram | top | built (`23_js_rd_figs.js`, `svHero`) |
| 15 | The running question through Postgres analysis, from its real `ts_debug` (tokens, stop words struck, stems, tsvector) | static diagram on real data | section 2 | built (`svAnal`) |
| 16 | LIKE scan against the full-text and trigram GIN indexes, log-scale bars | static bars on measured data | section 3 | built (`svLike`), replaces a four-row table |
| 17 | One document through an Elasticsearch shard: buffer, translog, refresh, segments, delete mark, merge, flush | stepper (process) | section 6 | built (`esCard`); clock illustrative, defaults from Elastic docs |
| 18 | ANN lab chart moved inline (recall against latency, every measured setting) | parameter chart | section 8 | moved from the ANN lab tab, which was removed |
| 19 | Filtered search: recall, rows and latency per method at 1% and 10% | bars on measured data | section 10 | built (`svFilt`); the table moved to a closed block |
| 20 | Hybrid: nDCG@10 per retriever on Quora and SciFact | bars on measured data | section 11 | built (`svHyb`); the table moved to a closed block |
| 21 | Where each store keeps its data (RAM, local disk, object storage) for pgvector, Qdrant, Weaviate, Milvus, Turbopuffer | static annotated diagram (structure) | section 12 | built (`svTiers`) from vendor architecture docs |
| 22 | Memory calculator moved inline | calculator | section 12 | moved from the ANN lab tab |
| 23 | Zero-downtime rebuild (v1 and v2 side by side, switch, drop), shared by Elasticsearch reindex and pgvector re-embedding | static diagram (process with states) | section 13 | built (`svRebuild`) |
| 24 | Vector column's share of the table as a stacked bar | | | rejected: one sentence ("78% of the table") says it |
| 25 | Real photograph or screenshot | | | rejected: nothing physical to show; a mechanism page |

## 2026-11-06 (split layout, renderer v2)
| # | Idea | Status |
|---|---|---|
| 14 | Hero as a 3D stage: the running question down a words lane (lexemes, GIN postings, BM25 bars) and a meaning lane (embedding comb, points at their measured cosine distance, cosine bars), fused by RRF at the back | built (`31_js_sc_hero.js`), replaces the 2D hero |
| 15 | Inverted index in 3D: lexeme rows by question columns, block height = tf; query lookup, BM25 bars, then the LIKE scan | built (`32_js_sc_inv.js`), replaces the 2D stepper (`24_js_rd_inv.js`, deleted); its table kept as text in a closed block |
| 16 | BM25 tf-part as a bar field over tf and length: raw tf, saturation, length normalisation, the six questions on it | built (`33_js_sc_bm25.js`); the slider card stays 2D beside the formula |
| 17 | Lucene write path in 3D: buffer tray, translog strip, segments, delete marks, merge, flush | built (`34_js_sc_es.js`), replaces the 2D stepper |
| 18 | Filtered pgvector query: 1,000 nearest candidates in scan order, 40 a row; post-filter, iterative scan, B-tree pre-filter, the 10% case, the planner | built (`35_js_sc_filt.js`); tenant positions illustrative, numbers measured; the 2D bars stay beside "What to do" |
| 19 | Storage tiers (RAM, SSD, object storage) as stacked floors per store | not built: a static comparison of five products reads well as the 2D grid; candidate for a later pass |

## Lesson 17 (2026-12-23)
- One drawing used three times: the same six messages found by words (stems under each), by meaning (a bar for the distance), by both (two places and the sum). Two searches to choose from, so that E4012 against E4021 can be seen.
- The filter as steps on a grid of the 1,000 nearest passages, 40 in a row: the first row is what the index hands over; Emma's ten stand at their true places (257 to 972).
- 2D everywhere: every drawing is a list, a grid or two axes; depth would carry nothing.
