# How this page is built

Lesson 19 of the data curation course (a lesson, not a reference): "Feeding the trainer at scale: shuffling, streaming, resuming". Prefix `ft`. Build: `bash src/build.sh` (runs `data/make_page_data.py`, then assembles `../index.html` from `parts/`, filling `[[key]]` numbers from `data/facts.json` with `data/fill.py`).

## Files
- `parts/`: the template's head, split CSS, RD helpers, 3D renderer and tabs (unchanged), `03_ft_css.html` (this course's lesson CSS, from lesson 4), `10_header.html`, Reading `20_read_a` to `_e`, `30_js_ft_figs.js` (the Reading figures), Advanced `35_tab_adv_a.html` (A1 to A6), `36_tab_adv_c_old.html` and `37_tab_adv_z.html`, Further reading `39_tab_more.html`.
- Older units (copied by `old/port_old.py`, see below): `04_old_sl_css.html`, `36_tab_adv_c_old.html`, `42_` to `48_js_old_*.js`; `41_js_old_shim.js` and `49_js_old_unshim.js` make their redraws run on the Advanced tab.
- `data/make_page_data.py` writes `parts/22_js_ft_data.js` (window.FTD) and `data/facts.json` from `runs/`; `data/prose.json` holds the hand-set reading times and the two sentences that read the runs.
- `runs/`: the scripts that produced every number, as they ran (paths written with `~`): `prep.py` (scores, buckets, shards, held-out text per bucket), `orders.py` (the read orders and their per-batch counts, real Hugging Face library), `resume.py` (the resume tests), `train_l19.py` (the world's `train.py` with another read order and ten more reference sets), `gpu_queue.sh` (one run per gpu1 hold, lowest priority); their outputs `prep.json`, `orders.json`, `resume.json`, `resume_seqs.json`, `world_fineweb_seeds.json` (the world's fineweb_s0..s2) and `l19_<order>_s<seed>.json` (the runs' result files); `requirements_l19_venv.txt` (the pinned CPU environment: torch 2.14.0+cpu, torchdata 0.11.0, datasets 5.2.0).
- `check_l19.mjs`: the page's own browser check (figures drawn, stepper steps, NaN scan, screenshots).
- `terms.json` (term order: 0 problems), `ledger.json` (built by `old/make_ledger.py`), `lesson_plan.md` (written before the HTML; the run plan before the runs).
- Large files outside the repo: `~/kb_data/data/l19/` (the venv, `w/` with links to the world, the orders, held-out text, runs and logs).

## Built as lesson 19 (2026-12-28 course)
New page; no older page of this name. It takes over, from the older "Storage and loading at scale: formats, shards, streaming" (now rebuilt as lesson 18 by another author), the units of the course map row 19, and one sentence of the topic root.

Units taken over, each with its source id and where it now lives:
| Source | Unit | Here |
|---|---|---|
| storage_and_loading `sl-s8` | Sharding across files, ranks and workers; Fig. 7 `stg-shard` (3D stage); the `split_dataset_by_node` fallback; the num_shards trap after shuffle (datasets 5.0.1); shard size | Advanced, copied whole; taught in Reading section 1 |
| `sl-s9` | Shuffling: three ways; Fig. 8 `stg-buf` (3D stage); the measured 11-shard corpus (1.1, 9.0, 10.5 buckets); the shuffle visualiser `sl-s-card` and summary `sl-shsum` | Advanced, copied whole; taught in Reading sections 2 to 4 on sparrow's own shards |
| `sl-s10` | Streaming from object storage, three ways | Advanced, copied whole; Reading section 5 |
| `sl-s11` | Data loaders and prefetch, `sl-pf` before/after figure, the iterable-dataset worker trap with its output, loader speed, mixing at load time | Advanced, copied whole; Reading section 5 links the PyTorch course |
| `sl-s12` | Checkpointing the data state, the measured resume table `sl-restbl`, the resume panel `sl-r-card`, Llama 3's interruptions | Advanced, copied whole; Reading section 6 (new CPU test) |
| `sl-s15` | Design questions (three rehearsal answers) | Advanced, copied whole |
| root `rd-s10` | "the loader ... shuffles approximately, and must resume exactly after a crash. When the weights are applied at load time ..., changing the mix needs no reprocessing" | Reading sections 4, 6 and the trade section |

Only changes to the copied units: CSS scope `#t-read` to `#t-adv`; `25_js_sl_vis.js`'s early return now tests its own figure (`sl-pf`) instead of lesson 18's `sl-shd`; redraws registered on the Advanced tab. Their text, numbers and section numbers are the older page's (labelled as such in the Advanced tab's opening note).

