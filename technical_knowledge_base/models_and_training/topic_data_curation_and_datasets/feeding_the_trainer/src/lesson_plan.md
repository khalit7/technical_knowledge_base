# Lesson 19 plan: Feeding the trainer at scale: shuffling, streaming, resuming

## Run plan (written 2026-12-28 20:20, before any sparrow run)

What is compared: three read orders of ONE fixed set of training documents, at fixed compute (sparrow, 60M weights,
160M tokens = 4,882 steps of 32 x 1,024 tokens, seed 0 for the weights). The documents are exactly the 193,074 FineWeb
rows that the world's run fineweb_s0 reads (159,973,419 tokens: one epoch, every document once in every arm). They are
scored by DCLM's fastText classifier (the world's quality stage), cut into 10 quality buckets of equal tokens (about 16.0M
each), each bucket into 8 shards: 80 shards written in bucket order, lowest scores first.

Arms (orders from src/runs/orders.py, kept in ~/kb_data/data/l19/work):
- (a) sorted: shards read in the order written, no shuffle. Every batch holds one bucket; bucket b runs from about step
  488 b to 488 (b + 1).
- (b) buf1k: Hugging Face datasets 5.2.0, IterableDataset over the 80 shards, shuffle(seed=0, buffer_size=1000,
  max_buffer_input_shards=1): shard order shuffled, a 1,000-document buffer fed one shard at a time.
- (c) global: one global permutation; this is the world's fineweb_s0 order (checked: the token stream is identical), so
  arm (c) must reproduce fineweb_s0's final numbers bit for bit (a determinism check).
Measured on CPU only (no runs): shard order shuffled without a buffer; datasets 5.2.0's default (buffer fed round robin
from 10 shards).

Measures: the course's main measure (C4 100-domain bits per byte; HellaSwag, ARC-Easy, PIQA, SciQ accuracy, chance
beside them); bits per byte on held-out FineWeb rows of each quality bucket (refs/bucket_0..9, >= 200,000 bytes each,
no text shared with training documents), at 10 evaluations (one at the end of each bucket of arm (a)); the training loss
every 50 steps, read at the bucket boundaries of arm (a). Wikipedia and FineWeb-Edu bits per byte as contrasts only.

Seeds and verdicts: one weight seed (0) per arm. The world's fineweb_s0..s2 give the global-permutation arm's spread on
these documents' kind (three different subsets, so it is a spread of data and weights). Verdict spread = max(pooled
spread, the course's reference floor: C4 0.0114, HellaSwag 0.0015, ARC-Easy 0.0041, PIQA 0.0033, SciQ 0.0053); with
one seed for (a) and (b) the floor is used and said so. Under 3 spreads: "cannot tell". A second seed of (a) (seed 1,
order unchanged) runs only if (a) against (c) on C4 is within 3 spreads.

Prediction (written before the runs): (a) ends worse on C4 and on the early buckets' held-out text, better than its own
mid-run self on the last bucket's (recency); its training loss jumps at each bucket boundary. (b) close to (c) on the
main measure (shards are short next to the run: 61 steps each), but its per-batch mix is narrow (2.2 buckets a batch).

## CPU results already in hand (src/runs/orders.json, resume.json; 2026-12-28 20:35)
Buckets per training batch (32 x 1,024 tokens; 10 buckets): sorted 1.00; shard order shuffled, no buffer 1.01;
classic 1,000-document buffer 2.19; datasets 5.2.0 default (buffer fed from 10 shards) 6.39; global permutation 9.60.
Resume at k = 640 of 4,000 samples in 8 shards: Megatron-style index exact; HF IterableDataset without shuffle exact
(state: shard 1, example 140); with shuffle(buffer 1,000): 860 never read (the shuffle had read 1,500, handed out 640);
StatefulDataLoader: map-style exact, plain HF stream with 2 workers exact, HF shuffle with 2 or 4 workers fails to resume
(IndexError, datasets 5.2.0 + torchdata 0.11.0), with max_buffer_input_shards=1 and 2 workers 1,360 never read;
restarting the epoch with the same seed reads 640 twice; skipping k samples of a fresh seeded loader is exact (it re-reads).

