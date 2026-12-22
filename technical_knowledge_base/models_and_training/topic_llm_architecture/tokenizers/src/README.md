Source of the interactive HTML on the Notion page "Tokenizers" (child of Topic: llm-architecture). Rebuilt 2026-10-18 from the 2026-10-03 build (floor: every section, card and tab kept).

## Rebuilt as lesson 1 (2026-12-22)
The Reading tab is now lesson 1 of the LLM architecture course (`20_read_a` to `d`, figures `31_js_l1.js`, data `22_js_l1_data.js` from `lesson1/make_l1_data.py`). The whole older Reading tab is the **Advanced tab** (`30_tab_adv_*`, div `t-adv`), sections numbered A0 to A14, every `rd-*`, `tk-*` and `stg-*` id kept, so links from other pages still open the right place. Sections below this one that say "Reading" describe the tab now called Advanced. `<title>` and the Notion title stay "Tokenizers" until the lead renames them.

| Older section (id) | Now | Lesson section that teaches the idea |
|---|---|---|
| The idea in one screen (rd-over) | A0 | -- |
| What a tokenizer does (rd-what) | A1 | 1, 3 |
| Words, characters, bytes, subwords (rd-units) | A2 | 1 |
| BPE from zero (rd-bpe) | A3 | 2, 5 |
| WordPiece, Unigram and SentencePiece (rd-alg) | A4 | none, Advanced only |
| Encoding is a different algorithm (rd-enc) | A5 | 3 |
| Vocabulary size (rd-vocab) | A6 | 5 |
| What current models use (rd-now) | A7 | one sentence in 5 |
| Numbers and code (rd-num) | A8 | 6 |
| The language tax (rd-tax) | A9 | one sentence in 5 |
| Failure modes (rd-fail) | A10 | 5 (glitch tokens), 6 (letters) |
| Special tokens and chat templates (rd-special) | A11 | 4 |
| Beyond subwords (rd-free) | A12 | none |
| Training your own (rd-own) | A13 | none |
| Depth (rd-deep) | A14 | none |
| Same text, Vocabulary timeline, Further reading tabs | unchanged tabs | -- |

