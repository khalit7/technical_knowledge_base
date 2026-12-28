# Near duplicates: MinHash and LSH

Notion: none yet (a link page under Topic: data-curation-and-datasets is made when the lesson is published).

Lesson 6 of the course on data curation and datasets (built 2026-12-28). Reading: why exact hashes miss pages that differ by a date or a counter (a cocktail-blog pair and 1,914 Cloudflare notices from the course's pool), shingles and Jaccard similarity by hand, why comparing every pair is impossible (25.6 billion pairs, 15 days on one core), MinHash on the characteristic-matrix toy and on the real pair, LSH banding and its S-curve (FineWeb's 14 x 8, measured on the pool), union-find clusters and chaining, stage 6 run once on the pool (18,021 of 226,419 pages removed) with the 2^31 bug the world's first code had, candidate verification, what sparrow gained at fixed compute, and global against per-file deduplication. Advanced: the older deduplication page's MinHash and union-find walk-throughs (with their 3D figures and Band designer), SimHash, semantic dedup, dedup at scale, plus this lesson's settings table, every sparrow run and how to reproduce each number. Also four sections of the course root's Dedup lab (MinHash on every pair, its clusters, semantic dedup, the source), each labelled with its older running example.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