Measurements (this machine, December 2026): 193,074 FineWeb rows (the documents of the world's run fineweb_s0), scored by the world's DCLM classifier, 10 buckets of equal tokens, 80 shards. Buckets per training batch: sorted 1.00, shard order only 1.01, buffer of 1,000 one shard at a time 2.19, datasets 5.2.0's default buffer (10 shards) 6.39, global permutation 9.60. Resume on CPU at k = 640 of 4,000: index, HF stream without shuffle, StatefulDataLoader (map-style; plain stream, 2 workers) exact; HF buffer 860 never read; StatefulDataLoader over the default buffer with 2 or 4 workers fails with IndexError.

Reading time: 26 min in the main line (6,059 words), 10 in closed asides; Advanced 22 (audit_pages, after fix list 8). Seven core ideas, each with its visual; the three unnamed sections (the runs, the trade, the summary) carry one table each. The length is what the seven ideas need with one worked instance each on the world; mechanics (library states, every loader row, MosaicML's algorithms) are in Advanced.

Ledger: built by `old/make_ledger.py`: 437 units (262 core, 173 depth, 2 fat: two widget instructions of the older shuffle visualiser, which stay on the page anyway), 112 of them taken over; `ledger.py check` 0 problems.

Links to lessons not published yet (plain text): lesson 7 Quality classifiers, lesson 12 Choosing weights with small proxy runs, lesson 20 Choosing a data recipe. Lesson 18 is linked by its Notion id with its new title: publish this lesson after lesson 18.

## Fix list 1 (2026-12-30, early expert read, CPU only)
- Section 4 teaches both buffer shuffles with a switch on one stepper (two step lists): the classic buffer (replace a random slot; datasets 4.8.5 and 5.0.0, WebDataset) and the half-flush buffer of datasets 5.1.0 and later (fill to B, permute, yield all but B/2; `iterable_dataset.py` lines 2053 to 2079 in 5.2.0, whose docstring still describes the classic one). Measured side by side with the real library in each version (`runs/buffers.py`, venv `~/kb_data/data/l19/venv500` with datasets 5.0.0): buckets per batch 2.55 classic against 2.19 half flush (seed 1: 2.51 and 2.15), one-bucket batches 320 against 557; the 5.2.0 order reproduces order_buf1k exactly. Resume: the classic buffer loses 1,000 (`runs/resume_classic.py`), the half flush 860.
- Also fixed: DistributedSampler is strided (Megatron's slices are contiguous); shards per batch add (k + B/S, measured 2.32 and 9.53); separate_final_epoch puts a partial last epoch after the full ones; bucket 9's score range (0.165 to 1.0, mean 0.50; 7.1% of training documents above 0.2; `runs/score_stats.py`); FineWeb over 20,000 files (HF API: 110 dumps, CC-MAIN-2024-30 250 files, 0.48 TB); DataLoader lesson sections 4, 7 and 8, and its section 9 linked from section 6; the new-seed restart row moved into the resume table; the 2-worker failure is with the default buffer only; release dates; set_epoch as the code does it; MosaicML's cache_limit; nanoGPT's random offsets; held-out check is exact hash only.
- Every result stated before the runs is now a prediction or PENDING; run (c) is compared with fineweb_s0 on training losses at every logged step and final evaluations (the epochs field and evaluation steps differ by design).
- Not done: the world's to-do (rerun make_refs.py against the full pool) needs the full trafilatura pool, whose extraction was stopped at 164 of 200 files, and would rewrite the world's refs; the refs these runs use have the v1 hashes (meta/refs_sha_v1.txt).

## Runs (2026-12-31, card 1)
l19_sorted_s0 (19:17 to 19:29), l19_global_s0, l19_buf1k_s0, then l19_sorted_s1 (C4 (a) against (c) was 1.08 floors with one seed, under 3). Each about 11.5 min. Run (c) equals the world's fineweb_s0: training loss at all 97 logged steps and the final evaluations. Results: C4 cannot tell (a against c 1.1 spreads, b against c 0.6); SciQ better for (a) and (b) against (c) (8.2 and 9.4 spreads; (c) is the lowest of the world's three seeds on SciQ); at the bucket boundaries only the switch into bucket 9 tells (sorted -0.328 nats against (c) 0.016, 5.0 spreads of 0.068; the other eight at most 1.5); per bucket the sorted model is better on bucket 9 (read last) by 0.038 bits per byte (3.3 spreads), and on bucket 0 (read first) it is worse by 0.030 (2.6 spreads): cannot tell.

## Fix list 2
fill.py fills until no [[key]] is left (prose.json paragraphs contain keys) and the build fails on any left; check_l19.mjs checks it too. Results text: SciQ cautions in an aside (world three-seed mean, the 1,000-question test's own noise), per-bucket verdicts on C4's floor with the two-seed mean (only bucket 9 clears), the boundary drops against (c)'s, the final training loss as a text comparison, the stragglers rule in section 4 (with its derivation), the resume losses explained (A3), node, dump and parallel file system defined, window against document in section 3.

Fix list 3 (2026-12-31, CPU only): "What each order cost sparrow" gained a main-line paragraph on what sparrow could and could not tell and why large runs still shuffle globally (MosaicML's "Shuffling" page quoted; no opened source measures the cost at scale, said plainly). The IndexError on resume with StatefulDataLoader over a buffered `IterableDataset` was traced (`src/runs/trace_indexerror.py`, `indexerror_trace.txt`): `_inner_load_state_dict` indexes past the saved sources list, a bug since the Stream guide shows this use. Canonical-node dealing read from MosaicML Streaming 0.13.0 `partition/orig.py` (one node count must divide the other). Floors, prefetch, the loader self-test and the 6-rank example moved into closed asides to keep the main line near its old length.

Fix list 4 (2026-12-31, CPU only): boundary test now uses (c)'s own change over the same two-block gap from step 450 on (sd 0.048, computed in make_page_data.py), all nine boundaries in a table (5 to 9 pass, 8 only just; at 1, 2, 4 (a) falls less); buffers in a table (classic and half flush, 1 or 10 shards); stragglers defined with survival rates; R1 hedged (drift as a reason given, not a finding; "not a free curriculum"); MosaicML "Shuffling" page saved in src/inputs/ (scripts stripped) with Streaming 0.13.0 partition/orig.py; canonical-node mechanism in a section 7 aside; A3 cites iterable_dataset.py 5.2.0 lines 287 to 289 and indexerror_trace.txt.

Fix list 5 (2026-12-31, CPU only): section 2's main line gives the plain boundary result; the whole test (block rule, spread 0.0483 from step 450, threshold sqrt(2) x that = 0.068, the nine-row table) is one closed aside: 5, 6 (only just), 7 and 9 pass, 8 does not. Results table shows the spread used. Megatron multi-epoch corrected (full epochs blend). Canonical-node aside: py1e, shard order shuffled first, MosaicML's resume state (dataset.py 0.13.0 saved in src/inputs/).

Fix list 6 (2026-12-31, CPU only): boundary test uses the course's 3-spread rule (spread sqrt(2) x 0.0483 = 0.068): only the boundary into bucket 9 tells (5.0 spreads), the rest cannot tell (at most 1.5); the main line explains why from model (c)'s per-bucket bits per byte. One-bucket batches of the global order counted by src/runs/one_bucket_global.py (25 of 26 are a single long document). Megatron: documents of all epochs shuffled together, windows cut, windows shuffled.

Fix list 7 (2026-12-31, CPU only): section 2's main line is the test in one sentence and the result (only bucket 9 tells); the per-bucket scores, the rises at 5 to 7 (under 3 spreads of (c)'s own change, mean -0.035) and the anneal are in the aside. Object-storage latency now sourced: AWS S3 "Performance design patterns" saved in src/inputs/. Results: pooled-spread formula and floors (whose seeds also changed the data order) in an aside; SciQ's 0.022 derived. Main line cut by 151 words.

Fix list 8 (2026-12-31, CPU only): section 7's figure is now a worked example of canonical nodes (32 samples, 4 ranges, global batch 8, on 1, 2, 4 nodes and refused on 3), computed with Streaming 0.13.0's get_partitions_orig (src/runs/s7_example.py, s7_example.json); the in-range shuffle is illustrative. Window shuffle of the same stream measured (src/runs/window_shuffle.py: 9.64 buckets per batch against 9.60 for documents). Boundary aside no longer blames the anneal (shared by (c)).

## Fix list 9 (2026-12-31)
- E1: section 2's broken opening restored. W1: figure panel 1 title says the shard order is shuffled first and the in-range shuffle is illustrative. W2: "fed from up to 10 shards, here 8".
- S2: the noise is (c)'s own change between blocks two apart (block holding the boundary skipped), sd 0.0483 from step 450 on, x sqrt(2) = 0.068, assuming (a) is as noisy as (c); a boundary drop can be easier text; training loss at the boundary is not the held-out bucket 9 score.
- S7: interleaving and node assignment spelt out (checked against get_partitions_orig: 2 nodes read ranges 0+2 and 1+3; 8 nodes split each range in two).
- R: two yardsticks ((a) its own pooled spread, (b) and (c) the floor); floors measure retraining on the same questions; "free curriculum" defined.
- S6: main line names the setting: IndexError with the default buffer and 2 or 4 workers; 1,360 lost with a one-shard buffer and 2 workers.
- Small: run (c)'s order = the course loader's document permutation; MosaicML shuffle blocks defined; Parquet row-group read (datasets 5.2.0 arrow_writer.py lines 104 to 109); Megatron's batch sampler; accuracies now printed to 4 decimals (ARC-Easy 0.3077 vs 0.3013, 1.5 spreads, consistent); mixture weights in a stream (interleave_datasets, iterable_dataset.py 5.2.0 lines 1239 to 1297, 5623 on).
- Main line 6,059 words (unchanged), checks all pass.

## Fix list 10 (2026-12-31)
- Section 2 (lead decision): main line gives only the comparison and verdict; the block mechanics, the sd over all 87 two-block changes of (c) from step 450 on (new key n_wob), sqrt(2), nats against bits per byte, and the anneal (defined) are in the closed aside. "Drift" replaced by a plain sentence.
- Section 7: walk through the figure; s7_example.py now also runs 8 physical nodes (each range split between two nodes, alternate positions: node 0 positions 0,2,4,6, node 4 1,3,5,7); figure row and panel 4 added; why canonical nodes (MosaicML docs: a global shuffle is the least download-efficient).
- E1: Megatron precomputes a blending index (no claim about the C++ rule). W1: Parquet with the arrow_writer.py quote, no size. W2: "sharding"/"shard" clause restored.
- 9.60 (documents) against 9.64 (windows) labelled everywhere. Each worker feeds from its own shards (iterable_dataset.py 5.2.0 docstring lines 3980 to 3983). 0.034 = 3 x 0.0114. "Free curriculum" replaced. Section 6 table caption explains same-place 0 or 1. Opening caption split.
- Main line 6,037 words; all checks pass.

## Fix list 11 (2026-12-31)
- Section 2 verdict in the expert's cautious wording (possibly easier text; bucket 3 left no clear mark; loss fell); (b) named; "spreads" = units of 0.068 in the aside.
- Section 7 as five numbered steps. Dealing rule from orig.py lines 134 to 138: the global order is the ranges' columns read in turn (transpose, flatten), and node p takes every P-th sample from p (reshape(-1, P), transpose), so on 2 nodes node 0 always gets ranges 0 and 2. Why ranges: MosaicML page ("least download-efficient"; "reduce inter-node shard downloads").
- Megatron blending index: src/inputs/megatron_core_0.21.0_blended_dataset.py lines 162 to 185 (dataset_index, dataset_sample_index from helpers.build_blending_indices).
- Results: anneal reconciled (held-out bucket 9 gain against section 2's same-step training-loss drop); curriculum: sorted ends on the easiest text; (a)'s second seed: its one-seed gap to (c) was under 3 spreads and (a) against (c) is the main comparison (README run notes).
- Section 4: "most outputs leave within a few B reads"; half flush 0.5^(2,413/500) = 3.5% (fix list 12: printed with brackets, one decimal). Section 6: read from the shards against handed to training; arithmetic in the caption. Megatron multi-epoch blending moved to the "At scale" aside.
- Main line 6,095 words (limit 6,097); all checks pass.

## Fix list 12 (2026-12-31)
- Section 2: spread named inline (0.068 nats, (c)'s chance change over the same steps); held-out bpb pairs inline (bucket 8 1.195 to 9 1.034; bucket 2 1.291 to 3 1.200; new key c_b2); hypotheses named.
- Stragglers printed as 0.5^(2,413/500), 3.5% (classic 8.9%; one decimal now).
- Trade: Hugging Face stream loses its buffer; MosaicML Streaming resumes from its saved global sample count (dataset.py state_dict lines 808 to 814).
- Results: per-bucket paragraph now before "So does the order not matter?". Step 5 in positions; 3 nodes: the code's check and its message (orig.py lines 49 to 58). Parquet: stored rows are documents. Run-notes line above updated to the current results.
- Main line 6,135 words (cap 6,135); all checks pass.

## Fix list 13 (2026-12-31)
- Structural (lead decision): section 2 teaches the concept only (biased gradient, the three orders, a pointer to the tests) and is now full width. The boundary test ("At the switches"), its closed aside, the final-loss aside and the training-loss figure moved into "What each order cost sparrow", after the per-bucket scores; the loss figure sits under the bucket figure in that section's card. Pre-move copies of parts b and c: ~/kb_data/data/l19/work/20_read_*_pre_v13.html.
- Noise wording: 0.068 = (c)'s chance change between blocks two apart (0.0483) x sqrt(2).
- Section 7: ranges defined (contiguous stretches), batch of 8 in step 4, shuffle_block_size in step 3, the library's "may lead to" kept.
- Results: which noise decides which verdict; floors moved into the spread aside. Trade: MosaicML resumes from one count because its order is fixed by seed, epoch and C. Section 4 and 6 small items.
- Main line 6,130 words (limit 6,135); all checks pass.

## Fix list 14 (2026-12-31)
- Structural (lead decision): "What each order cost sparrow" main line = intro, the table (new "floor" column) and four numbered verdicts (C4 and three tests; SciQ; at the switches, seed 0 of (a) against (c); why large runs shuffle). Moved intact into closed asides: how verdicts are judged plus the numbers (old runs_reading), per quality bucket with the anneal confound, the switch mechanics (prepended to the boundary-test aside). "above" -> "worse (higher)". Pre-change copies: ~/kb_data/data/l19/work/20_read_c_pre_v14.html, prose_pre_v14.json.
- Section 7: MosaicML's five steps are their own numbered list after the two conditions; step 5 has the 2-node line (s7_example.json P2: node 0 step 1 samples 0, 20, 2, 21).
- Section 3: document permutation laid end to end, cut into 1,024-token windows (train_l19.py stream, orders.py docstring); long documents fill neighbouring windows. Check yourself: 32,768 tokens = about 40 documents of 829 tokens. Section 4: buffer runs were one stream in one process (orders.py iterates the IterableDataset directly).
- Main line 5,891 words; all checks pass.

## Fix list 15 (2026-12-31)
- Results verdicts: "easier text" defined (model (c) held-out bucket 8 1.195, bucket 9 1.034, the largest step of the ten); training loss falls with easier text by itself; 5.0 spreads of 0.068 inline; new verdict "On held-out text" (bucket 9 better by 0.038, 3.3 spreads, anneal may also explain; bucket 0 cannot tell, 2.6). Bucket 3 note left only in the boundary aside; duplicated "seed spread decides" sentence removed from the judging aside.
- Section 3: 9.64 against chance 10 x (1 - 0.9^32) = 9.66 (new key bpb_expect_32). The world loader's docstring gives no reason for permuting documents, so the page says only that it does.
- Section 7: P = physical nodes (machines; a node's GPUs split its part); sample ids dropped from step 5 (they stay in the figure).
- Main line 5,970 words (limit 5,971); all checks pass.

## Fix list 16, final polish (2026-12-31)
- Duplicate "seed spread decides" sentence removed from the judging aside; switch verdict carries the measure in one clause, nats against bits per byte, the expert's "so the drop is possibly the easier text"; SciQ verdict names the 0.022.
- Section 3: chance 9.66 and the documents-against-windows reason in separate sentences. Section 4: feeding from 10 shards has its own two-step list (datasets 5.2.0 InterleavedShardsExamplesIterable, lines 1943 to 1960: the worker's shards split into up to 10 sources, cycled). Section 7: two conditions, MosaicML's divisibility named as a third. Trade: MosaicML resumes exactly because it has no buffer, its seeded order is fixed by seed, epoch and C. Summary table "as written: shard and offset" checked, unchanged.
- Header: 26 min, plus 14 in closed asides; Advanced 22 min. Main line 6,019 words; all checks pass.

## Before publishing (2026-12-31)
- Trade: the double colon fixed (expert v17). Links to lesson 18 use its current live title "Storage and loading at scale: formats, shards, streaming" until it republishes; the three places are listed in ~/kb_data/data/review_work/l19/l18_title_links.txt. terms.json: "streaming" use skips that title. Old units: two link texts updated to current titles (Files and the page cache; Mixing sources: weights, repetition and epochs). check_stale --in: 0 findings.