**Scripts** (`lesson1/`, outputs in `lesson1/out/`): `toy_bpe.py` (the five words, checked against the library), `robin_tok.py` (cuts, word and token counts over robin's training text), `vocab_robin.py` (nine sizes costed for robin), `lists.py` (word lists, fixed before looking), `rows.py` (neighbours, analogies), `split.py` (split words, capitals), `bones.py` (round 3: 138 words robin really cuts, against each piece alone, a wrong first piece and plain adding; CPU), `controls2.py` (round 2: an unrelated word in the sum, with and without the average row), `controls.py` (round 1 of review: parts of the analogy sum alone; capitals with attention links blocked; CPU), `make_l1_data.py`, `render_check.mjs` (every figure without a browser at 330, 560 and 700 px), `check_l1_prose.py` (prose numbers against outputs). `out/vocab_configs_2026.json`: vocabulary sizes read from 18 configs on 2026-12-22. The GPU scripts ran on one RTX 5090 in 32-bit.

**Two counts that look like a conflict**: 132 tokens never seen in Advanced is the tiny GPT's 122M-token shard; the lesson's 110 is all 486M tokens of robin's training.

**Length**: the lesson is 22 min of written text (230 wpm), 24 as `audit_pages.mjs` counts it with the text the figures draw, plus 4 closed (20 plus 3 before the reviews, which asked for reasons and controls); seven sections, one method. The older tab was 46 plus 15, now 48 plus 15 with its introduction and one line per section. The table share of 7.65% of section 5 is for 4,096 rows; lesson 0's 7.8% counts robin's 4,160.

**Ledger**: 423 units (core 302, depth 89, fat 32), problems 0; units of the older Reading tab now say `t-adv`; keys that joined a heading to its first sentence were shortened, since a line now stands between them.

## Build
`sh build.sh` runs `export_data.py` (writes `parts/22_js_tk_0data.js` from `inputs/`: ten tokenizers, FLORES counts, examples, timeline) and `make_page_data.py` (writes `parts/22_js_tk_2new.js`, `window.TKN`, from `out/` and the root's `src/data/tokenizer.json`), then concatenates `parts/` into `../index.html` (01_head, 10_header, 20_read_*.html for the Reading tab, 3x_tab_*.html, every *.js in its own script, 99_js_tabs.js last; links `{{text|url}}`, `n:<notion id>`, `#t-<tab>`), and fills the reading time (Reading tab words at 230 per minute, closed `<details>` counted apart) and the best-resources total.

## Tabs and parts (rebuilt 2026-10-23 to the teaching contract)
- Advanced, called Reading until 2026-12-22 (`30_tab_adv_a` to `k`, `z` closes the tab): the idea in one screen (core sentence, hero figure `31_js_tk_hero.js`, you need, new terms); what a tokenizer does (pipeline stepper); units (granularity bars); BPE from zero (first merges, the merge replay moved from the old Grow tab, `30_js_tk_grow.js`, the nine-size cost plot); WordPiece, Unigram, SentencePiece (comparison table, three-trainer before/after); encoding; vocabulary size (Gemma 3 270M calculator and the 45-config share bars, moved from the old Vocabulary size tab); current models (savings plot, moved); numbers and code; the language tax; failure modes (gallery, trailing space, letters, glitch tokens, the string inspector moved from Grow); special tokens (new before/after of the two traps); beyond subwords (BLT patch stepper); training your own; Depth (three interview questions, closed). Code that ran, quoted library source, per-item tables and provenance are in closed `details.dp` blocks.
- Same text, ten tokenizers (`32_*`): unchanged (a dataset view used from several Reading sections).
- Vocabulary timeline (`33_tab_voc.html`, `33_js_tk_voc.js`): the 41-model timeline only; the rest of the old Vocabulary size tab moved into Reading (the JS registers the timeline for `t-voc` and the other three charts with `RD.onRender`).
- Further reading (`39_tab_more.html`).
- `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `tk-tab`); since 2026-11-10 animations and stages play by themselves in view (see below).

## Scripts and recorded outputs (all small; large intermediates in scratch)
- `bpe/inspect_bpe.py` -> `out/bpe_inspect.json` (merges, running sequence, the same texts under 8 tokenizers); `bpe/bpe_sweep.py` -> `out/bpe_sweep.json` (nine retrained sizes; 4,096 equals the committed file); `bpe/freq_glitch.py` -> `out/freq_glitch.json` (id counts in train.bin, embedding norms of ref_baseline_s1500, probe continuations); `bpe/grow_check.py` -> `out/grow_check.json`.
- `probe/arith.py` -> `out/arith_olmo.json`, `out/arith_qwen.json`; `probe/space_letters.py` -> `out/space_letters.json`. CPU, bf16 or fp32, inference_mode, greedy.
- `tok2026/fetch.py` (tokenizer files only, revisions in `tok2026/fetched.json`), `tok2026/analyze.py` -> `out/tok2026.json`.
- `vocab/calc_embed.py` -> `out/calc_embed.json` (reads the root's `src/calc/out/py_results.json`).
- `code/quotes.py` -> `out/quotes.json` (source excerpts located by pattern: tokenizers v0.23.3 commit 30127707, transformers 5.20.1, the root's tiny_gpt.py); `code/snippets.py` -> `out/snippets.json` (the code blocks on the page, run, stdout kept).
- From the 2026-10-03 build: `tok_data.py`, `ref_algos.py`, `vocab_data.py`, `overlap.py`, `recompute.py`, `export_data.py`.
- Checks: `check_algos.mjs` (trainers, 36/36), `check_grow.mjs` (26/26, now on `parts/30_js_tk_grow.js`), `check_controls.mjs` (every control, 390 dark and 920 light; no animation autoplays with or without reduced motion; the hero's ids equal the recorded `snippets.py` output), `check_data.py` (page data equals out/, prose numbers equal data), `ledger.json` (`python3 html_utils/ledger.py check`).

## Environment
The topic's shared venv (Python 3.12, tokenizers 0.23.3, transformers 5.20.1, torch 2.14.1), `HF_HUB_OFFLINE=1` for model probes; models and tokenizer files in the Hugging Face cache. Runs: Apple M1 Pro, CPU, 4 threads, nice 15 (no GPU used).

## Departures from the page-kind shape
- Ids are prefixed `tk-`; the class names of the 2026-10-03 parts (`tk`, `tks`, `trow`, ...) are kept unprefixed because the page has one owner and they are shared by several tabs.
- The Reading tab keeps the old page's order inside a from-zero frame (what a tokenizer does, then units, BPE, the other algorithms), because the reader's path is "what is a token" to "what does my choice cost".

## The 2026-10-23 rebuild: what changed and why
- **Top**: the core sentence (a tokenizer is a lossless compressor with a frozen dictionary, and the vocabulary sets three costs), a new static hero (one sentence of the running story to 11 ids to rows of the 4,096-row table laid out as special, bytes, merges; three cost counters), you need, new terms. The "In one screen" table moved into the WordPiece/Unigram section, where it is the comparison; the problem/how/cost/when/check grid was cut as restatement.
- **Visuals inline**: the merge replay, cost plot and inspector (old Grow tab), the calculator, share bars and savings plot (old Vocabulary size tab) now sit beside the claims they prove. New: the hero (structure: static diagram) and the special-token traps (before/after on the same input, real ids from `out/snippets.json`; no new run). Every card has a one-line title saying what to notice.
- **Closed**: quoted library source, code that ran, the sweep, 13-config and 2026 tables, the digit-rule table, per-problem arithmetic and letter rows, glitch continuations, the ByT5/MegaByte/BLT/SuperBPE quotes, WordPiece provenance, three interview questions.
- **Cut as fat**: the five-things grid, tab pointers, the common-mistakes list (each item restated a section; the two that added something, comparing token counts across tokenizers and never ending a prompt with a space, became sentences in the core) and seven interview answers that restated sections.
- **Fixed a structural bug**: the old `20_read_e.html` closed the Reading tab's `<div>` early, so the sections from "What current models use" to the end sat outside the tab and showed under every tab. That is also why the 2026-10-23 audit measured the old Reading tab at 23 minutes: it only saw the first half.
- **No autoplay** (superseded on 2026-11-10: animations and stages now play in view): the skill templates replace the old `21_js_rd_common.js`, which played each animation once on first view.

## 2026-11-10: split layout, five 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `05z_errbox.js.html`, `99_js_tabs.js` (key `tk-tab`); `build.sh` is the template's plus the two data steps (`export_data.py`, `make_page_data.py`; its em-dash test written as bytes). The build no longer fills a reading-time placeholder: the header's minutes are measured with `html_utils/audit_pages.mjs`.
- **Five stages** on a shared kit `40_js_sc0kit.js` (`window.TKS`: token tiles laid out in bytes, fusing tiles, label cross-fades), each with an `ol.sx` step list and no per-step caption:
  - Fig. 1 `stg-hero` (7 steps, `41`): the hero and the old four-stage pipeline in one: "Roxy loved to climb the icy hill." as text, 33 bytes, 8 pre-tokenizer chunks, each chunk's recorded merges (`TKN.pipe` traces), the 11 ids, their rows of the 4,096 x 256 table (glass plate, rows placed by id, the byte region shaded), and the tied output layer. Replaces the 2D hero SVG and the 2D pipeline stepper (`tk-pipe`, removed from `29_js_tk_read2.js`); the three cost counters stay in HTML.
  - Fig. 2 `stg-bpe` (7, `42`): BPE trained from zero on the running story's 874 bytes by the page's trainer (`TOKALG.bpeTrain`, checked by `check_algos.mjs`): the trainer's own candidate counts as columns, the merged pair flowing into a growing vocabulary, the story's symbol count; "Roxy" becomes a token at merge 13 here, against four byte tokens in the real tokenizer (last step): the corpus decides.
  - Fig. 3 `stg-enc` (7, `43`): encoding " climb" with the real merge list (ranks computed from `TKN.bpe.merges`, a glass plate in rank order): lowest rank first, merge 2,464 ("mb") never applies; the result equals the library's id 1014; "Roxy" has no ranked pair.
  - Fig. 4 `stg-voc` (6, `44`): one strip per model, input table, blocks, output table, length in proportion to parameters: the tiny GPT at 4,096 and at GPT-2's 50,257 entries (derived), Gemma 3 1B, Llama 3.1 8B, gpt-oss-20b total and per token (the root Config calculator's recorded results in `TKN.calc`).
  - Fig. 5 `stg-tax` (5, `45`): FLORES sentence 366 in seven languages as rows of token slats over their UTF-8 bytes, under GPT-2, cl100k, o200k and Gemma 3 (`TD.ex` boundaries), each row labelled with its premium over all of FLORES (`TD.fl`). Replaces the six-language premium bars (`tk-taxMini`'s script part, removed from `26_js_tk_fail.js`).
- **2D kept, now in splits** (text left, card right in `.s3side`): the granularity bars, first merges, the merge replay and the three-trainer stepper (both now widgets, `auto:false`: long reader-driven replays of 24 and about 25 steps, rule (b)), the cost plot (log axis), the encoder box, the Gemma calculator, the 45-config share bars, the savings plot, the digit chunks, the arithmetic run, the code rows, the failure gallery, trailing space, letters, glitch norms, the inspector, the special-token traps, and the BLT patch rows (RD.anim, list `sx-patch`, plays in view). They stayed 2D because they are text strings, curves on log axes, tables or reader-driven tools. Full width: the comparison table, the pre-tokenizer regex, config padding, sections 13 to 15. The Same text and Vocabulary timeline tabs are reader-driven tools and stay full width.
- `check_stages.mjs` (new, adapted from Positional encodings'): stages play in view, step to the end with one list item per step, stop off screen, never move under reduced motion; the patch animation plays and the two widgets never do; every number in the five step lists against the data and engines. `check_controls.mjs`: the never-autoplay assertion is inverted (patch plays, widgets do not, nothing under reduced motion), MUST lists the stages.
- **Length**: Reading core 9,575 to 10,695 words (42 to 46 min, `audit_pages.mjs`); closed details unchanged (3,485 words, 15 min); other tabs unchanged. The added words are the 39 step-list items that explain the five stages and the patch animation; they replace text the old pipeline stepper, hero caption and tax bars drew by script (invisible to the audit before). The length is right for the reasons of 2026-10-23, now with every figure explained beside it.
- **Ledger**: 423 units (core 302, depth 89, fat 32), problems 0; two keys moved with their text (29, 268).

## Length judgement
| | Before (2026-10-19 build) | After (2026-10-23) |
|---|---|---|
| Reading core (230 wpm, `html_utils/audit_pages.mjs`) | 23 min as audited (only the first half was inside the tab); 47.7 min for all Reading sections counted wherever they sat | 42 min |
| Reading closed details | 0 audited (4.6 for all sections) | 15 min |
| Other tabs, core | Grow 4.1 + Same text 8.5 + Vocabulary size 4.4 = 17 min | Same text 8.5 + Vocabulary timeline 1.0 = 9.5 min |
| Core total excluding Further reading | about 65 min | about 51 min |
| SVG or canvas visuals in Reading (audit) | 0 | 4 (plus about 15 HTML-drawn visuals: chips, bars, steppers, before/afters) |

Why 42 minutes is right: this child owns every tokenizer concept (four algorithms, encoding, pre-tokenizers, vocabulary cost in dense and MoE models, padding and tying, the 2026 landscape, numbers, code, the language tax, four measured failure modes, special tokens and templates, byte-level alternatives), each now with a visual beside it. About half the core words are the visuals' own text (token chips, bar labels, captions, counters), not prose; the prose is about 20 minutes. What can be skipped on a first read (code, quotes, provenance, per-item tables) is closed.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
423 units drafted by `ledger.py init` from the 2026-10-19 build (one per sentence): core 302, depth 89, fat 32 (each with a `note`). Keys are verbatim static text; units of the moved tabs carry a `note` saying where they went. Further reading entries are labelled depth.