## The lesson
Opening. Lesson 18: documents became token files and fixed-length windows; Megatron's three index arrays make a sample
order a function of a seed and a count. Now the world's FineWeb rows as a pipeline leaves them: 80 shards, written one
quality bucket after another (two real pages, a bucket 0 and a bucket 9 one). sparrow on one GPU reads 32 windows a step;
a real run reads on hundreds. Question: who reads which window, in what order, fast enough, and how does it carry on
after a crash? At the end: design a loader for a multi-GPU run and say what it guarantees.
"This lesson's 7 core ideas": 1 Sharding, 2 Shuffling, 3 Global permutation, 4 Shuffle buffer, 5 Streaming,
6 Data-loader state (resumable loading), 7 Elastic determinism. Plus three unnamed sections: what the order cost sparrow
(the runs), workers and prefetch (short, link to PyTorch's Dataset and DataLoader), index-based or streaming (the trade).

Sections (question; worked instance; idea; slogan; wrong idea; check):
1 Sharding: who reads which window? Data parallelism in one clause (every GPU a copy of the model, a different part of
  each batch, gradients averaged: rank = one such process); global batch = per-rank batch x ranks (sparrow 32 = 4 x 8).
  Two ways: deal shards to ranks then workers (round robin; 80 shards over 4 ranks x 2 workers = 10 each; a count that is
  not a multiple leaves workers idle) or one global order of windows and each rank takes its slice (rank r takes
  positions r, r + R, ...). Rule: every window once per epoch, none twice. Wrong idea: each rank shuffling its own copy.
2 Shuffling: why the order matters. SGD assumes each batch is a fair sample; sorted shards make every batch one
  bucket (1.00); sparrow arm (a)'s training loss steps at each bucket boundary (figure from the run).
  Slogan: the loader decides what each step learns from.
3 Global permutation: number every window, permute with a seed (Megatron shuffle_index, lesson 18): 9.60 buckets a
  batch of 10; needs random access (token files, memory map). Code: 6 lines.
4 Shuffle buffer: for streams read in order: shuffle shard order, keep B examples, emit a random one, refill. Stepper on a
  tiny example (3 shards of 4, B = 4). Mixes only within about B: 2.19 buckets a batch with B = 1,000 and shards of
  2,400 documents; datasets 5.2's default feeds the buffer from 10 shards: 6.39. Wrong idea: a buffer gives a random order.
- What each order cost sparrow (runs): the table (C4, four accuracies, chance), per-bucket bits per byte figure; verdicts.
5 Streaming: reading shards from object storage while training (HF streaming, MDS, LitData); start at once, no copy,
  approximate shuffle; local cache. Workers and prefetch: one paragraph, link to PyTorch lesson sections 4, 8, 9.
6 Data-loader state: what must be saved to resume exactly. Table of the CPU test. Index loader: one integer.
  Stream: shard, offset, buffers, per-worker RNG; HF: buffer lost (860). StatefulDataLoader. Check: write the test.
7 Elastic determinism: same order on another GPU count: global batch fixed and divisible (18 on 1,2,3,6,9,18, not 7),
  order defined globally (Megatron) or by canonical nodes (MosaicML num_canonical_nodes).
- Index-based or streaming: the trade (table: start time, shuffle, resume, storage, elastic, who uses).
Summary for later: the 7 ideas each one line; the table; new terms; still open: lesson 20 (the whole course on one page).

At scale boxes: Llama 3 405B 466 interruptions in 54 days (419 unexpected) (resume); FineWeb ships ~2 GB Parquet files with
2 MB row groups (streaming); MosaicML shuffle block default 262,144 (buffer); Megatron's index order (global permutation).

Advanced: A1 Megatron's shuffle index in code (lines at core_v0.21.0); A2 the HF state dict and its 1,500 read-ahead;
A3 the resume failure with workers (IndexError), num_shards trap; A4 MosaicML shuffle algorithms and canonical nodes;
A5 maintenance status (torchdata, MDS maintenance; HF, LitData, Ray active); A6 probability of the right answer and
contrast sets for the runs; then the older page's units (sl-s8..s12, s15) unchanged.

Terms: rank, worker, data parallelism, global batch, shard, epoch, quality bucket, quality score, shuffle, global
permutation, shuffle index, random access, memory map, shuffle buffer (B), round robin, object storage, streaming,
local cache, prefetch, data-loader state, checkpoint, StatefulDataLoader, elastic determinism, canonical nodes,
index-based loader, streaming loader; from earlier lessons: sparrow, recipe, bits per byte, accuracy, seed spread,
noise floor, cannot tell, FineWeb rows, token file, window, DCLM classifier.
