# From documents to tokens on disk: formats, shards, packing (lesson 18): source

## Rebuilt as lesson 18 (2026-12-28)
Rebuilt in place from "Storage and loading at scale: formats, shards, streaming" as lesson 18 of the data curation course. `bash src/build.sh` writes `../index.html`: it runs `lesson/make_l18.py` (facts and `parts/40_js_l18_0data.js` from `data/l18.json`), then `recompute.py` (the older page's data), joins the parts in name order and fills `@@fact@@` and `{{title|n:id}}` links; it fails on an unfilled fact, an unexpanded link or an em-dash.

- **Reading** (new): `10_header.html`, `20_read_a.html` (opening) to `20_read_i.html` (sections 1 to 8: JSONL and compression, Parquet, Arrow and memory mapping, shard formats, token file and id width, Megatron's index arrays with the older stepper moved in, packing with a stepper over twelve real documents, document mask), `20_read_j.html` (what sparrow measured), `20_read_k.html` (the dispute: Llama 3 against Zhao et al.), `20_read_z.html` (checklist, Summary for later, what is open). Figures: `41_js_l18_figs.js`. CSS: `03_l18_css.html` (lesson 5's, renamed).
- **Advanced**: `30_tab_adv_a.html` (A1 head) and `30_tab_adv_b` to `_f` (the older page's sections 0 to 6 and 12, unchanged; section 5's stepper moved to the Reading tab, a note left at `sl-meg-moved`), `30_tab_adv_f2.html` (a static copy of the topic root's Tool map section "Storage and loading", written by `lesson/root_copy.py` from `data/root_storage.json`; the root is not edited), `30_tab_adv_g.html` (A2 head), `_h` to `_k`, `30_tab_adv_m.html` (A3: the experiment per seed, the timing bench, Best-Fit Decreasing, the mask test, pinned lines), `30_tab_adv_z.html`.
- **Lesson 19's units, alive and unchanged in Advanced A2** until "Feeding the trainer at scale: shuffling, streaming, resuming" takes them: `sl-s8` (sharding, `30_tab_adv_h`), `sl-s9` (shuffling) and `sl-s10` (streaming) (`_i`), `sl-s11` (data loaders) and `sl-s12` (checkpointing and resuming) (`_j`), `sl-s15` (design questions, `_k`). Their figures (`stg-shard`, `stg-buf`, the shuffle visualiser, the resume panel, the throughput calculator) stay with them.
- **Scripts** (`lesson/`, run with the world's venv, `DC_WORLD` pointing at a shadow world whose `runs/` is this lesson's): `formats_l18.py` (sizes and timings of the first 2,000 and 20,000 FineWeb rows in each form, FineWeb's own footer, the Qwen3 16-bit trap), `zstd_levels.py`, `pack.py` (the four packings), `pack_stats.py`, `twelve.py` (the twelve documents of the stepper and the run's cut documents), `docmask.py` and `test_docmask.py` (the document mask and its CPU test), `train_l18.py` (a copy of the world's `train.py` with `--pack`), `gpu_queue.sh` (the GPU queue under the gpu1 lock), `collect.py` (writes `data/l18.json`), `make_l18.py`, `root_copy.py`.
- **Times**: before, Reading 34 min plus 5 in closed boxes (the older page, audited 2026-12-28); after (audit_pages.mjs, 2027-01-01, fix list 5 applied): Reading 6,003 words, 26.1 min, plus 3,020 words (13 min) in closed asides; Advanced 8,831 words, 38.4 min; other tabs 5.9 min.
- **Ledger**: `ledger.json`, 352 units: core 262, depth 29, fat 59, owned 2; `ledger.py check`: 0 problems. Units 1 and 2 (the old header) relabelled fat; keys of 4, 102, 104, 106 and 316 follow the moved text; unit 238 (random offsets: fine for a toy) restored in section 6.
- **Terms**: `terms.json`, 48 terms; `term_order.py`: 0 problems.

## The older page (2026-10-24 to 2026-12-28)

Child page 9 of Topic: data-curation-and-datasets (prefix `sl`). `sh src/build.sh` writes `../index.html`.

## Layout (rebuilt 2026-10-24 to the teaching contract)
- `parts/`: `01_head.html` (shared CSS from the parent), `02_css.html` (this page's CSS, plus the top-of-page and depth-block styles), `02_split.html` (the split layout, skill template, 2026-11-09), `10_header.html`
  (tabs: Reading, Format comparer, Further reading), Reading `20_read_a.html` (the idea in one screen, sections 1 and 2) to `20_read_g.html` (section 13, closed
  design questions, closes the tab), `30_tab_fmt.html` (Format comparer), `39_tab_more.html` (Further reading); JS `21_js_rd_common.js` (the skill template:
  autoplays on view since 2026-11-09), `22_js_data.js` (generated), `23_js_sl_rd.js` (tables, predicts, FineWeb footer), `24_js_sl_meg.js` (Megatron and nanoGPT stepper),
  `25_js_sl_vis.js` (tar and MDS layout, prefetch before/after), `25_js_s3.js` (3D renderer v2, skill template), `26_js_sc_kit.js` (shared scene pieces), scenes `27_js_sc_hero.js` (Fig. 1), `28_js_sc_pq.js` (Fig. 3), `29_js_sc_pack.js` (Fig. 6), `34_js_sc_shard.js` (Fig. 7), `36_js_sc_buf.js` (Fig. 8), `31_js_sl_fmt.js` (Format comparer, drawn when its tab opens),
  `33_js_sl_pack.js` (packing, section 6), `35_js_sl_shuf.js` (shuffle visualiser, section 8, and resume panel, section 11), `37_js_sl_calc.js`
  (throughput calculator, section 12), `99_js_tabs.js` (the skill template, storage key `sl-tab`).
- `recompute.py`: builds `data/sl_data.json` from `data/raw/` and asserts the numbers the prose quotes (and that the prefetch model lands within 1.3% of both measured S3 totals).
- `data/raw/`: the run outputs (small, per-document arrays dropped by `scripts/collect_raw.py`), plus `prefetch_storage_lab.json`, copied unchanged on 2026-10-24 from the Storage and data movement page's data (its Storage lab's prefetch run; provenance inside the file).
- `scripts/`: every measurement, run outside the repo with a page venv (pyarrow 26.0.0, zstandard 0.25.0, tokenizers 0.22.2, webdataset 1.0.2,
  mosaicml-streaming 0.13.0, pylance 13.0.0, torch 2.14.1 CPU, torchdata 0.11.0, datasets 5.0.1), `nice -n 15`, 4 threads:
  - `formats.py <parquet> <N> <qwen3 tokenizer.json> <gpt2 tokenizer.json> <workdir> <out> [--time]`: sizes of 30 variants (reproduces the root Tool map's 7 sizes byte for byte, asserted), Megatron .bin/.idx written to the source layout, rough read and random-access timings.
  - `tok_lens.py`: Qwen3 lengths of 50,000 documents and rough tokenizer throughput.
  - `packing.py`: pad, truncate, concatenate, best-fit decreasing at L = 1,024 to 8,192 (2,000 and 50,000 documents).
  - `shuffle.py`: 11 Nemotron-CC partitions as shards, read back by datasets streaming shuffles, a 4-worker DataLoader, MosaicML Streaming's shuffle functions and a global permutation.
  - `resume.py`: stop-and-resume with naive restarts, a Megatron-style index, torchdata StatefulDataLoader, datasets `state_dict()` and MosaicML Streaming; the IterableDataset worker trap.
  - `loader_speed.py`: rough memmap and DataLoader throughput.
  - `megatron_demo.py`: Megatron's three indices on 12 real documents (port of gpt_dataset.py and helpers.cpp at 80781ab), nanoGPT random offsets, the uint16 wrap.
  - `collect_raw.py`: copies outputs into `data/raw/`.
- `check_page.mjs`: from the repo root, `node .../storage_and_loading/src/check_page.mjs`: clicks every control at 390 dark and 920 light (reduced motion), checks the Megatron stepper does not move by itself under reduced motion, embedded data, JS-against-Python for packing and shuffle metrics, and 38 prose numbers; saves element screenshots to `../.shots/`.
- `check_stages.mjs` (2026-11-09): `node .../storage_and_loading/src/check_stages.mjs [shot dir] [--all]`: at 1400 light, 920 light and 390 dark the five stages and the Megatron stepper (both modes) play when scrolled into view, reach their last step with one list item per step, stop redrawing off screen and never move under reduced motion; splits are two columns at 1400 only; the widgets have no play control; every number in the step lists is recomputed from `window.SL` and the scenes' `window.SLSC`.
- `ledger.json`: the knowledge ledger (`python3 html_utils/ledger.py check <page>`).
- `viz_ideas.md`.

Input data: the topic's running example (FineWeb CC-MAIN-2024-30 random 50k sample, first 2,000 and 50,000 rows; Nemotron-CC head samples), Qwen3-0.6B and GPT-2 tokenizers; the FineWeb `000_00000.parquet` footer read by HTTP range (revision 9bb295dd).

Shape: the child-page method, rebuilt to the teaching contract. No GPU runs: everything here is CPU work; the rebuild made no new runs.

## The 2026-10-24 rebuild: what changed and why
- **Top of page**: the core idea in one sentence (keep documents and tokens; make the order a pure function of seed and samples consumed), a new hero figure
  (bytes per token of every stored form to scale, then the computed order and the checkpoint loop), "You need", eight new terms. The old six-ideas
  table and the label legend moved into a closed reference block.
- **Labs moved inline** beside the claims they prove: the Packing lab into section 6 (placement stepper, attention per window, the 2,000-document table,
  length histogram; the 50,000-document table closed), Shuffle and resume into sections 8 (visualiser) and 11 (resume panel), the Throughput calculator
  into section 12. Only the Format comparer stays a tab: it spans sections 2 to 5 and every format at once.
- **New visuals** for mechanisms that had none: one tar member to scale against an MDS shard and its index (section 4); index-based against shard-based
  sharding over 2 ranks x 4 workers (section 7); prefetch before/after (section 10), absorbed from Storage and data movement's closed block ("keeps the next
  shards in flight") with its measured data, plus a one-parameter model of a slower store, labelled illustrative, that lands near the measured totals.
- **Merged**: "Tokenizing at scale" into section 5 (sections renumbered 1 to 13). **Linked instead of taught**: S3 request rates and Llama 3's Tectonic numbers
  (owned by Storage and data movement), profiler traces of a data-bound step (Making training fast), Megatron blending (Data mixing).
- **New fact, checked in the library**: `split_dataset_by_node` assigns whole shards only when `num_shards` is a multiple of the world size, otherwise
  every node reads everything and keeps one example in world_size (datasets 5.0.1, `distributed.py` lines 21-23).
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates; the packing, Megatron and shuffle steppers wait for the reader
  (checked under normal and reduced motion). Shuffle starts on its final, static frame.
- **Deleted as fat**: wind-ups, "The problem." lead-ins, the common-mistakes list (each mistake restated a section that now shows it; the two with new
  advice, accept-and-log for buffer loss and "fine for a toy" for random offsets, moved into their sections), interview answers that restated the core
  (three design questions kept, closed, in section 13), pointers to removed tabs.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `audit_pages.mjs`) | 6,803 words, 29.6 min | 6,616 words, 28.8 min |
| Reading, closed details | 880 words, 3.8 min | 1,110 words, 4.8 min |
| Other tabs, core | Format comparer 2.9, Packing lab 2.1, Shuffle and resume 2.1, Throughput calculator 1.3 (8.4 min) | Format comparer 2.9 min |
| Core of the subject (Reading plus lab tabs, without Further reading) | 38.0 min | 31.7 min |
| Visuals drawn in Reading | 2 | 13 |

Why about 29 minutes of core is right: the page teaches twelve distinct mechanisms (two lives, compression, columnar files, shard formats, token
files and their indices, packing and masks, sharding, shuffling, streaming, loaders and prefetch, resumption, the cost model), each with measured
numbers from the running example and a figure; Reading absorbed the three lab tabs' explanations (about 1,300 words) and still shrank. About a fifth
of the core words are figure captions, table rows and predict reveals written by script. What could not be cut without losing a ledger unit is the
per-section evidence (library versions, file and line, measured counts); provenance tables, the packing evidence in detail, the 50,000-document
table and design rehearsal are closed.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
346 units: core 258, depth 29, owned 2 (S3 request rates and Llama 3's Tectonic, at Storage and data movement), fat 57. 333 were drafted from the old page by
`ledger.py init`; 13 were added by hand: 8 for script-rendered tables and visuals, 1 absorbed (prefetch), 4 new (core idea and hero, the
split_dataset_by_node rule, the tar-member figure, the sharding diagram). Fat units carry a `note` saying why.

## Topic close (2026-10-24)
The root was rebuilt as a map; this page's Further reading now quotes the root as "31 min, plus 7" and siblings as their headers, and its ledger keys that quoted old times were re-keyed. The Parquet correction now says the root gives the cause; the root card has its time.

2026-10-26 (final follow-up sweep): section 4 links Storage and file systems section 2 (small-file metadata, 56x slower cold on ext4); section 10 links its section 11 (data stalls measured by Mohan et al., VLDB 2021; page cache and readahead). Analytics keeps its one-line shard advice and this page stays the owner of shard sizing (section 7).

## 2026-10-26 ownership sweep
This page owns shard sizing (Khalid's decision): section 7 "How big" now states the few-hundred-MB rule (workers read in parallel, a job resumes from a shard); ML infra Storage and data movement links here.

## 2026-11-09: split layout, five 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` copied unchanged (storage key `sl-tab`); `build.sh` includes `02_split.html` and writes the em-dash test as bytes.
- **Five stages**, each with an `ol.sx` step list on the left and no per-step caption, all drawn from the page's own data (`data/sl_data.json`):
  - Fig. 1 `stg-hero` (5 steps) replaces the 2D hero: the four stored document forms as bytes-per-token bars (`SL.bpt`), the token file drawn from the first nine documents' real Qwen3 lengths with EOD marks, the seed and Megatron's three index arrays, four ranks (illustrative count) fed by flows, and the checkpoint holding the 640 samples consumed of the resume runs (`SL.resume`).
  - Fig. 3 `stg-pq` (5 steps, new): 12 records of FineWeb's 9 columns as a table, and the same cells as the bytes on disk, rearranged from row-major (JSONL) to column chunks in 3 row groups (Parquet), the footer, a `language_score` filter (6.84 MB of 2.15 GB, 0.32%) and the text column (94.9%), all from the FineWeb footer (`SL.fw`). The 12 records and 3 groups stand in for 971,981 rows, said on the page. The 2D FineWeb card stays, in its own split.
  - Fig. 6 `stg-pack` (6 steps, new): the twelve demo documents to scale against L = 2,048, then pad, truncate, concatenate and best fit (concatenate and best-fit layouts are `packing.py`'s recorded ones, `SL.pack.demo`), EOD marks and cuts, then the causal attention of concatenation's fourth window standing behind it (77% cross-document pairs, computed) and the mask. The packing stepper became a widget (no autoplay, no step list): strategy, L, mask and a clicked window, still checked against `packing.py` at every L.
  - Fig. 7 `stg-shard` (6 steps) replaces the 2D sharding diagram: 11 shards dealt to 2 ranks and 4 workers each (both rounds, 5 workers idle), the index-based slice of a seeded batch of 16 (illustrative order), and `split_dataset_by_node`'s read-everything fallback.
  - Fig. 8 `stg-buf` (5 steps, new): the 11 measured Nemotron-CC shards, the first three batches of 32 the real libraries emitted for three schemes (`SL.shuf.orders`), an illustrative 20-slot buffer filling and emptying, and the measured shards per batch as bars (`SL.shuf.m`). The shuffle visualiser became a widget showing the whole epoch (its 70-batch replay broke the long-replay rule).
- **2D animation with a step list**: the Megatron and nanoGPT stepper's 30 and 15 frames are grouped into 7 and 4 explained steps (`sx-meg`, `sx-nano`; the mode buttons swap the list); a stretch of samples plays its frames during its step, with a one-line live readout of the current sample. The three-indices `<ol>` became steps 2 to 4.
- **Splits**: the idea (Fig. 1); compression (bars); Parquet (Fig. 3) and the FineWeb card; shard formats (tar and MDS figure); token files (the wrapped-id table); Megatron (stepper); packing (Fig. 6), its widget with the attention card, and the evidence with the histogram; sharding (Fig. 7); shuffling (Fig. 8) and the visualiser widget; loaders (prefetch); resuming (resume panel); cost model (calculator). Full width: two lives (table), the packing and resume tables, the shuffle summary table, streaming (no visual), the worker trap code, depth questions, the Format comparer tab (a reader-driven tool) and Further reading.
- **Kept 2D**: compression bars, the FineWeb column bytes and row-group strip, the tar and MDS byte layout (bars to scale), the wrapped-id table, the length histogram (log axis), the shuffle strip and batch distances, the prefetch timeline, the resume strips, the calculator's log bars and every table: each is a number on an axis or a table. No real image: nothing physical teaches here (as SL18).
- **Ledger** (problems 0): 4 units re-keyed to reworded sentences (106, 121, 150, 346); 5 added by hand for the stages' new numbers (348 to 352). 352 units: core 264, depth 29, owned 2, fat 57.
- **Length**: Reading core 6,719 to 7,917 words (29.2 to 34.4 min), closed 1,110 unchanged (4.8 min); Format comparer and Further reading unchanged. The growth is the five stage step lists and the Megatron step list (about 1,300 words): they carry what script-drawn captions said before (invisible to the audit) and the new walk-throughs of rows against columns, packing, sharding and the shuffle buffer. Nothing knowledge-bearing was cut; the hero caption was shortened to what the steps do not say.
- **Fix list 2 (2027-01-01)**: pooled spread as lesson 2 (seeds minus 1 weights), all verdicts recomputed (padding 4.4 spreads, weak); best-fit verdict scoped (packing plus shuffled read order; script ruled out by the copy check, kernel not); section 6's stepper rebuilt on section 7's twelve documents (`lesson/megatron_l18.py`, `data/meg_l18.json`, embedded as `parts/22_js_meg.js`), counted from 1; EOT convention between sections 5 and 8 and Megatron's EOD reconciled.
- **Fix list 3 (2027-01-01)**: section 6 gets one worked lookup (run sample 1 to its token-file slices; numbers from `make_l18.py` over `data/meg_l18.json`); copy check and weak verdict defined in the main line; section 8 gets an 8-position worked example; section 10 names the tension with sparrow's (c).
- **Fix list 4 (2027-01-01)**: section 6 restructured (stream and run samples, n + 1 boundaries, one counting convention, a table of the three arrays and the lookup as a table, all from `data/meg_l18.json`); uint16 check before writing; zstd write times to 3 decimals (199 times); Zhao 0.76 to 0.88; reset positions shown redundant under the mask with rotary positions (`lesson/rope_check.py`, 7.2e-7).
- **Fix list 5, final polish (2027-01-01)**: section 6 inclusive end offset and every slice derived (`lk_derive`), arrays as a deterministic cache, nanoGPT's 1/e argument in an aside; section 3's 200 JSONL fetches explained from `formats_l18.py` (one sorted pass, JSON parsed only for the picks); clause-level fixes in sections 2, 4, 5, 8, 9, 10.
