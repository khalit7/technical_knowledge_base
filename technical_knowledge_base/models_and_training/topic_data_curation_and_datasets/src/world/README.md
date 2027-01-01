# The running world of the Data curation course

Every lesson of the course works on this one world: a slice of one Common Crawl crawl, a first curation pipeline written as plain Python stages, a small model trained on what each recipe keeps, and one evaluation. Lessons quote its numbers from `numbers.json` and draw it with `world_draw.js`; they never invent a number.

This folder holds only small files (code, numbers, drawing code, under 2 MB). The data, runs and logs live in `~/kb_data/data/world/` (`$DC_WORLD`), never in the repo.

## The world in one paragraph

The pool is 200 WARC files of the crawl **CC-MAIN-2024-30**: the first 200 of the 353 WARCs whose pages FineWeb v1.4.0 keeps in its file `data/CC-MAIN-2024-30/000_00000.parquet`, in that file's order. Each page is stored twice: as Common Crawl's own WET text (`pool/wet`) and as our trafilatura extraction of the WARC's HTML (`pool/warc`). The **first pipeline** runs seven stages on trafilatura's text (URL filter, extraction, language ID, rule filters, exact dedup, MinHash dedup, quality top 10%). The small model, **sparrow**, is trained for 160M tokens on each **recipe** (what a pipeline keeps), and is scored by bits per byte on three clean reference sets and by seven multiple-choice tests, of which four pass the selection rules.

## Names (used the same way in every lesson)

| Name on a page | What it is | Folder name | Colour |
|---|---|---|---|
| the pool | the 200 WARCs' pages, nothing removed | `pool/` | |
| raw pool | 6% random sample of the pool's trafilatura pages, any language, no filter (seed 0) | `raw` | `--c4` |
| first pipeline | all seven stages on trafilatura's text | `first` | `--c1` |
| first pipeline without quality | stages 1 to 6 | `first_noqual` | `--c5` |
| FineWeb rows | FineWeb v1.4.0's own rows from the same 200 WARCs | `fineweb` | `--c6` |
| first pipeline on WET text | the same stages on Common Crawl's WET text instead of trafilatura | `first_wet` | `--mute` |
| first pipeline on WET, quality top 10% | all seven stages on WET text | `first_wet_q` | `--mute` |
| raw pool on WET text | 6% random sample of the pool's WET pages, no filter | `raw_wet` | `--mute` |
| raw pool, English only | the raw pool's pages (same seed-0 draw) kept where the first pipeline's language stage keeps a page (lid.176, English above 0.65), no other filter: 119,376 pages, 74.2M tokens (2.16 epochs at 160M); runs `raw_en_s0..s2` (2027-01-01, lesson 0; built by `src/lesson0/l0_raw_en.py`, which also checks WARC 0: 1,171 of 1,171 same decisions as the pipeline's language stage) | `raw_en` | `--mute` |
| random pages, size of first pipeline | a random sample of the first pipeline's pages before the quality stage, as many tokens as the first pipeline (the quality filter's control) | `first_r` | `--mute` |
| random WET pages, size of WET top 10% | the same control on WET text | `first_wet_r` | `--mute` |
| sparrow | the small model | | |
| the labeller | Qwen2.5-7B-Instruct, local, for grading and rewriting | | |

Write the names in words ("the raw pool", "FineWeb rows"); never as letters or symbols. Kept is always `--good`, removed is always `--bad`, and each is also marked with a word or a sign (kept, removed, a check or a cross), never by colour alone.

## Main measure (decided with the coordinator, 2026-12-28)

Every later lesson treats **bits per byte on C4, 100 domains** plus **the four kept tests' probability of the right answer** as its main measure. Wikipedia and FineWeb-Edu bits per byte are contrasts, biased by construction: Wikipedia rewards encyclopedic text and FineWeb-Edu rewards exactly what an educational-quality filter keeps. Report every reference set separately, never one average.

- **C4, 100 domains**: a rebuilt stand-in for Paloma's C4-100-domains (Paloma is gated on Hugging Face and this account has no access; Khalid could request it). From `allenai/c4` validation files 0 to 3 (182,304 documents seen), the 100 most frequent domains, up to 30 documents each, 2,573 rows, of which 1,295 are kept by the cut to about 3.5 MB (ODC-BY 1.0).
- **Wikipedia**: `wikimedia/wikipedia` 20231101.en, 3,000 rows read, 823 kept by the size cut (CC-BY-SA-3.0 and GFDL).
- **FineWeb-Edu, another crawl**: FineWeb-Edu rows from CC-MAIN-2024-10, a different crawl from the pool, 6,000 rows read, 655 kept by the size cut (ODC-By 1.0).

