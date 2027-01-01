# Lesson 18 plan: From documents to tokens on disk: formats, shards, packing

Written before the HTML (2026-12-28). Numbers come from `src/data/l18.json` (written by `~/kb_data/data/l18/scripts/collect.py` from the measurements and runs listed in `src/README.md`).

## The question
Lessons 1 to 17 chose the recipe: which documents to keep and in what proportions. The kept documents now have to become something a GPU can read fast, in the right order, with nothing corrupted. What is on disk between "a cleaned page" and "a batch of token ids", and how do documents of every length fill fixed-length training windows?

Worked world: the FineWeb rows of the pool (573,449 documents, 474.9M sparrow tokens), the recipe sparrow trains on in this lesson's packing runs. Format measurements on the first 2,000 and 20,000 of them (file order = token-file order).

## Core ideas (headings, in order)
1. **JSON Lines and compression**: one record per line; zstd shrinks 2,000 documents from 7.43 MB to 2.61 MB; a compressed stream has no random access (to answer any question you decompress and parse everything: 197 ms for 20,000 documents).
2. **Parquet: columns, row groups, statistics**: the same cells reordered by column, in row groups, with a footer of offsets and min/max; FineWeb's own file (2.15 GB, 972 row groups, 3.81 MB footer); counting scores reads one column (1.4 ms against 197 ms); a filter on file_path touches 3 of 972 row groups; size is not the point (26.56 MB against 26.95 MB at zstd 3).
3. **Arrow and memory mapping**: Parquet's uncompressed in-memory twin; an Arrow file can be memory-mapped: open in 0.19 ms, any row on demand (200 random documents in 5.6 ms); it costs disk (73.8 MB, as big as the raw JSONL). Hugging Face datasets caches every dataset this way.
4. **Shard formats for streaming**: one short section: shard defined; WebDataset (tar), MDS (shards plus index.json), LitData (chunks plus index); what each is for; old measured sizes labelled.
5. **Token file**: a flat array of ids plus an index of document ends; sparrow's file for FineWeb rows: 949,862,874 bytes = 2 per token, index 4,587,600 bytes; worked on one page (380 tokens, ids shown); datatrove v0.11.0 lines; the id width rule (uint16 only up to 65,536 ids): Qwen3 ids written as uint16 corrupt 1,925 of 2,000 documents.
6. **Megatron's index arrays**: document index, sample index, shuffle index; the sample order is a function of the seed and the count; a restart needs one integer; the old stepper on twelve documents; sparrow's own loader as the minimal version (a seeded permutation of documents, cut every 1,024).
7. **Packing**: padding against concatenation against best-fit packing on sparrow's 1,024-token window: 57.7% real tokens with one document per window, 100% with concatenation (2.23 documents per window), 99.94% with best-fit (100 extra windows of 156,638); twelve real documents drawn.
8. **Document mask**: attention only within a document, positions restarting at 0; 31.5% of a concatenated window's causal pairs cross documents; the code that ran (flex_attention mask_mod); the test (2 documents in a window give the losses of each alone: max difference 9.5e-7 on CPU); Megatron's flags.

Then: **What sparrow measured** (the four arms at fixed compute; verdicts with the noise floor) and **The dispute** (Llama 3 "limited impact" against Zhao et al. 8.08 against 9.07, with their setups; what our evaluation favours).

## Per section: tempting wrong ideas
1. "Compression level changes read speed": barely; it changes write time and size.
2. "Parquet is much smaller than compressed JSONL": within 1.5% here.
3. "Memory-mapped means loaded into RAM": pages are read when touched.
5. "uint16 is enough for token ids": only up to 65,536 ids; nothing crashes, the text changes.
6. "Shuffle the token file in RAM every epoch": the order is three small arrays computed from a seed.
7. "Concatenation wastes nothing": every position is real, but documents are cut and attend to unrelated neighbours.
8. "A document mask costs extra compute": a block-sparse kernel skips the masked blocks (our bench measures it).

## Checks (optional, one click)
1: will a higher zstd level make reading slower? 2: which query does Parquet not speed up? (reading all the text). 5: what does a 16-bit file of Qwen3 ids look like after decoding? 6: what must a checkpoint save to resume? 7: predict the real-token share of padding at 1,024 before the reveal.

## At scale boxes
After 2: FineWeb ships Parquet (2 GB files, row groups of about 1,000 rows); DCLM-baseline and Nemotron-CC ship zstd JSONL. After 5: datatrove writes uint16 by default (token_size=2); Llama 3 405B's loaders needed about 11 MB/s of ids (old cost model, derived). After 8: Llama 3 used a document mask ("limited impact" in standard pretraining, important for long-context continued pretraining).

## Summary for later
The 8 core ideas, one line each; a table: form / who reads it / random access / bytes per sparrow token; new terms; what is still open: how the windows reach many GPUs in a good order and survive a restart (lesson 19: Feeding the trainer at scale: shuffling, streaming, resuming, plain text, not built yet).

## Advanced
A1 the older page's sections for this lesson (the idea, two lives, compression, Parquet and Arrow, shard formats, token files, packing, cost model), unchanged with their ids and old numbers (2,000 FineWeb documents of another sample, Qwen3 tokens, Apple M1 Pro), the root Tool map's storage section copied. A2 Lesson 19's units (sharding, shuffling, streaming, loaders, resuming, design questions), alive and unchanged. A3 this lesson in depth: the experiment's setup, per-seed numbers, the probability of the right answer, the timing bench, Best-Fit Decreasing as code, pinned lines.

## Terms (where defined)
corpus (opening), document, metadata, JSON Lines, compression, gzip, zstd, compression level, stream (1); columnar, Parquet, row group, column chunk, footer, statistics, projection (2); Arrow, memory mapping, page cache (3); shard, WebDataset, MDS, LitData (4); token file, index, end-of-document token (EOT), id width, uint16, uint32 (5); sample, epoch (re-defined), document index, sample index, shuffle index, seed, consumed samples (6); window, context length T, padding, concatenation, best-fit packing (7); attention mask, causal mask, document mask, position, reset positions (8); fixed compute, real-token share, tokens per second (9).
