# Reading and choosing a design (formerly LLM Architecture Gallery (rasbt) and the architectural deltas that matter): how the page is built

## 2026-12-23: rebuilt as the course's last page, "Reading and choosing a design"
Kind: **a reference** (teaching contract, "Two kinds of page"): the synthesis page of the LLM architecture course
(`page-kinds/topic-root.md`, "The synthesis page"; the course plan's last row), read after lessons 0 to 13. It opens with the
answer, re-teaches nothing (every part has an `[[Ln]]` badge to the lesson that teaches it) and owns the comparisons across
lessons. Built from the lessons' published numbers and six released configs; no model was run, no GPU used.

### Tabs
Reading (`t-read`, new, prefix `rc`), Models compared (`t-gal`: the old Reading tab, whole, ids `ag-*` and `stg-*` kept),
Decode a config (`t-dec`, unchanged), Every model in a table (`t-cmp`, unchanged; the button was "Compare architectures"),
Further reading (`t-more`, rewritten head: this page, then the course in order with each lesson's current title and time).
Storage key `ag-tab`; `99_js_tabs.js` is the newest template (a link to `#ag-s6` or `#stg-hero` opens Models compared and
scrolls there, so the 40-odd links from other pages into the old sections still land); `21_js_rd_common.js` is the two-tab
version from the_newest_designs (RD serves `t-read` and `t-gal`; both navs observed).

### The Reading tab (after the final polish: 27 min, plus 16 in closed asides and answers; 6,312 + 3,624 words at 230 a minute)
- **A whole design, read from its config** (`#rc-top`): gpt-oss-120b's config line by line (field, value, part, lesson,
  cost), its figure (36 blocks, one block's experts, where the weights sit), how to use the page, names once, the other tabs.
- **1 Six designs** (`#rc-read`): Llama 3.1 8B, Gemma 3 27B, Qwen3 235B-A22B, DeepSeek-V3, gpt-oss-120b, Qwen3-Next 80B-A3B
  on every axis; a log chart of stored, active and cache held at 131,072 tokens; what the table says; a closed aside on
  why the counts and the reports differ and the formulas.
- **2 Which choice when** (`#rc-choose`): six cards (what each token keeps; dense or experts; fixed-size or hybrid and the
  ratio; position and long context; norm placement; objective), each with answer, course evidence, published evidence,
  where they disagree, costs. Full width, no figure (cards).
- **3 What each part does once trained** (`#rc-trained`): 14 rows, one per lesson, claim, evidence, trust. No new claims.
- **4 Misreadings across lessons** (`#rc-mis`, table `#rc-mist`) and **What to watch** (`#rc-watch`, dated; links lesson 13).
- **5 A worked problem** (`#rc-design`): a 128K assistant on one 80 GB card, seven choices in order, a table of six cache
  designs on Llama 3.1 8B's shape plus gpt-oss as shipped, and its figure.
- **6 Interview questions** (`#rc-int`): 12, answers closed. **The course, in order** (`#rc-end`).

### Numbers, all traced
- `synth/read_models.py` (run with `~/kb_data/llm_training/venv/bin/python3`, CPU, seconds): counts each model's
  parameters by hand from its config and again with transformers 5.27.1 on the meta device; equal for all six
  (`out/models6.json`). DeepSeek-V3's `e_score_correction_bias` (bias balancing) is a buffer, not counted. Active is given
  without the embedding table (gpt-oss's own 5.13B convention); the aside gives the other convention.
- `synth/design128k.py`: section 5's arithmetic (`out/design128k.json`); the 10% reserve is an assumption, said on the page.
- `synth/mk_prose.py` (run by `build.sh`): every computed number as `@@key@@` (`out/prose.json`) and the figures' data
  (`parts/26_js_rc_data.js`). `27_js_rc_figs.js` draws the three figures.
- `synth/check_lessons.py`: each of the 77 numbers quoted from a lesson is found in that lesson's built page and on this
  Reading tab (problems 0).
- `recheck/refetch.py`: every saved config fetched again on 2026-12-23 (`out/recheck.json`): 107 of 107 fetched, all
  decoded fields unchanged (Kolibri-1's `transformers_version` string differs). The gallery's current `models.yml`
  (commit 660cc18, export of 2026-11-11, 120 entries) was compared with the saved one (589d213, 109): it adopted this
  page's LongCat-Flash-Lite correction (31.5 KiB, 14 layers, 28 sublayers) and added 11 models released 2026-10-13 to
  2026-11-05; those are named in the Models compared tab's dated box and not decoded (the survey's counts stay as of
  4 October; decoding them would change about 60 checked prose claims, a job of its own).
- Report lines: the gpt-oss card (117B, 5.1B active) and the Qwen3-Next card (80B, 3B active, 79B non-embedding) were
  opened 2026-12-23; the others as cited in the six-model table's sources line.

### Where each old section went
All of the old Reading tab (sections 0 to 12, its 13 closed asides, six 3D stages and seven 2D figures) is the Models
compared tab, unchanged except: a dated box at its top (`#gal-dated`: what it is, the recheck, the gallery's newer
entries, and the old header's facts: checked against the gallery, transformers and the Config calculator; M1 Pro, no
model run; data as of October 2026); section 0's heading "The survey in one screen"; the LongCat correction notes the
gallery's agreement; "the tiny GPT" row is now wren (same shape, 4,160 rows, `gen_data.py` re-run, `check_data.py`
updated; the survey's census unchanged); links to "Topic: llm-architecture" now read "One sentence through a whole model".
JS: `24_js_ag_rd.js` and `25_js_ag_figs.js` render into `t-gal`; `check_stages.mjs` and `checks/check_controls.mjs` open
`t-gal` first.

### Ledger (`python3 html_utils/ledger.py check`: problems 0)
339 units: core 262, depth 29, fat 38, owned 10. The 279 old units kept their labels (their tab now `t-gal`, noted);
60 core units added for the new Reading (section heads, the traced numbers, each chooser card, the design answer). The
five old header units (checked against, M1 Pro, data as of October, the Further reading lines) re-keyed into the dated box
and Further reading. No unit was marked fat in this rebuild.

### Round 1 fixes (2026-12-23; reports refread_v1.md and expert_v1.md)
- Gemma 3's active count: it ties its embedding and output layer, and the first count subtracted the one matrix, dropping its
  output arithmetic. `read_models.py` now keeps it: 27.01B active (was 25.60B), equal to its total.
- gpt-oss weights: only the experts' weight matrices are MXFP4; their biases stay bf16. `design128k.py` now gives
  65,248,815,744 bytes, asserted equal to the checkpoint index's total_size: 60.77 GiB (was 60.7); still 6.3 GiB left and
  1 request. New: the dense 8B with its block matrices in MXFP4 (5.4 GiB; 3 GQA requests, 23 with windows), to show
  precision's share of the dense-or-experts gap; "left after the caches" column; held cells to two decimals (2.61, 4.05).
- Text: router_aux_loss_coef as lesson 8 has it; Gemma 3 adds an after-norm, OLMo 2 moves it, and Gemma's stream is still
  pre-norm; section 3's intro and recap say four rows are readings (L1, L8, L9, L11) with their trust cells; the L0 row as
  lesson 0 says it; section 2 lists all six disagreements (MLA's sign, MHA-to-GQA conversion, shared expert, bias balancing,
  multi-token prediction, the gated layer against same-position-rows attention) and ranks cache per token in one table;
  the dense-or-experts answer covers a fixed training budget; definitions for QK-norm, output gate, learned sink, kernels;
  group size advice replaced by the released range (2 to 16); "card figure" renamed "the listed figure" ("the card" is the
  GPU); "forget" replaced by "see only a window"; the 1.72 labelled as inside the new trained length; Qwen3-Next's 0.4%
  said to count its attention layers only (1.9% with Gated DeltaNet); gpt-oss's SwiGLU variant in a clause.
- Not applied: the reference read's claim that lesson 2 had heads A and B in the toy: lesson 2's page puts them in robin
  (block 5 head 8, block 8 head 4), so the row keeps robin and names them. The fix list's "uptraining MHA to MLA": lesson 6
  converts MHA to GQA (and MQA); the page says GQA.
- Length: reading 28 min (was 26), plus 6 in closed asides; the three source notes moved into closed asides to pay for the
  additions. Ledger: four keys re-keyed to the new wording; problems 0.

### Round 2 fixes (2026-12-23; reports refread_v2.md and expert_v2.md)
- Group size: the six models range 2 to 16 query heads per key-value head; the gallery's saved configs 1 (OLMo 2 7B,
  Olmo 3 7B, plain MHA; MLA models that list heads = key-value heads left out) to 32 (Nemotron 3 Ultra), DeepSeek V4 64
  to 128 (checked on the configs in the Models compared data).
- `design128k.py`: "left after them" now from unrounded numbers (windows 2.6, was 2.5); the dense 8B stored the gpt-oss
  way (only feed-forward matrices in MXFP4; attention, norms, embedding and output layer bf16) is a table and figure row:
  7.25 GiB, 3 GQA requests (11.8 GiB left), 22 with windows (was 5.4 GiB, 3, 23 with every block matrix in MXFP4). It
  has its own step in section 5, with the clause that it compares bytes, not quality.
- Section 2: each course number's lesson, section and tab, its baseline and the seed spread, in one closed aside;
  GQA-2 named for the conversion; 16 x 4 beyond the spread, the shared expert within it (against the 16 without it);
  the dense-or-experts answer keeps "the same tokens" and carries the 0.035 trail; one card: dense, or experts in 4 bits
  as gpt-oss (agrees with section 5); hybrids: lesson 10's 1.790 against 1.813 as the fair comparison, one in four and one
  in eight tie; position no longer says to read at the trained length.
- Section 3: one aside with each row's section; L4 row as lesson 4 says it; L3's trust cell names the removals and their
  control; L9 called a behaviour test in both places. Section 4: "More attention" holds only at some ratios; L0 badge
  removed from the active-parameters row (lesson 0's Reading tab says nothing on it); the eleven new entries point to the
  dated box; 83.9 KiB credited to lesson 7, Advanced A1; Q6 to lesson 7, section 6.
- Opening: cells end with a space so extracted text does not run fields together; tie_word_embeddings explained;
  swiglu_limit and router_aux_loss_coef lines shortened, their detail in the sources aside.
- The report row's label says DeepSeek's and Qwen3's reported active counts include the embedding table (37.55B, 22.19B).
- Length: Reading 28 min (6,458 words), plus 9 in closed asides; duplicated position and norm steps merged in section 5,
  the section 2 recap and the other-tabs paragraph shortened to pay for the additions.

### Round 3 fixes (2026-12-23; reports refread_v3.md and expert_v3.md)
- Section 1's report row gives DeepSeek-V3's and Qwen3's active counts with and without the embedding table and says
  neither report states which it counts. Section 2's aside puts DeepSeek-V2's Table 9 in lesson 6, section 6 and A3.
- Q4: RoPE's turn sits between the query and W_UK c (lesson 6, section 6's wording). Section 5's 22 now points to the
  windows row's layers, not the last row. Lesson 7's runs at 1,024 given with their method (lesson 7, section 4's table):
  plain RoPE 1.72 / 1.86, YaRN s = 4 1.69 / 3.01, interpolation 1.72 / 3.42, YaRN read at s = 8 1.73 / 1.77; the new
  wall is said of the rules only. Uptraining: one baseline (GQA-2 from the start, 1.855) named each time.
- Hybrids, like for like: wren's hybrids and Kimi's 3:1 both beat all attention; Kimi's 15:1 is sparser than any wren
  hybrid; wren's all-fixed-size result has no published counterpart, so section 2 now counts five disagreements.
- New chooser table opening section 2 (MHA, GQA-8, MLA, windows, hybrid, dense, experts: held at 131K, requests on the
  80 GB card, course and published change, verdict; GQA's 4-point MMLU cost read as a cost accepted for memory, lesson 6
  A2; windows: no published number in the course). To hold the main line, each box's course and published lines moved
  into a closed "The evidence" aside. Boxes are no longer called cards.
- Section 3: experts row leads with lesson 8's 22% to 53% against 2% to 14%, then the sports exception; residual-stream
  trust names robin and the guest; L3's evidence and trust describe wren's retraining (no random control) and the guest's
  removal beside random units separately.
- Definitions: the gallery at first use, models outside section 1 pointed to their lessons and the Models compared tab,
  MMLU and perplexity in the chooser, "Fix 2" replaced; output gate cited to lesson 6, Advanced A6; precision to lesson 8,
  Advanced A7; QK-norm stays lesson 4 (section 3 teaches it).
- What to watch: its own nav entry, dated, four one-line items with what each could change and the lesson behind it.
- "For example" before the plain-MHA models (Ouro 2.6B added).
- Length: Reading 27 min (6,265 words), plus 13 in closed asides. Ledger re-keyed four units; problems 0.

### Round 4 fixes (2026-12-23; reports refread_v4.md and expert_v4.md)
- Section 2's chooser split in two, one meaning per column: what each token keeps (held per 131K request, requests per
  80 GB card, wren against MHA trained the same way, wren against GQA at the same cache: MLA +0.030 against GQA-2,
  published, verdict; each MHA baseline named under the table) and dense or experts (weights at shipped precision,
  active, requests, wren at the same work and at the same storage, published).
- Windows' published cell: Gemma 3's report, "minimal impact on perplexity" (lesson 6, A4). DeepSeekMoE's 2B result is
  lesson 8, section 5; the 16B quote A6. Precision is lesson 8, Advanced A8 (round 3's A7 came from a helper that mixed
  escaped and unescaped offsets; the helper is fixed and the other Advanced citations rechecked by h2: unchanged).
- GQA's cache saving is the group size (4 times on Llama 3.1 8B; 2 to 16 across section 1), and "a quality cost
  accepted" is labelled the page's reading. Hybrid answer says why one in two is not recommended (twice the cache of one
  in four for a flat loss).
- What to watch: Ling 3.1 Flash is at the sparse end of lesson 10's range (one in 8, like Jamba and MiniMax-01); loops
  (Dory1.0 4B, from the gallery) and diffusion (from lesson 13, not the gallery) are separate items.
- Opening: "Names, once" moved above the table and defines the listed figure, the gallery and the badges; layer_types'
  nested parentheses removed; weights in GiB (60.8) in the experts row; numbers in the hidden_size and num_hidden_layers
  cost cells; the SwiGLU clamps as in the aside; sinks and massive activations "appear together" (lesson 4's words);
  router note cited to A9 and A3. Section 1: Qwen3's held figure says YaRN is on; Llama 3's rule cited to lesson 5, A7
  (the lesson's page has it in A7, not its summary); experts' shares in ascending order; a closed aside decodes lesson 13's
  config lines (index_topk, linear_attention, hc_mult with mHC, num_loops), each with its section.
- Sources: DeepSeek V4's entry, "7 and 25 times fewer numbers per token in the cache", the 18-attention-layer wren, how
  V3.2's 83.9 KiB is counted, and Q6 quoting lesson 7's words. L10 row gains its control (4 random heads, up to 1.733).
- Section 5: training one, released models as reference points; prefill is time, left to the inference course; MLA's
  up-projections and the hybrid's own layers not counted, said in step 4.
- Length: the boxes' "Costs" joined the closed evidence asides; "How to use" and step 1 shortened. Reading 27 min
  (6,324 words), plus 14 in closed asides.

### Round 5 fixes (2026-12-23; reports refread_v5.md and expert_v5.md)
- Expert error: the feed-forward share runs 97% (Qwen3, 96.6) to 98% (gpt-oss, 98.2), from `out/models6.json`
  (the page's share counts dense blocks and shared experts too: DeepSeek-V3 98.0, Qwen3-Next 97.3).
- Section 2: each box is now its Answer, then three visible rows tagged course (baseline named), published, and
  "disagree or untested", with costs and longer evidence still in the closed aside; the separate "Where they disagree"
  paragraphs are folded into the third row. The three wren baselines (1.840, 1.795, 1.813) are one sentence above the
  first table; verdict cells are full sentences; the "against GQA at the same cache" column folded into the MLA row
  (+0.030 is in the box). Windows: wren tested a window only in every layer, so the local and global mix rests on
  Gemma 3's report (in the box and the verdict). Dense or experts: the answer separates the two budgets (training
  arithmetic per token; memory to train or serve) and brings the count into the main line (16 x 4 at 1.767 against
  8 x 2 at 1.780; released 128 to 512 experts, 4 to 10 per token). Its limit is worded "the course quotes no published
  sweep of the count", not "no published sweep exists": lesson 8 lists DeepSeekMoE's and OLMoE's granularity
  ablations as further reading without numbers. Table 2's published column dropped (the box row has it).
- Hybrid answer credits Kimi Linear's sweep (5.66, 5.65, 5.70; one in sixteen 5.82) and says wren never ran one in two.
- Opening: every cost cell names memory, arithmetic or cache, or says "no cost of its own"; MXFP4 defined at first use
  (4 bits plus an 8-bit scale per 32 numbers); "Names, once" cut to badges and bf16, the rest (robin, wren, the guest,
  units, the listed figure, the gallery, the card, the active-count convention) in a closed aside under the table;
  the listed figure is also defined in its own cell.
- Section 1: the active convention is one sentence under the table, out of the row label; the convolution state is
  explained (Qwen3-Next's `linear_conv_kernel_dim: 4`, lesson 9, section 3); the lesson 13 aside says "lesson 13,
  section N" and that V4's index_topk counts compressed entries, one per 4 tokens, where V3.2's 2,048 counts tokens.
- Section 3: L3 is "no feed-forward layers and 18 attention layers (its 6 plus 12 added)", closing about a third of the
  gap (lesson 3's words); L9 gains wren's new and seen targets (2.033 against 2.067; 0.854 against 0.828) and says
  "as well or better"; L13's "learns its number of passes" is now "tied to the number it was trained with" with its
  evidence (3.556 at 8 passes on the quick estimate).
- Defined or linked: the lightning indexer in the sparse-attention misreading; GQA with 8 key-value heads (DeepSeek's
  7B); DeepSeekMoE (lesson 8, section 4); the inference page named as the inference course's lesson on how a model
  writes. Requests per card: section 2 says section 5 works them out, section 5 says section 2 quotes them.
- `check_lessons.py` gains 11 quotes (88). Ledger keys 286, 289, 292, 299, 315 follow the rewording.
- Length paid back: the leads of sections 2, 3, 4 and 6 and What to watch shortened, the gallery's group-size range moved
  into the evidence aside, duplicated cells trimmed. Reading 27 min (6,324 words), plus 16 in closed asides.

### Final polish (2026-12-23; reports refread_v6.md and expert_v6.md)
- Section 2's tables: each wren cell carries its setup and baseline, each published cell its source model, and the
  memory headers say Llama 3.1 8B's shape and "after its weights". The baselines sentence above the table is gone (the
  cells carry it). Dense or experts: the released example is its own column, and the wren column reads "wren, dense",
  "wren, experts" and "wide wren", each at 50 million tokens, with 150 million in brackets (1.666, 1.609, 1.574 from
  lesson 8, section 5). The answer says the 16 experts are each half as wide.
- Pointers: "lesson 8, Advanced A3", "lesson 6, Advanced A2" (2.9 times: one layer at Llama 3.1 8B's shape, 32,768
  cached tokens, batch 4), Gemma 3's quote cited to lesson 7, Advanced A5 and lesson 10, section 5 in the table, and
  lesson 6, Advanced A4 in the box, worded as changing the ratio and the window (the expert's point).
- DeepSeekMoE's Table 1 (1.808 against GShard's 1.867, 2B total, 0.3B active; lesson 8, Advanced A5) is in the experts
  aside, not the main line. The L9 row keeps "or better": it gives section 5's 2.033 against 2.067.
- Small: "derived below" on num_hidden_layers; Kimi's 3:1 glossed in the table and Q5; Chameleon glossed; head B's 0.45
  is robin's probability; "copied at 256 tokens"; section 3's lead counts L13 among the five rows that change no part
  of a trained model; What to watch decodes Ling 3.1 Flash (InclusionAI, 560B, seven Kimi Delta Attention layers per
  attention layer) and Dory1.0 4B (NVIDIA, dense 4B) from the gallery's export (`~/kb_data/llm_architecture/invc_scratch/gal/models.yml`);
  section 4 is now "Misreadings the course corrects"; the wren-at-scale row adds L11.
- Not applied as asked: section 5's answer does not pick the hybrid for quoting early text. Lesson 10 shows a hybrid's
  attention layers carry its exact recall, but no lesson compares a hybrid with a windowed model on recall (both keep a
  few full attention layers), so the answer says the retrieval tests choose between them.
- check_lessons.py gains 5 quotes (93); ledger key 322 follows the rewording. Main line 6,324 words before, 6,312 after.

### Review
No newcomer cold read (a reference); the review is a reference read (can a reader who finished the course find, compare
and decide) and the expert read, run by the lead.


Child 10 of Topic: llm-architecture (Notion 3c65c17b0d0d81be8a07f2562fa2030a; root 3fd5c17b0d0d8172b490dc9f9ac281df).
Rebuilt 2026-10-18 in place of the page built 2026-10-01/02 (moved in from Topic: llms). CPU only: configs parsed, no
model run, no GPU. Page prefix `ag`, storage key `ag-tab`.

## What the page is
How to read a 2026 open model's card and `config.json` in thirty seconds, and the few choices inside the decoder block
that differ between models, for every entry of Sebastian Raschka's LLM Architecture Gallery that has a readable config
(105 of 109), drawn as per-layer strips (mixer, FFN, position) with the KV cache rebuilt layer by layer.

Tabs: Reading (`t-read`), Decode a config (`t-dec`), Compare architectures (`t-cmp`),
Further reading (`t-more`).

## Files
- `inputs/models.yml`: rasbt/llm-architecture-gallery at commit 589d213a (2026-10-04), read 2026-10-18 from
  raw.githubusercontent.com, sha256 33657c01be66...e3a, Apache 2.0. Third-party summaries of vendor cards.
- `inputs/configs/`: 107 `config.json` copies. Most were fetched 2026-10-01 by the earlier build; added 2026-10-18 from
  `https://huggingface.co/<repo>/raw/main/config.json`: Aleph-Alpha/Kolibri-1 (sha256 7e691981...), NaiveAI/Naive-N0.5-Flash
  (cd73b454...), SHSLab/Step-5-Preview-BF16 (ccbbbc22...), unsloth/llama-3-8b (f3982732..., identical to the root map's copy),
  unsloth/Llama-3.2-1B (8f028e2c...), unsloth/Llama-3.2-3B (c0a6833b...), nvidia NVIDIA-Nemotron-3-Ultra-550B-A55B-NVFP4 and
  NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 (their 6.9 MB and 1.3 MB `quantization_config` blocks removed; nothing the page
  reads). Removed: nine files that were HTTP error bodies saved as JSON by the earlier build (`unsloth__Meta-Llama-3-8B.json`
  read "Invalid username or password."; eight gated repos read "Access to model ... is restricted"; BTL-3 "Entry not found").
- `inputs/kl.txt`: text of the Kimi Linear paper (arXiv 2510.26692 HTML), for Table 1 quoted in section 8.
- `gen_data.py`: decodes every config (mixer, FFN and position codes per layer; KV bytes per token; windows; indexer keys;
  recurrent state; experts; RoPE), compares with the gallery, writes `out/gallery.json`, `out/census.json`,
  `out/report.txt` and `parts/22_js_ag_0data.js` (window.AGD). The decoding is the root Architecture map's
  `src/map/build_map.py` derive(), copied branch for branch; branches marked GALLERY cover configs the map does not carry.
  A tracking dict records which config fields each row was decoded from (shown on the Decode tab).
- `checks/hf_layer_types.py` (topic venv, transformers 5.20.1, CPU): builds each config with its transformers class and
  compares transformers' own per-layer list with the mixer strip -> `out/hf_layer_types.{json,txt}`: 59 agree, 0 differ.
- `checks/cc_agree.mjs`: runs the root Config calculator's core (`../src/parts/33_js_cc_1core.js`) on every config it
  models; KV at 5 contexts equals this page's for 44 models -> `out/cc_agree.json`.
- `checks/js_eq_py.mjs` + `checks/check_data.py`: page data equals `out/`; the page's JS equals the Python on all rows;
  the 27 models shared with the root map are identical field for field; 55 prose claims checked against the data;
  pasted outputs are the real outputs.
- `checks/check_controls.mjs`: puppeteer, every control at 390 px dark and 920 px light, every model through the Decode
  tab and the Cache animation, reduced motion; optional screenshots to a folder outside the repo.

## Rebuild
```sh
cd <page>/src
python3 gen_data.py                       # repo .venv (PyYAML)
<topic venv>/bin/python3 checks/hf_layer_types.py > out/hf_layer_types.txt
node checks/cc_agree.mjs
sh build.sh && python3 checks/check_data.py
# from the repo root:
sh html_utils/checkpage.sh <page>
node <page>/src/checks/check_controls.mjs <page>/index.html
```

## Departures from the child-page shape, and why
- Generic mechanism sections of the earlier build (RMSNorm/LayerNorm demo, RoPE dial and YaRN bands, the GQA, MLA, DeltaNet
  and KDA derivations, the MoE summary, the KV calculator with presets) were removed: since 2026-10-18 they are owned by the
  sibling pages (attention_variants, positional_encodings, normalisation_residuals_and_stability, beyond_attention,
  mixture_of_experts) and the root's Config calculator. The page keeps what the topic gave it: reading a card and config,
  the per-layer strips, the attention ladder, and the deltas measured across released models.
- No local training or model runs: the subject is configs; "measured" means a script parsed configs on the Mac.
- The running example (the tiny GPT) appears as one row of the gallery, decoded by the same code, rather than as a lab.

## 2026-10-23 pilot: one owner per concept
Attention mechanisms now have one owner, Attention variants, and whole-model KV-cache sizing has one, Long context (teaching contract, "one owner per concept"). This page repeated both, so:
- **Moved to Attention variants:** section 5's seven-design attention ladder animation (`25_js_ag_ladder.js`, removed) and its per-layer 128K numbers; its hero figure now carries what each variant leaves behind. Section 5 is now one paragraph, "Seven answers to one question", that names the answers and links the owners (Attention variants; Beyond attention for the recurrent ones). The Motif 3 "field name as a cache design" mistake (530 KiB per token) is carried there too; Motif's correction in section 1 stays here.
- **Moved to Long context:** the Cache at context tab (`33_tab_ctx.html`, `33_js_ag_ctx.js`, removed): the memory-per-request formula, the one-request animation, the compare-models plot and its defaults (Gemma 3 27B 10.41 GiB, gpt-oss-120b 4.50 GiB, Qwen3-Next's 72 MiB state). Links that pointed at `#t-ctx` now point at the KV-cache calculator (`#t-kv`) on Long context.
- **Kept here:** the ratio-count surveys, section 7's window counts and the Llama 4 chunk drill (with a link added for the mechanism), the corrections of the gallery's figures, the Gemma 3 placement sentence in section 4 (it explains the strips).
- `src/ledger.json` lists only the removed units with the key string that proves the owner carries each (`python3 html_utils/ledger.py check`: problems 0).
- Also: animations no longer autoplay (`21_js_rd_common.js` replaced from the skill template; the same autoplay start removed from `anim` in `23_js_ag_1core.js`, used by the Decode a config tab); the tab script opens a tab named in the URL hash; the header reads "Reading: 30 min, plus 3 in closed details.", measured with `html_utils/audit_pages.mjs` (it counts script-rendered text, so it is set by hand; the build's own counter, which does not, gives 22 and 4).
- Flagged then, fixed in the rebuild below: the stale TypeError note on Nemotron configs.
- Length: the Reading tab stays at 30 minutes of core text (most of the ladder's words were step captions shown one at a time), the page loses the Cache at context tab (about 3 minutes) and 32 KB. What left is carried by the owners; what stays is this page's own survey of released configs. Side effect to fix in the full rebuild: the ladder was the Reading tab's only SVG figure, so the audit now counts no inline visual there (the strips and tables are HTML).


## 2026-10-23 rebuild to the teaching contract
Owns the survey of released architectures: which model made which design choice, the ratio counts, and the corrections of the gallery's figures. Mechanisms are named, counted and linked to their owners (Attention variants, Long context, Beyond attention, Mixture of experts, Positional Encodings, Normalisation), never taught here.

- **Top**: the core idea in one sentence; a hero matrix (`25_js_ag_figs.js`, `#ag-hero`): 14 models from Llama 3.1 8B to Kimi K3 by cache entry, windowed / linear / sparse layers, experts, shared expert, dense prefix, position, KV on the card and held at 131K, with the 2026 counts as its bottom row; "You need" (links to every owner); new terms; the census by year redrawn as one SVG. The old delta table is a closed reference block.
- **Visuals for the cross-model patterns, inline beside each claim** (all new, all derived from `window.AGD`, every number in a static caption checked by `checks/check_data.py`): the six gallery mismatches as a dumbbell (section 1); the KV-per-token spread by year with medians (5); the windowed models, card against held, as a dumbbell replacing the HTML bars (6); Kimi Linear's published ratio ablation above the released hybrids at their own ratios, two panels, two sources (7); active share against total parameters for every 2025 to 2026 MoE model (8); config layers against caches per token for the stack-shape cases (10).
- **Moved to closed blocks**: the per-model hybrid and MoE tables, the decoder code excerpt, the transformers check excerpt and its 49 uncheckable configs, the looped-model research, four design questions, and the dense-prefix rationale (flagged unsourced, pointed at Mixture of experts).
- **Common mistakes removed as a section**: the unique ones folded into the core (sparse attention does not shrink the cache, section 5; hybrids are not cache-free, 7; two active counts, 2; recompute a curated table, 1); the rest restated the core (fat).
- **Fixed**: section 11 now says the root Config calculator agrees on 42 of 46 models (210 numbers) and rejects the 4 Nemotron 3 configs with an explicit "not modelled here" error (re-run 2026-10-23; `out/cc_agree.json` refreshed). `check_data.py` claims updated (stale ones for the removed Cache tab dropped, 13 added for the new captions); `check_controls.mjs` no longer refers to the removed Cache tab or ladder, and checks for autoplay with and without reduced motion.
- The `21_js_rd_common.js` and `99_js_tabs.js` templates were already in place from the pilot (storage key `ag-tab`); the Decode tab's own animation controller starts paused.
- Sections renumbered (0 to 12): the "Seven answers" paragraph merged into the strips section; position and norms merged into one section.

### Length judgement
| | Before | After |
|---|---|---|
| Reading, core (`audit_pages.mjs`, 230 wpm) | 29.6 min | 22.4 min |
| Reading, closed details | 2.9 min | 8.5 min |
| Decode a config / Compare architectures / Further reading | 4.0 / 16.8 / 3.3 min | 4.0 / 16.8 / 3.4 min |
| Visuals drawn in Reading | 0 | 8 |

22 minutes is right for a survey of 105 configs: every core unit is a count, a ratio, a real model's arithmetic or a correction this page owns, and about a quarter of the core words are captions that carry the numbers the figures draw. What made the old page long (per-model tables, code, an interview block, mistakes restating the core) is now closed or cut as fat. The Compare tab's 16.8 minutes is a 113-row lookup table, used, not read. The header is set by hand from the audit (the build's own counter skips script-rendered text and gives 20 and 5).

### Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
273 units: core 196, depth 29, fat 38 (each with a `note`), owned 10. 249 drafted from the pre-rebuild page by `ledger.py init`; 12 added by hand for the script-drawn figures and tables (keys in their static titles); 12 carried from the pilot (moved to Attention variants and Long context then, keys verified there).

### Topic close (2026-10-23)
The root's Config calculator now models Nemotron 3's MoE layers, so `checks/cc_agree.mjs` agrees on all 46 models (230 numbers); section 11's text and `check_data.py` say so. The dense-prefix block in section 12 now quotes the published reason (DeepSeekMoE, arXiv 2401.06066, section 5.1.2), which Mixture of experts also carries in its design-choices table. Sibling reading times in Further reading match each header; section 11 (not 12) of the root is where the config misreadings are worked.

## 2026-11-09: split layout, six 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js` (key `ag-tab`) and `build.sh` (C-locale part order, `02_split.html` after `01_head.html`, the em-dash test written as bytes). The build's own reading-time counter is gone with the old `build.sh`; the header is set by hand from `html_utils/audit_pages.mjs`.
- **Six stages**, one scene file each on `40_js_sc0kit.js` (`AGS`: per-step tweens, labels that hand over at mid-transition, the strip colours of the 2D figures, a seeded generator for the one illustrative choice). Every number comes from `window.AG` (the decoded configs) through the page's own `AG.cache` and `AG.stateB`; each has an `ol.sx` step list and no per-step caption:
  - Fig. 1 `stg-hero` (5 steps, `41_js_sc_hero.js`): Llama 3.1 8B, DeepSeek V3, Gemma 3 27B, Qwen3-Next 80B and Kimi K3 as towers, one slab per layer, footprint proportional to the bytes the layer keeps per token (so volume is the cache per token); Gemma's windowed slabs shrink to their 131,072-token share, linear slabs are hollow; flows: one token's entries going up. New hero; the 14-model matrix is now Fig. 2 beside its explanation.
  - Fig. 6 `stg-store` (4, `42_js_sc_store.js`): six models as rows of per-layer boxes (height the bytes per token), first one layer, then every layer that grows, then the spread from above, then DeepSeek V3.2's indexer keys on V3's entries. New.
  - Fig. 8 `stg-win` (5, `43_js_sc_win.js`): one request, layers by tokens held; Gemma 3 27B at 1,024, 8,192 and 131,072 tokens (T tweened in log steps, the window band), then gpt-oss-120b and Gemma 4 31B, with the sums from `AG.cache`. New.
  - Fig. 10 `stg-lin` (4, `44_js_sc_lin.js`): a hybrid's fixed state (hollow) against its growing cache on one byte scale; Kimi K3 at 4,096 tokens, at its crossover (about 15,700) and at 131,072, then Nemotron 3 Super (20,480). New. (Qwen3.5's crossover stays the predict question.)
  - Fig. 12 `stg-moe` (5, `45_js_sc_moe.js`): one FFN layer, dense (Llama 3.1 8B), then gpt-oss-120b, DeepSeek V3 and Kimi K3 as expert grids with k lit and the shared experts beside, then six tokens on DeepSeek V3. Which experts light is illustrative (seeded), said in the step and on the figure. New.
  - Fig. 14 `stg-stack` (5, `46_js_sc_stack.js`): five ordinary stacks to scale (layers by hidden size), Ouro's four passes, Gemma 4 E2B's shared layers, LongCat-Flash-Lite's two sublayers, then config layers against caches for the five cases. Replaces the 2D bars (`ag-stack`, removed from `25_js_ag_figs.js`). The Gemma 4 arrows follow transformers' `modeling_gemma4.py` (the last unshared layer of each type keeps the keys and values its shared layers read; read in 5.17.0, the version installed locally, while the page's other checks cite 5.20.1).
- **2D kept, each in a split** (text left, card right in `.s3side`): the matrix and the census (Fig. 2, 3; the matrix drops its dense-first and held-at-131K columns when its column is under 820 px), the mismatch dumbbell (4), the 12 strips (5), the KV spread (7), the windows dumbbell (9), the ratio ablation (11), the active share (13). They are tables, log axes, scatters and dot plots, which read best flat. Full width: sections 2, 3, 9, 11, 12 (no visual), the per-layer table of section 5 and every closed block.
- **Decode a config**: the layer walk sits in a split with its explanation and the predict question; it is a widget under the long-replay rule (up to 94 frames, the reader picks the model): no autoplay, no step list, it opens on its last frame (the totals). **Compare architectures**: the scatter in a split with its explanation; the table and the diff stay full width (a lookup).
- Sections 0, 5, 6, 7, 8 and 10 gained a second section id (`ag-s0b`, `ag-s5b`, ...) where one section now has a stage and a figure in two splits. The correction colour is named orange (it was called red; `--bad` is orange on this page).
- `check_stages.mjs` (new, adapted from Families and objectives'): the six stages play in view, step to the end with one list item per step, stop off screen, never move under reduced motion; the Decode walk never plays and opens on its last frame; splits are two columns at 1400 px and one below 1100; about 75 numbers the step lists write are recomputed from `window.AG`. `checks/check_controls.mjs`: comments updated (its no-autoplay assertion is about the Decode widget, which still must not play), the removed `ag-stack` shot dropped.
- **Real images**: none added; the gallery's figures are on its site with no stated licence (the repository's Apache 2.0 covers `models.yml`, which holds no images). The page had no images before either.

### Length judgement (2026-11-09)
| | Before (audit 2026-11-09, before this pass) | After |
|---|---|---|
| Reading, core (230 words a minute) | 5,145 words, 22.4 min | 6,532 words, 28.4 min |
| Reading, closed details | 1,985 words, 8.6 min | 1,985 words, 8.6 min |
| Decode a config / Compare / Further reading | 4.0 / 16.8 / 3.6 min | 4.3 / 17.1 / 3.6 min |
| Visuals counted in Reading | 8 | 13 (6 stages, 7 charts; the matrix and the strips are not counted by the audit) |

The added words are the 28 step-list items that explain the six stages; where a list took over a paragraph's numbers (sections 5, 10), the paragraph went into the list rather than staying beside it. 28 minutes is right because each stage carries one delta this page owns, as released models chose it, and its step list is the explanation the figure needs; nothing was cut.

### Knowledge ledger (2026-11-09; `python3 html_utils/ledger.py check`: problems 0)
279 units: core 202, depth 29, fat 38, owned 10. Six core units added for the six stages (keys in their step lists); units 245 and 246 (the reading times quoted in Further reading) re-keyed on the words before the time; notes on 262, 264, 266, 268, 269, 271 and 273 record where each figure now sits.