Each set is about 3.5 MB of text, with every document removed whose normalised URL is in the pool or whose text hash equals any pool text (WET, trafilatura, and every recipe's edited text): 0 overlaps were found, checked against the complete pool. Revisions are in `numbers.json` (`sources`).

## The tests

Seven tests are scored by log-likelihood (lm-eval-harness formats): HellaSwag, ARC-Easy, PIQA, SciQ, LAMBADA, Winogrande, COPA. For each we record accuracy (`_acc`, argmax of per-character log-likelihood), the normalised probability of the right answer among the choices (`_pc`), and the per-character probability of the right answer (`_cp`, DataDecide style).

A test is kept when its accuracy passes FineWeb2's three rules on the three-seed noise runs: monotonicity (mean Spearman rho over the 8 evaluations of a run at least 0.5), signal to noise (mean over evaluations of mean over seeds divided by the seed spread, at least 20) and non-randomness (final score minus chance at least 3 seed spreads). **Kept: HellaSwag, ARC-Easy, PIQA, SciQ.** Dropped: LAMBADA (signal to noise 8.5: too few correct completions at this size), Winogrande and COPA (accuracy does not rise with training and stays within 3 spreads of chance). Their probabilities of the right answer still rise, so `numbers.json` keeps them, but lessons do not use them.

## sparrow

A decoder in nanoGPT's training loop with the "modern" block of the knowledge base's tiny_gpt (RMSNorm, rotary positions, SwiGLU, tied embeddings, no biases): 10 layers, width 640, 10 heads, context 1,024, vocabulary 16,384, **60,060,800 weights** (49.6M without the embedding). AdamW (lr 2e-3, betas 0.9 and 0.95, weight decay 0.1), warmup over the first 2% of steps, cosine to a tenth, batch 32 by 1,024 tokens, bf16, `torch.compile`. **160M tokens = 4,882 steps.** Deterministic: two runs with the same seeds gave bit-identical losses and evaluations (`torch.use_deterministic_algorithms` plus `CUBLAS_WORKSPACE_CONFIG=:4096:8`). `--seed` sets the weights, `--data-seed` the order of documents.

The tokenizer is byte-level BPE with 16,384 entries, trained once (45 s) on 70,178 English WET pages (422.6M characters) from 24 WARCs of the pool; `tokenizer.json` (1.13 MB) is kept here so every run uses the same one. On lesson 1's sample of the pool (its `l1_tokens.py`), sparrow's tokenizer gives 3.38 bytes per token on trafilatura's text, 2.96 on WET text and 3.89 on the C4 reference set.

## Files

| File | What it does |
|---|---|
| `world.py` | paths (`$DC_WORLD`), doc ids, the kept and removed id lists |
| `pipeline/*.py` | the stages: `url_filter`, `extract`, `language`, `rules`, `exact_dedup`, `minhash`, `quality`; `run_per_warc.py` runs stages 1 to 4 on one WARC, `run_global.py` runs 5 to 7 on all |
| `recipes.py` | writes a recipe's tokens (`tok/<recipe>.bin`) |
| `tokenizer.py`, `tokens.py` | the tokenizer; token files and the seeded document stream |
| `sparrow.py`, `train.py` | the model and one training run (`runs/<name>/result.json`) |
| `eval.py` | bits per byte per reference set and the seven tests |
| `make_refs.py` | the reference sets with pool overlaps removed |
| `labeller.py` | the labeller's prompts and its speed measurement |
| `analyse.py` | seed noise, the selection rules, the signal table (`meta/analysis.json`) |
| `examples.py` | the example pages shown in lessons, personal data masked |
| `build_numbers.py` | writes `numbers.json` and `world_data.js` from the outputs |
| `check_world.py` | recomputes the cheap numbers (counts, hashes, a rerun of WARC 0's stages; `--gpu`: a short evaluation of a saved checkpoint) |
| `world_draw.js`, `world_data.js` | the shared drawings and their data |
| `demo.html`, `check_draw.mjs` | every drawing at 390 to 1400 px in light and dark, and its check |

Each stage writes `ids/<recipe>/<stage>.kept.parquet` and `.removed.parquet` (doc id and reason), so a lesson can show any page's fate. A doc id is `WARC index * 100000 + n`, where n is the page's place in the WET file (trafilatura pages missing from the WET file get `+ 50000 + k`).

## How a lesson includes the world

```html
<script src="../src/world/world_data.js"></script>   <!-- or copy both files into the page's build -->
<script src="../src/world/world_draw.js"></script>
<div id="f1"></div>
<script>DCW.draw(document.getElementById('f1'), 'funnel', {at: 3, upto: 3});</script>
```

Kinds: `funnel` (`recipe`, `at`, `upto`, `reasons`), `doc` (`name`: `extraction` or `c4_lines`), `metric` (`metric`, `recipes`, `chance`), `curve` (`y`: `loss` or a metric, `recipes`, `seed`: a number or `all`). Call `DCW.draw` again on resize. The page must define the colour variables of the template (`--good`, `--bad`, `--c1` to `--c6`, `--mute`, `--ink`, `--line`, `--card`), as every page does. `DCW.data` is the data object, for numbers in the text.

## Canonical numbers

`numbers.json` is canonical; quote from it, not from here. Final state, 2026-12-31 (all 200 WARCs extracted; every run below finished; `check_world.py` and `check_world.py --gpu` report 0 differences). Means over seeds; "sd" is a difference divided by the seed spread of FineWeb rows (`analysis.noise`).

- **Pool**: 200 WARCs, 5,560,312 HTML pages and 5,503,417 WET pages. FineWeb rows of the same 200 WARCs: 573,449, every one matched to one of our pages (lesson 1); 474.9M sparrow tokens (0.34 epoch at 160M).
- **First pipeline** (trafilatura's text): 5,509,471 after the URL filter, 5,263,137 with extracted text, 1,969,636 English, 722,651 after the rules, 675,505 after exact dedup, 648,142 after MinHash (522.8M tokens), 64,814 after the quality top 10% (67.6M tokens, 2.37 epochs at 160M). Of FineWeb's 573,449 rows, our per-page stages keep 571,684 (removed: rules 1,389, extraction 334, language 42); 570,073 survive both dedup stages and 60,011 the quality cut.
- **On WET text**: 5,453,824 after the URL filter, 1,818,214 English, 235,787 after the rules, 226,419 after exact dedup, 208,398 after MinHash (294.0M tokens), 20,840 after the quality top 10% (53.6M tokens).
- **The raw pool**: 318,755 pages, 441.4M tokens (0.36 epoch).
- **Seed noise** (FineWeb rows, 3 seeds, sd of the final value): bits per byte C4 0.0114, Wikipedia 0.0139, FineWeb-Edu 0.0102; probability of the right answer HellaSwag 0.0001, ARC-Easy 0.0012, PIQA 0.0001, SciQ 0.0005.

| Recipe (seeds) | C4 bits per byte | Wikipedia | FineWeb-Edu | HellaSwag | ARC-Easy | PIQA | SciQ |
|---|---|---|---|---|---|---|---|
| raw pool (3) | 2.147 | 2.400 | 1.947 | 0.2510 | 0.2540 | 0.5001 | 0.2418 |
| first pipeline (3) | 1.454 | 1.625 | 1.179 | 0.2530 | 0.2614 | 0.5009 | 0.3344 |
| first pipeline without quality (2) | 1.393 | 1.541 | 1.184 | 0.2529 | 0.2581 | 0.5014 | 0.3352 |
| random pages, size of first pipeline (2) | 1.397 | 1.542 | 1.189 | 0.2531 | 0.2581 | 0.5012 | 0.3345 |
| FineWeb rows (3) | 1.392 | 1.541 | 1.186 | 0.2527 | 0.2570 | 0.5016 | 0.3299 |
| first pipeline on WET text (2) | 1.438 | 1.567 | 1.237 | 0.2528 | 0.2569 | 0.5010 | 0.3374 |

The four test columns are the probability of the right answer (`_pc`); chance is 0.25 for HellaSwag, ARC-Easy and SciQ and 0.5 for PIQA, so every value sits just above chance: say so beside any of them.

- **Signal**: the first pipeline against the raw pool is 0.693 bits per byte lower on C4 (61 sd); every kept test's probability rises, with seed ranges apart on all but PIQA (10 sd, but the ranges overlap).
- **The quality filter against random pages of the same size** (trafilatura's text, 67.6M tokens each, 2.37 epochs): the quality top 10% is worse on C4 (1.454 against 1.397, 5.0 sd) and Wikipedia (5.9 sd), better on FineWeb-Edu by 0.010 (1.0 sd), and on ARC-Easy accuracy (0.022 higher, 5.4 sd). The same pattern as on WET text (C4 1.530 against 1.439, 8.0 sd). At this size the DCLM classifier picks a narrow question-and-answer style; this is a finding, not a bug.
- **The first pipeline against FineWeb rows**: 0.062 higher on C4 (5.4 sd), from 7 times fewer tokens (67.6M against 474.9M) read 2.37 times; without the quality stage the two are level on C4 (1.393 against 1.392).

## Run times and disk

- One sparrow run (160M tokens, 8 evaluations): 634 to 640 s of training (median 637 over 21 runs), 642 to 649 s in all, one lock hold of about 650 s on card 1. A full evaluation alone takes a few seconds.
- Tokenizer: 45 s. Extraction with trafilatura: about 26 ms a page on one core (about 10 minutes a WARC); resiliparse is 30 times faster but is used only to decode.
- Global stages on 5.5M WET pages: exact dedup 12 s, MinHash 36 s, quality 44 s (after the per-WARC stages). On trafilatura's text (722,651 pages after the rules, 4 processes): exact dedup 26 s, MinHash 58 s, quality 84 s.
- The labeller (Qwen2.5-7B-Instruct, vLLM 0.35.0, card 1): load 28 s; grading about 74,000 pages an hour (26 tokens written a page); rewriting about 13.9M tokens written an hour (pages cut to 1,500 tokens; one batch on a shared machine, so rough).
- Disk at rest: 43 GB under `$DC_WORLD` with the pool complete (23 GB `pool/`, 6 GB venv, 3.7 GB tokens, 2.5 GB models, 2.5 GB `cc/` with the three WARCs kept whole, 2.3 GB curated rows, 1.5 GB `texts/`, 1.3 GB `ids/`). This folder: 1.5 MB (`tokenizer.json` is 1.13 MB).

## Surprises worth teaching

- **WET text loses most good pages.** On WARC 0, the same rule filters keep 883 pages of WET text but 2,713 pages of trafilatura's text; of FineWeb's 2,425 rows for that WARC, our trafilatura pipeline keeps 2,417 before dedup, while only 545 survive on WET text. WET keeps menus, buttons and cookie notices, and the line-level rules then judge the whole page by that boilerplate.
- **A MinHash bug that looks fine.** Our first MinHash drew its hash multipliers below 2^31 and did not cut the hash to its last 32 bits (most likely the pair that broke it: the 112 hash orders were then far from independent), and it removed twice as many pages (2,184 against 971 on 20 WARCs; with only the 32-bit cut added, 973). A reconstruction (lesson 6's review, 2026-12-28) gives a mean estimated similarity of 0.79 against a true Jaccard of 0.34 for the pairs the old code removed, and 0.71 against 0.71 for the fixed code; the earlier note's 0.88 against 0.51 and 0.77 against 0.73 could not be reproduced (the old code is not kept). Against datatrove itself on the same 22,879 pages: 980 removed by datatrove, 971 by ours, 805 by both (different hash functions and word splitting, so borderline pairs differ).
- **Same seed, different run.** Two runs with the same seeds differed from the first step until `torch.use_deterministic_algorithms(True)` and `CUBLAS_WORKSPACE_CONFIG=:4096:8` were set; after that they are bit-identical, and the cost was small.
- **Our rule filters agree with datatrove's to the page.** On WARC 0, every one of 20,423 WET pages and 19,694 of 19,697 trafilatura pages ended at the same stage as in datatrove 0.11.0 (the 3 others have empty extracted text and were never given to datatrove).
- **Small models see some tests as noise.** At 60M weights and 160M tokens, Winogrande and COPA accuracies do not rise with training, and LAMBADA's is too noisy; their probabilities of the right answer still rise.
- **vLLM on this machine** needed the venv's CUDA 13 toolkit (`CUDA_HOME`) and the Triton attention backend (`attention_backend="TRITON_ATTN"`): the bundled flash attention failed with an unsupported PTX version.
