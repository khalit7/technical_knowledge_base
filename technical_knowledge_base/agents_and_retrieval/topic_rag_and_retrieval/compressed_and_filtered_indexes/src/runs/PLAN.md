# Runs of lesson 6 (CPU only, at most 4 threads, nice 15; Ryzen 9 9950X, other jobs running)

Written before the runs; what they were for, and what was changed afterwards is at the end.
Data: lesson 5's million (`$L5`, read only): 1,000,000 paragraphs of BEIR's HotpotQA (CC BY-SA 4.0), 1,000 questions, exact neighbours. Everything learned (ranges, codebooks, rotations) is learned on 100,000 stored paragraphs, seed 6, never on questions. ANN recall@10 as in lesson 5.

| Script | Question | Output |
|---|---|---|
| `codes.py learn, score, time` | bytes, recall alone and rescored (10 to 1,000), marked paragraphs lost with paired 95% ranges, scan time (7 passes) for int8, 1 bit, PQ 24 to 192, OPQ, RaBitQ | `out/codes.json`, `scan_times.json`, `learn.json` |
| `pq.py` | the printed code; 20 questions give the same ten as Faiss | (in `codes.json`) |
| `bits.py` | why some models survive one bit: number of numbers, one-sided places; wren's library, three models; claims that share a marked abstract drawn together | `out/bits.json` |
| `example.py` | the worked question and paragraph | `out/example.json` |
| `pictures.py` | k-means picture, trace of the disk search, signs, one random read past the page cache (5 x 400) | `out/pictures.json` |
| `filters.py`, `walk.cpp`, `run_walks.sh` | graph as in lesson 5 without layers; codes steer (reads counted); filter after, inside, two links far; deletes | `out/filters.json`, `walks.jsonl`, `graph.jsonl` |
| `deletes.sh` | the graph built again on the live half | `out/rebuilt.jsonl` |
| `diskann_check.py` | does the authors' DiskANN read as many blocks as we count? | `out/diskann.json` |
| `sheet.py 83` | six allowed points of the forty: chosen (seed 83 of 4,000) so that filter after returns nothing and filter inside is right | `out/sheet.json` |

Added after the first review: `sheet_rule.py` (the walk of `sheet.py`, for import) and `round2.py` -> `out/round2.json`: PQ's errors over all and over the true ten, vectors outside the int8 range, 20,000 random choices of six on the sheet, and a random filter as large as the year filter, then walked with `walk filter <docs> <q> $L6/f_share_y_truth.i32 $L6/links.i32 1000000 1000 $L6/f_share_y_attr.i32 $L6/f_share_y_want.i32 inside 20 40 80 160 320 640` -> `out/walk_year7.jsonl`.

Added after the second review: `walk.cpp` writes a line for each question when `TRACE=<file>` is set (same search, same counts); `trace.py 870` reads it for the owners by subject (`walk filter ... f_topic_other_* inside 40`, and `topic_own`) -> `out/trace.json`: when the results are full, how many paragraphs are nearer than the worst of them, the example with the Minnesota question (chosen among the 25 closest to the average number of comparisons), and the gaps between neighbours in the true ten.

`crossing.py` -> `out/crossing.json`: where filter first and filter inside cost the same on 62,500, 250,000 and 1,000,000 paragraphs, and how many questions have no allowed paragraph among their nearest hundred (after the expert reviewer's script).

Validity: `walk.cpp` in plain mode gives recall 0.835 at 1,048 comparisons (ef 40), as lesson 5's own program does on the same kind of graph.
Changed afterwards: two of the 384 numbers are 0 in every vector, so their int8 step is set to 1/255 (`example.py`); diskannpy waits for ever with one thread, so it is opened with four and still asked one question at a time.
Versions: Faiss 1.16.1, hnswlib 0.8.0, diskannpy 0.7.0 (PyPI wheel for Python 3.11, MIT licence, in its own environment in `$L6`).
