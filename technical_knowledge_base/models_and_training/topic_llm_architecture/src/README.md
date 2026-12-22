# Source of "Topic: llm-architecture"

Root of the topic (storage key `la-tab`). Built 2026-10-18 to 2026-10-19 by a team of tab agents; rebuilt on 2026-10-23 as the pilot root of the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`), editing only, no new runs.

## 2026-12-22: rebuilt as lesson 0 of the course, "One sentence through a whole model"

The page's heading is the lesson's; the `<title>` and the manifest keep "Topic: llm-architecture". Plan: `lesson_plan.md`; figures: `viz_ideas.md`.

**Reading tab** (`20_read_a` to `20_read_e`, `22_js_l0_data.js`, `23_js_l0.js`): six sections, about 18 min plus 4 in closed asides (230 words a minute). The older page's helper `21_js_rd_common.js` and tab script `99_js_tabs.js` are the versions of the inference root: figures can render in either tab, and an old anchor (`#rd-s7`) opens the tab that holds it. The course's world drawings are not included: no figure here uses them.

**Data** (`lesson0/`): `run_robin.py`, `run_guest.py`, `pushes.py` (each under a minute or two on one RTX 5090, float32, through `gpu1.sh`), `lens.py` (the plain lens and the fitted translator), `toy.py`, then `make_l0_data.py`. `explore.py` was used to choose the sentence. Checks: `check_l0_data.py` (prose against the outputs), `render_check.mjs` (every figure drawn without a browser at three widths).
After review round 1: `heads.py` (heads stopped one at a time, and both push totals in contexts without throwing) and `guest_paris.py` (the guest's facts through the translator).
Two corrections it brought: head 8 of block 5 has the largest weight on "bone" of all 64, yet stopping its look raises the named thing in 16 of 16 (bone 0.45 to 0.65), while head 4 of block 8 helps it most (0.45 to 0.21; under 0.02 of difference for six of the 16 things); and the feed-forward lean towards "ball" is there without throwing too (bone: -4.25 here, -3.54 after "ate the", -1.77 over 200 other openings), so only the attention half is about this sentence.
Results worth keeping: after block 6 the lens's first guess is " ball" for all 16 things put in the sentence, and at the end the named thing is first in 8 and second in 8; attention's additions sum in favour of the named thing and the feed-forward additions in favour of " ball" in all 16; plain-lens agreement with the final guess halfway is 40% on robin and 0.3% on the guest, 50% and 36% with a translator (21% on the guest before any block has run). Turning a whole kind of layer off in the trained robin (loss 1.285 to 6.63 or 11.20) is in `out/robin.json` but not on the page: robin was never trained that way, so the size means little.

**Advanced tab** (`30_tab_adv_0`, `a` to `h`, `z`; `30_js_adv_1wt`, `2ui`, `3map`): the older Reading tab, moved whole, 26 min plus 13. All its anchors are unchanged. Ledger: 986 units, core 557, depth 175, owned 168, fat 86, problems 0 (units of the old Reading tab now say `t-adv`).

**Corrected on the way**: (1) giant activations are no longer said to cause attention sinks (Advanced section 7, Inside sections 4, 5 and its interview answer): Sun et al. 2026 (2603.05498) separate the two by removing pre-norm, Chen et al. 2026 (2603.17771) argue that sinks come first; (2) the key-value-memory sentence of Advanced section 6 carries its counter-evidence (Niu et al. 2024, Chughtai et al. 2024). Read from the abstracts, not the full papers. 

**Where each older part should finally live** (nothing has moved yet beyond the tab):
| Part | Final home |
|---|---|
| Advanced: the map, section 1 (Fig. 1, comparison table) | the page read last |
| 2 Tokens | lesson 1 |
| 3 The block and its stream (weights per block) | lesson 4; the bars also suit lesson 3 |
| 4 The sequence mixer and the four levers on the cache | the page read last; the variants to lesson 6, sinks to lesson 2, the fixed state to lesson 9 |
| 5 Position | lesson 5 |
| 6 Feed-forward and mixture of experts | lessons 3 and 8 |
| 7 Norms, massive activations | lesson 4 |
| 8 Arithmetic, 11 Reading a config, 12 Choosing, the optional block | the page read last |
| 9 Long context | lesson 7 |
| 10 Families | lesson 11 |
| Child pages | replaced by the course list once every child is rebuilt |
| Block lab | lesson 2 (its walk), FLOPs to the page read last |
| Config calculator, Architecture map | the page read last |
| Inside a real model | lesson 12; its sinks before and after to lesson 2 |

## 2026-11-10: split layout, one 3D stage (renderer v2), the motion rules (layout rollout)

Method: `.claude/skills/explainer-page/orchestration/briefs/rebuild-page.md`, after all ten children were rebuilt in the same rollout (none edited here). Copied unchanged from the templates: `build.sh` (writes the em-dash test as bytes; the old one held a literal em-dash), `parts/02_split.html`, `parts/25_js_s3.js` (renderer v2), `parts/21_js_rd_common.js`, `parts/05z_errbox.js.html`, `parts/99_js_tabs.js` (key `la-tab`). `parts/22_js_rd_hero.js` (the 2D hero map) is retired, git history keeps it: Fig. 1 replaces it. `block/out/trace_ref_baseline_s1500.json` (read by The transformer from zero's build) and `parts/33_js_cc_1core.js` (read by three children's builds) are untouched.

**Reading tab** (anchors `rd-s0` to `rd-s12`, `rd-more-depth`, `rd-kids`, `rd-wt` unchanged; `rd-hero` is now the id of the first split; new `rd-s1t` holds the section 1 table):
| Section | Layout | Visual | Step list |
|---|---|---|---|
| The idea (`rd-s0`) and 1. The decoder in one screen (`rd-s1`) | split (one left column for both) | **3D stage Fig. 1 `stg-map`** (`parts/26_js_sc_map.js`), replacing the 2D hero map | yes, 8 items (`sx-map`), each naming and linking the owning child figure |
| 1, the table (`rd-s1t`) | full width | table | no |
| 2. Tokens in, a distribution out | full width | none; links Tokenizers Fig. 1 and The transformer from zero Figs. 2, 6 | no |
| 3. The block and its residual stream | split | 2D figure `rd-wt` (weights per block), right column, static | no |
| 4 to 12 | full width | tables; each Go-deeper note now links the child figures that draw the section (Attention variants Figs. 2 to 5, Beyond attention Fig. 1, Positional Encodings Figs. 4, 6, Mixture of experts Figs. 2, 3, Normalisation Figs. 2, 3, 5, the gallery Figs. 1, 14, Long context Figs. 1, 2, 4, Families and objectives Figs. 2, 6, 7) | no |
| Depth, child pages | full width | cards; times as each child's header states on 2026-11-10 | no |

**Fig. 1, `stg-map`.** One Llama 3.1 8B decoder block as glass plates on its residual stream, tokens in and a distribution out, the camera moving in close per step: tokens and the embedding table; the stream and its two RMSNorms with the read and add-back flows; W<sub>q</sub>, W<sub>k</sub>, W<sub>v</sub>, W<sub>o</sub> with the RoPE dials; the KV cache growing as bricks while the query reads them; the fixed state that replaces it; the SwiGLU plates cut into experts with a router; the block repeated 32 times; the final norm, unembedding and softmax. Every plate is d = 4,096 tall and as deep as its other side, to scale, so the FFN's 81% shows as plate area; the two vocabulary tables are drawn shortened (11 times), said on the figure. All numbers are computed in the scene from the Llama 3.1 8B config that sections 2 and 3 cite (525.3M per table, 41.9M attention, 176.2M FFN, 218.1M per block, 8.03B total, 128 KiB of cache per token and 16 GiB at 128K, the last two derived with the formula in the step) and exposed as `window.LAM`; `check_stages.mjs` compares them with the step list. Illustrative and labelled so: the four words, the 12 cache bricks, the fixed state's size, 8 experts with 2 chosen, the probability bars' heights. Owner labels sit at the top of each close view; on phones the long labels shorten or hide and the step list names the parts.

**Kept 2D, and why**: the comparison tables (a table is the comparison), the weights-per-block bars (a share is a number on an axis), every other section (definitions with a link to the child figure that draws the mechanism; a second root stage would redraw a child's).

**Other tabs** stay full width (reader-driven tools; internals unchanged). Motion rules: the Architecture map's eras stepper (`35_js_am_1core.js`, 9 steps) now opens on the 2018 block and plays once at least half in view, 4.6 s a step, pauses off screen, stops for good on any control (its Jump buttons included) or at the last step, never under reduced motion; a model switch restarts and replays it. The long replays are widgets that never play by themselves: the Block lab walk (14 steps, `RD.anim` with `auto:false`), the Pythia checkpoints (14) and window blocks (32) in Inside a real model (`34_js_in_1core.js`, unchanged), the map's timeline (31 quarters, `auto:false`, opens on the latest). They keep their in-card captions; no step lists on the left.

**Length** (230 words a minute, `html_utils/audit_pages.mjs`): Reading 22.7 core + 12.7 closed before, 25.9 + 12.7 after (header 26 + 13). The rise is Fig. 1's step list (it replaces the old hero's caption and adds the shapes and owners part by part) and the links to the children's figures; still a map, nothing re-taught. Other tabs: Block lab 14.5 + 3.9, Config calculator 13.4 + 10.7, Inside 23.7 + 2.3, Architecture map 14.1 + 1.3, Further reading 4.8 (unchanged but for one map sentence).

**Ledger**: 984 units, core 555, depth 175, owned 168, fat 86, volatile 0; problems 0 (10 before). Re-keyed to the rebuilt Attention variants: 470, 472, 473, 474, 481, 482, 498, 504, 559, 959 (unit 474's 64-token window keeping a quarter of a 256-token cache is not stated on that page; its GQA half is). Re-keyed off minutes: 948, 952, 955; re-keyed to the map tab's new instruction: 867. The step list's numbers are checked by `check_stages.mjs` rather than by ledger units.

**Checks (2026-11-10)**: `sh html_utils/checkpage.sh`: tabs 6, emdash 0, errbox 1, clipped 0, fail=0. `node src/check_stages.mjs <shots>` (new; at 1400 light, 920 light, 390 dark and reduced motion): Fig. 1 plays in view, 8 steps with 8 list items, reaches its last step, a list click holds, no redraws off screen, its numbers match `window.LAM`; the eras stepper plays in view and stops on a control; the four widgets never play by themselves; both Reading splits two columns at 1400 and one below 1100; no errors, NaN, undefined or sideways scroll in any tab; privacy (login name looked up at run time and matched case-sensitively, hostname, IP addresses, local paths) over this root's own files: problems 0. `src/check_controls.mjs` (its never-autoplay assertion now covers only the four widgets), `block/check_controls.mjs`, `calc/check_controls.mjs` (made to skip the KV controls that left on 2026-10-23; it had failed since then), `map/check_controls.mjs`, `inside/check_in.mjs`, `calc/check_js_equals_py.mjs` (45 configs, 0 differences): clean. Stale and not rerun: `read/check_read.mjs` (drives the Reading animations retired on 2026-10-23; `check_stages.mjs` covers the Reading tab) and `read/check_data.py` (asserts the retired `window.RDL` fills).

## Build and check
- `sh build.sh` writes `../index.html` from `parts/` (unchanged script). `parts/33_js_cc_1core.js` is also read by the Attention variants, Beyond attention and Mixture of experts children's builds: keep its path and API.
- `sh html_utils/checkpage.sh <this page>`: tabs 6, emdash 0, errbox 1, clipped 0, fail=0 (2026-10-23).
- `node <this page>/src/check_controls.mjs <this page>/index.html` (from the repository root): every tab at 390 px dark and 920 px light, scrolled through (nothing may start playing), every button, range and select moved; clean on 2026-10-23.
- `python3 html_utils/ledger.py check <this page>`: problems 0.

## Tabs and parts
| Tab | Parts | Decision on 2026-10-23, and why |
|---|---|---|
| Reading `t-read` | `20_read.html` (opener, CSS, nav), `20_read_a` (core idea, hero, you need, new terms, section 1) to `20_read_h` (child cards), `20_read_z`; JS `21_js_rd_common.js` (the skill template: never autoplays), `22_js_rd_hero.js` (hero), `23_js_rd_wt.js` (section 3 figure), `24_js_rd_ui.js` (predict reveal, tables as cards on phones) | Rewritten as a map (below). |
| Block lab `t-block` | `31_*` | **Kept.** It is the one lab that spans several children: one real token through a whole block (norms, attention, position, FFN) with recorded vectors for six real models, and FLOPs per operation against context. Its pre- against post-norm section (`31_js_bl_4norm.js` and the old `31_tab_block_c.html`, retired to `retired/parts/` and deleted from the tree the same day, in git history; `31_tab_block_c.html` now holds the one-paragraph link) and its interview answer were retired on 2026-10-23 at the topic close: Normalisation, residuals and stability carries every unit in its section 2 (ledger keys 5.1e-7, 2.138, 65.8, "a 24-layer version"); section 5 is now one paragraph and a link. The runs and traces stay in `src/block/out`, which that child's checks read. |
| Attention lab `t-attn` | moved to `retired/parts/32_*`, then deleted the same day (commit bc10a299b; in git history) | **Removed.** Every unit is now carried by Attention variants (mechanisms, four caches, trained variants, ablations, decode timing, windows and sinks, sparse attention, mistakes, interview) or Long context (the KV calculator); keys checked by the ledger. Links now point to `{{Attention variants|n:3fd5c17b0d0d8120859ecc2d0236e846}}` and the `#t-kv` tab of Long context. Scripts and outputs stay in `src/attn/`. |
| Config calculator `t-calc` | `33_*` (the dense-vs-MoE stepper `33_js_cc_3moe.js` retired on 2026-10-23 and deleted, in git history: Mixture of experts section 1 carries it) | **Kept, without its KV parts.** Parameters, active parameters, weight memory, decode and prefill FLOPs and decode intensity for any config, checked against stored tensor counts, are whole-model arithmetic that spans every child, and no child does them. Removed: the two KV tiles, the KV formula block and the context sweep of cache against weights (owned by Long context's calculator, which runs the same `calc.py`); a short section links there. **Since 2026-10-23** the core models Nemotron 3's MoE layers (two-matrix squared-ReLU experts, a non-gated shared expert, the latent projections of Super and Ultra; MTP layers not counted) instead of refusing them: `calc/check_nemotron3.py` shows Nano 30B-A3B equal to the Hub's stored-tensor count (31,577,937,344) and Super 120B-A12B equal to it once its one MTP layer is added (123,611,012,096); JS equals Python on all five Nemotron 3 configs; the gallery child's `cc_agree.mjs` now agrees on 46 of 46. |
| Inside a real model `t-inside` | `34_*` | **Kept.** It spans attention (maps, induction heads, sinks), norms (massive activations) and the output (logit lens) on one real model; no child owns interpretability of a whole model. Its sink before/after is Attention variants' mechanism and is listed for that page. |
| Architecture map `t-map` | `35_*` | **Kept.** A root-owned model map: every model from GPT-2 to 2026 on the axes of the Reading tab, with a timeline and a picker. |
| Further reading `t-more` | `39_tab_more.html` | Kept; tab list and child times updated (measured). |

All three kept step controllers that used to play on first view (`33_js_cc_2ui.js`, `34_js_in_1core.js`, `35_js_am_1core.js`) now wait for play or a step; the Block lab uses the template `RD.anim`.

## What changed in the Reading tab
- **Top**: the core idea in one sentence, then a hero figure: the decoder block as a static annotated SVG, each part a link to the child page that owns it (tokenizer, norms, the sequence mixer with position, KV cache and the fixed-state alternative as separate chips, FFN or MoE, the output and objective), drawn at the measured width; "You need"; six new terms.
- **One screen**: the comparison table with an Owner column instead of section numbers; the mixer now has two rows (attention variant; attention or a fixed state) and a row for context and its cache.
- **One short section per part**, each with the distinction that only shows across children: vocabulary size (tokens against cache), the FFN holding four fifths of the weights (new static figure: why MoE targets the FFN and attention design targets the cache), the **four levers on the cache** (smaller entry, sparse reads, fewer tokens, fewer layers with a cache) as one table with storage against reads and the owning page, total against active parameters, the three logs for a loss spike, the four long-context walls with owner and check, families, reading a config, choosing.
- **Re-derivations removed**: the per-variant cache table at one shape, the MoE dense-vs-MoE animation and the attention-vs-recurrent animation (owned and drawn by Mixture of experts and Beyond attention), the attention-variant mechanism prose (Attention variants), the 70B cache predict (Long context sizes it), the interview block (answers restated sections; the two that added something, tensor parallelism of MQA and GQA and the 128K design, are kept in closed blocks).
- **Measured and per-model evidence** that is not needed on first read sits in closed blocks per section (2026 configs on the levers, published and measured costs, MoE and norm runs, effective context runs, MTP, width and depth, checkpoint checks, lab failures, the running example and the labels).
- **No script-filled prose.** The old `data-rd` fills (`22_js_rd_data.js`, written by `src/read/make_read_data.py`) are now static HTML, so the ledger can see them; `src/read/` keeps the scripts and `derive.py` for provenance, and git history the old parts (`retired/parts/` was deleted on 2026-10-23, commit bc10a299b).

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 37.5 min | 22.1 min |
| Reading, closed details | 5.1 min | 14.0 min |
| Block lab | 18.5 + 4.2 | 18.5 + 4.2 |
| Attention lab | 29.7 + 9.3 | removed |
| Config calculator | 15.4 + 10.6 | 14.1 + 10.6 |
| Inside a real model | 23.7 + 2.3 | 23.7 + 2.3 |
| Architecture map | 14.3 + 1.3 | 14.3 + 1.3 |
| Further reading | 4.6 | 4.6 |
| Visuals drawn in Reading | 3 (two animations owned by children, one chart) | 2 (hero map, weights split) |

Why about 22 minutes is right: the core is now only what a map needs, the definitions used to read the comparisons (attention, the KV cache formula, prefill and decode, SwiGLU, total and active, pre-norm, RoPE) and seven cross-child tables or distinctions (one screen, four levers, four walls, families, config fields, choosing, plus the weights split); every mechanism is one orienting sentence and a link. It is longer than a pure index because it defines the terms each comparison needs, which no single child does. Shorter would mean dropping a definition the comparisons rely on; the remaining depth is closed.

## Knowledge ledger (`ledger.json`)
984 units: core 591, depth 190, owned 120 (Attention variants 84, Long context 17, Mixture of experts 7, LLM architecture gallery 5, Normalisation 2, Tokenizers 2, Positional Encodings 2, Beyond attention 1), fat 83, volatile 0; problems 0. 958 were drafted by `ledger.py init` from the page as built before the rebuild; 26 were added by hand for script-rendered text (the old `data-rd` fills, the Attention lab's and the calculator's script-written tables), with the owners' key strings. Units of the unchanged tabs keep their own text as key. Fat units carry a `note` (headings, wind-ups, stale child times, TODO placeholders whose content was added as hand units, navigation of the retired lab, run provenance of the retired lab whose scripts stay in `src/attn/`). Keys were found by script (numbers first, then a phrase of at least four words) and the residue labelled by hand; some owned keys are deliberately the owner's own headline string for the section that absorbed the unit, so they prove the section exists rather than every sentence.

## The topic close (2026-10-23)
After the ten children were rebuilt: the Block lab's pre/post-norm section, the calculator's dense twin and the Reading tab's closed MoE, norm and fixed-state measurements were replaced by one sentence and a link to Normalisation (section 2), Mixture of experts (sections 1 to 6) and Beyond attention (sections 8 and 9); their ledger units are `owned:` with keys checked on those pages. Child cards and Further reading carry each child's current title and the reading time its header states. Root times measured with `html_utils/audit_pages.mjs`: Reading 23 + 13 (was 22 + 14; the cards grew, the closed blocks shrank), Block lab 15 + 4 (was 19 + 4), Config calculator 13 + 11 (was 14 + 11). Ledger after the close: 984 units, core 555, depth 175, owned 168, fat 86, problems 0. `src/read/check_data.py` still asserts the retired `window.RDL` fills and fails since the pilot; the Reading tab's numbers are static HTML checked by the ledger.

## For the children's rebuilds
- Attention variants: Inside a real model's sink before/after on long stories (3.36 against 1.62, 1.81 with the first token kept) is also on that page; the Inside tab keeps the maps.
