# Speculative decoding: sources and how to rebuild

Child page of Topic: inference-and-serving. A new page (no old Notion text). Built 2026-10-08.

## Rebuilt as lesson 10 (2026-12-22, from-zero course)
Row 10 of the inference and serving course (`../../src/course.md`), rebuilt in place; plan in `lesson_plan.md`. **Everything below this section describes the earlier page, which is now the Advanced tab** (A0 to A8; old "Reading section n" = A n, the opening = A0).

**What changed**
- New Reading tab (`parts/20_read_a` to `_e`): opening with a puzzle in three measurements, 7 core ideas (the verification pass; greedy draft and verify; accept or resample; tokens per pass; n-gram lookup and a draft model; EAGLE-3 and multi-token prediction; the crossover), a summary with a choosing table. All numbers from the desk (Qwen2.5-7B-Instruct bf16, one RTX 5090).
- The earlier Reading moved whole to Advanced (`parts/30_tab_adv_a` to `_e`), each section opening with the lesson section it extends. Corrected there: acceptance length is defined once (the target's own token included; A7 counts accepted guesses only and says so); the H100 model's 3.44 ms explained (9.08 GB file + 0.13 GB of KV at 80% of 3.35 TB/s; it overcounts the input table by about 0.4 ms); one-paper 2026 results in closed asides; engine matrix re-read on 2026-12-22 (vLLM v0.35.0, SGLang v1.0.1, llama.cpp b13525). New closed block at the end of A8: common questions, short answers (restores the interview answers the 2026-10-23 rebuild had labelled fat).
- Re-measured, not taken from the plan: every served figure (the plan's 3.5 times on *edit* and 1.7 on *chat* came from the world's one-run probe).

**Scripts (`code/`) and runs (`runs/`)**
| Script | GPU | Writes | What |
|---|---|---|---|
| `sd_loop.py` | yes | `sd_pass`, `sd_greedy`, `sd_sampled`, `sd_alpha`, `sd_exact`, `sd_exact_big` | the hand-written loop (`speculate` is the code on the page) in PyTorch/transformers, eager: pass times, 16 + 16 prompts at k = 1 to 8, acceptance by three rules, the counting test |
| `sd_align.py` | no | (big, outside the repo) | the 0.5B with its token table padded from 151,936 to 152,064 rows, for vLLM |
| `sd_vllm.py` | yes | `sd_refuse`, `sd_vllm_*`, `sd_exact_*` | vLLM 0.35.0 with each drafter; configurations in its docstring |
| `sd_lookup.py` | no | `sd_lookup` | n-gram lookup by hand on the two recorded answers |
| `sd_numbers.py` | no | `out/l10.json`, `parts/22_js_l10_data.js` | every number the Reading tab prints (`@@key@@`); an unknown key stops the build (`SD_DEV=1 bash build.sh` marks it instead) |

GPU work ran under the bench lock (`../../src/world/gpu.sh inf-l10 ...`), one job at a time.

**The counting test's follow-up.** In `sd_exact.json` the main rule (standard) got p = 0.016 with 40,000 openings. One follow-up was fixed before it was run (a new seed, 200,000 openings, the control and the standard rule only: `exact_big`); both results are on the page.

**Length.** Before: Reading 36 min core + 8 closed (8,241 + 1,832 words), Drafters measured 5. After: Reading 29 + 13, Advanced 34 + 14, Drafters measured 5 (`set_times.py` writes the times). 29 minutes for 7 ideas is right for the course (its lessons run 32 to 45): each idea has one worked case, one measurement, one picture; proofs, vocabularies, the test's method and engine details sit in closed asides.

**Ledger.** 342 units: core 9, depth 301 (now in Advanced or Drafters measured), volatile 10, fat 22 (navigation, headings, animation labels, old tab descriptions). 30 units labelled fat in 2026-10 (interview answers, common mistakes) are back in A8's closed block.

**Findings worth knowing**
- One user, 4 guesses, against no guesses: lookup 3.04 (*edit*) and 1.10 (*chat*), the 0.5B 2.74 and 1.63, EAGLE-3 2.04 and 1.70. The same 0.5B pair gives 0.82 on *chat* in the eager hand loop: its draft pass is 5.50 ms there.
- On *chat* every drafter is below plain at 64 users (0.91, 0.81, 0.51) and at 256 (0.61, 0.51, 0.31); on *edit* the 0.5B still breaks even at 256 (1.03).
- Tokens a pass does not depend on the load; the step's price does.

**Checks (2026-12-22, full build).** term_order 0 problems, checkpage fail=0 emdash 0 errbox 1 buddy 1 clipped 0, ledger problems 0, check_ui OK, check_stages problems 0, check_data and recompute bad=0. `verify_layout.mjs` lists 3 problems, all the AI buddy's failed fetch of kb_index.json on file:// (published lesson 9 lists the same three).

## Review round 1 (2026-12-22)
Cold read: section 6 at 3, the others 4 or 5; expert check: method, formulas and desk numbers right, five corrections. No GPU run was needed.
- **Section 6 rewritten**: one round of the head, guess by guess, read from vLLM's `llama_eagle3.py` and `target_dependent_ar/speculator.py` and from the paper's section 3.1. New `code/sd_places.py` -> `runs/sd_places.json`: the share of guesses kept at each place, from the 10-second lines of the k = 8 servers' logs (windows wholly inside one level, 57 to 96% of its rounds; the run totals agree within 2.2%). Head 54, 52, 50, 55% on *chat* and 76, 61, 50, 51% on *edit*; the 0.5B 67, 69, 70, 72 and 98, 98, 99, 98. The same script shows the head's 32,000-token list holds 96% of the tokens in the *edit* prompts, so the small vocabulary is not why it copies badly; the reason is unknown and the page says so.
- **Corrected**: the head's layers are the 2nd, 14th and 25th (the card counts from 0); the DeepSeek-V3 pair (+60%, +14%) is two setups, now only in A5 with both; T5-XXL is not too big for a card; the vLLM sampling check used top-k 50; A5 and A8 name the right Reading sections.
- **Not applied as asked**: "p and q are taken after the same temperature, top-p and top-k" is not what vLLM does (its drafter applies only the temperature, and the rule needs no match), so the page says p is taken after them and q is whatever the drafter draws from.
- **Why an answer's numbers differ**: 8,784 tokens a second at 256 users against lesson 3's 4,128 is the prompts (57 tokens against 512), on the same kernels. The 0.5B's longer step on *edit* (17.29 against 16.29 ms) is mostly the first token's time spread over 49 steps an answer in place of 84; the median gap between chunks is 16.26 against 15.94 ms.

## Review round 2 (2026-12-22)
Section 6 at 3 to 4, the rest 4 or 5. Checked before applying: the head runs over the prompt and the kept tokens with the 7B's states (`_prefill` in `target_dependent_ar/speculator.py`), and with 0 guesses it still does so once a step. Lookup's places on *edit* are now in `sd_places.json`. (A sum added to section 7 in this round was wrong and is gone, see round 3.)

## Review round 3 (2026-12-22)
Section 6 at 3 for its order alone, the rest 4 or 5.
- **Section 6 reordered**: one position (what goes in, what comes out), then the same at every earlier position (the cache), then guess 1 as the newest position, then guesses 2 to 4.
- **Section 7**: "read plus arithmetic at 166 TFLOP/s" counted the read twice (lesson 3 divides by whole steps; its decode-only run of 128 tokens takes about 14 ms where that sum says 19). The main line now gives the reason in words. The aside has the whole-step sum with the prompt tokens: 117.0 against 116.4 ms at 256 users, short at 64 (29.9 against 34.6; 12.9 against 19.2), the rest not separated. Do not teach "read plus arithmetic" as a rule.
- The schedule at 256 users is level with plain within the spread of the repeats.
- **The rule in code** now draws its guesses from q and returns `own`.

## Review round 4 (2026-12-22)
Expert: small errors only. Section 6 still at 3 after three rewordings, so material went out of its main line: the pairs, the cache and the squeezing matrix are in the aside "What is in the head's cache?", the shares by place in "How often is a guess kept at each place?". Section 7 says that a step grows well before the arithmetic sets the pace. `code/rule_toy.py` now reads the code from the page's own text and runs it.

## Final polish after round 5 (2026-12-22)
Small edits only (every section at 4 or 5). Corrected in the cache aside of section 6: outside the guessing a pair is a token the 7B has read and the next one (guesses 2 to 4 write to the cache too, and the run after the check overwrites them), and working memory also takes card room. Added in a clause each: the head puts out a vector (scores are computed from it), MTP's place in the example and its input, the head's cache room against the 0.5B's, q = 1 on the three-word table, why the crude schedule loses at 64 users, why the 0.5B's pass is slow (likely), and that a shorter plain step leaves less to win (section 4's formula, not measured).

## GPU runs of 2026-12-22, 08:04 to 09:10 (the ones paused overnight, all done)
Commands from `src/`, `export KB_SCRATCH=~/kb_data/inference/scratch`, `R="sh ../../src/world/gpu.sh inf-l10 ~/kb_data/inference/venv/bin/python"`: `$R code/sd_vllm.py sched`; `eagle_k1 eagle_k2 eagle_k3 eagle_k6 eagle_k8`; `ngram_k2 ngram_k8 ngram_k16 draft_k2 draft_k8`; `$R code/sd_loop.py exact_big`. Docker labs of another course ran on the CPU: 1-minute load average 1.4 to 13.5 on 32 threads, recorded per repeat (`load_average_1min`).
- **Controls** (added): `plain_day` and `eagle_k4_day` repeat last night's runs on three levels beside this load: medians within 0.5%. So the night's and the day's runs are compared directly.
- **Repeated for spread**: `ngram_k8` and `ngram_k16` on *edit* spread 13% and 18%; `ngram_k8_day` and `ngram_k16_day` give the same speed repeat by repeat, so the spread is the texts each repeat draws, not the machine.
- **What they changed on the page**: the crossover depends on the number of guesses (the head with 1 guess still gains 1.12 times at 64 users on *chat*, 4 guesses 0.81), so section 7 now says guess less first, then stop; the crude schedule does worse than expected exactly at 64 users (0.91), because guessing resumes whenever 63 are running; lookup with 16 guesses reaches 4.79 times on *edit*.
- **exact_big**: standard rule p = 0.79 (chi-square 1,166 for 1,206), control 0.28; the first run's 0.016 did not come back. Both are on the page.

## Shape (since the 2026-10-23 rebuild)
Teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`). Tabs: Reading, Drafters measured, Further reading.
Reading: the idea in one screen (core sentence, static hero of one step against plain decoding, You need, new terms), then
1 idle chip, 2 one step, 3 the rule, 4 tokens per step, 5 cost and the batch-size crossover, 6 drafters, 7 trees,
8 in production (knobs; engine matrix and dated developments in closed blocks).

## Evidence
All runs on an Apple M1 Pro (16-core GPU, 16 GB), shared with other agents, between 2026-10-08 and 2026-10-11 (the machine rebooted on the evening of 10-08; model files were rebuilt by the same pinned commands). Load average, and for the drafter runs free memory, recorded with every run; drafter requests slower than 5 tokens/s (the machine swapping) are excluded from timings and marked stalled.
- MLX 0.32.3, mlx-lm 0.32.0: target `Qwen3-1.7B-4bit` (mlx-community @ 3b1b1768), draft `Qwen3-0.6B-4bit`
  (converted from Qwen/Qwen3-0.6B @ c1899de2, group 64). Speculative decoding written from scratch
  (`scripts/accept.py`, `scripts/exact.py`), so every distribution and decision is visible.
- llama.cpp b11146 (Homebrew 0.5.0, commit 7fe450e19, Metal): target `Qwen3-4B-Q4_K_M.gguf` (Qwen/Qwen3-4B-GGUF @
  bc640142); drafts `Qwen3-0.6B-Q4_K_M.gguf` (quantized from unsloth BF16 @ 50968a44), EAGLE-3
  `AngelSlim/Qwen3-4B_eagle3` @ fd331e59, DFlash `z-lab/Qwen3-4B-DFlash-b16` @ b74e3a32, DSpark
  `deepseek-ai/dspark_qwen3_4b_block7` @ 3457dff1, each converted to F16 GGUF with b11146's
  `convert_hf_to_gguf.py --target-model-dir Qwen/Qwen3-4B` (@ 1cfa9a72).
- Engine source read at vLLM v0.31.0, SGLang v0.5.21, llama.cpp b11146, mlx-lm 0.32.0 (installed package);
  TensorRT-LLM v1.2.1 from GitHub at the tag. Published numbers (papers, vendor blogs, model cards) labelled by who
  measured them; extracts in a scratch research folder, every fact on the page linked to its source.

## Files
- `scripts/` (all paths come from the environment: `INF` = the scratch folder holding lock.sh, models/ and mlxenv/;
  `OUT` = a raw-results folder outside the repository):
  - MLX, from scratch: `common.py` (prompts, cached distributions), `exact.py` + `stats.py` (exactness test),
    `accept.py` (speculative decoding with KV caches; tokens per step), `floatcav.py`, `floatcav2.py` (temperature 0
    and batched verification), `dists.py` (p and q at every position), `tree.py` (chain against tree);
    `runmlx.sh` runs one of them under the shared bench lock.
  - llama.cpp: `lbench.sh` (pass-time curves), `lrun.py` + `xclient.py` (llama-server sessions under the lock, one
    at a time, pausing between sessions), `make_jobs.py` (writes `pool16.json`, `xjobs.json`, `drjobs.json`),
    `ngram_prompts.py` + `weather_module.py` (the code-editing and WikiText prompts), `dl_drafts.py` and
    `convert.sh` (draft downloads at pinned revisions and GGUF conversion).
  - `check_page.mjs`: puppeteer check of every control at 390 dark and 920 light (closed blocks opened), and (since 2026-11-12) that animations play when scrolled into view and nothing moves under reduced motion.
- `check_stages.mjs` (2026-11-12): the four 3D stages and the rule animation: autoplay on view, step lists, reduced motion, step-list numbers against the scenes, split layout.
- `results/`: compact copies of the raw results (`compact.py <raw dir>`; per-sample data reduced to test statistics;
  local paths removed).
- `build_data.py` (+ `build_drafters.py`): writes `data.json` and `parts/15_js_sd_data.js` (window.SD_DATA). Every
  number in the prose is a fact in data.json, filled into `<span data-f>`.
- `recompute.py`: recomputes the derived numbers independently and checks them against data.json;
  `check_data.py`: the page embeds data.json unchanged and every placeholder has a fact.
- `viz_ideas.md`: visuals built and rejected.

## The 2026-10-23 rebuild: what changed and why
- **Top**: the core idea in one sentence and a new static hero (`23_js_sd_hero.js`: four tokens as four target passes against one draft-and-verify step, time to scale under stated illustrative costs). The four "in one screen" cards were restatements and are gone; "You need" and a new-terms list replace the prerequisites line.
- **Lab tabs moved inline** (each explained one mechanism): the Acceptance rule lab's p-and-q widget into section 3, its alpha-coloured text into section 4, its exactness test into a closed block in section 3 (`31_js_rule.js`, now hooked to the Reading tab); the Batch crossover lab's cost model into section 5 and its measured-run table into a closed block (`32_js_x.js`). Drafters measured stays a tab (a dataset view across all drafters).
- **New**: the worked example (alpha 0.8, k 4: 1 + 0.8 + 0.64 + 0.512 + 0.4096 = 3.36 tokens per pass) and an alpha slider over tokens per pass for k = 1 to 8 with the cap (`26_js_sd_ytk.js`, derived). Section 3 now goes concrete (real p and q animation), then formula, then proof.
- **Bug fixed**: Reading 3's summary table `sd-ex-tbl` was never filled on the old page (empty table); `31_js_rule.js` now fills it.
- **Closed** (depth): the Metal kernel explanation, the exactness method, floating point at near-ties, Speedbumps, long-context drafters, the lossy-acceptance 2026 result, the engine support matrix, dated developments (volatile).
- **Deleted as fat**: the in-one-screen cards, interview answers (each restated a section; the "how to choose" answer became a Choosing paragraph in section 6, the near-tie check moved into the floating-point block), mistakes that restated the core (the two that teach, acceptance rate against length and the tokenizer requirement, are now in sections 4 and 6), pointers to removed tabs.
- **Links**: MTP training is owned by Families and objectives and linked (top and section 6, Further reading).
- **Templates**: `21_js_rd_common.js` and `99_js_tabs.js` from the skill (nothing autoplays; storage key `sd-tab`). `fill_static.py` (run by `build.sh`) writes the data.json facts into the `data-f` spans and the drafter findings into the page as static text, so the prose reads without scripts and the ledger can see the numbers. `build_data.py`: xText now points to the cost model in section 5 instead of the removed lab tab.
- **Checks**: `scripts/check_page.mjs` opens closed blocks before clicking and adds a normal-motion no-autoplay check; `shot_el.mjs` screenshots Reading elements in both themes.

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading core (230 words a minute, `html_utils/audit_pages.mjs`) | 28.9 min | 28.3 min |
| Reading closed details | 2.9 min | 7.5 min |
| Acceptance rule lab + Batch crossover lab, core | 3.5 + 2.4 min | (absorbed into Reading) |
| Drafters measured | 5.3 min | 5.3 min |
| Core total excluding Further reading | 40.1 min | 33.6 min |
| Visuals drawn in Reading | 4 | 9 (hero, pass-time curve, rule animation, tokens-per-pass slider, measured yield, server crossover, cost model, tree animation, plus the exactness bars in a closed block) |

Why about 28 minutes is right: the Reading tab now carries what three tabs did (every mechanism with its picture beside the claim), and the ledger's core units are each needed for one of the page's five questions (why checking is cheap, why the output is unchanged, how many tokens, when it pays, which drafter). Most core words are numbers with their source and the measured-against-published distinction, which this page cannot drop without misleading. What was long and optional is closed.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
325 units: core 241, depth 27, volatile 7 (the dated developments, kept in a closed block here; they belong in tech news), fat 50 (each with a note). 312 drafted by `ledger.py init`; 13 added by hand for table cells and the worked example.

## Rebuild
`python3 -I compact.py <raw runs>`, `python3 -I build_data.py`, `python3 -I recompute.py`, `sh build.sh`,
`python3 -I check_data.py`, then from the repo root `sh html_utils/checkpage.sh <this page folder>`, `node <page>/src/scripts/check_page.mjs <shots dir> full` and `python3 html_utils/ledger.py check <page>`.

2026-10-26 (final follow-up sweep): the MTP row of the drafter table adds GLM-5's acceptance length (2.76 against 2.55 for DeepSeek-V3.2) and GLM-5.2's 4.56 to 5.47, linking Zhipu: GLM. The Leviathan Table 4 recompute and the Gemma 4 drafter preset stay on the Google page, which this page links.

## The 2026-11-06 rollout (split layout, 3D stages v2), done 2026-11-12
Briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history). Templates copied unchanged: `02_split.html` (in `build.sh` after `01_head.html`, which closes `<head>`), `25_js_s3.js` (renderer v2), `21_js_rd_common.js` (autoplay on view), `99_js_tabs.js` (key `sd-tab`). `build.sh` now writes the em-dash detector's character as bytes. Removed: `23_js_sd_hero.js` (the static 2D hero) and `28_js_sd_tree.js` (the 2D chain-against-tree animation), replaced by Figs. 1 and 5. No new runs: the four scenes draw the page's own recorded data or its H100 cost model, and expose what they compute as `window.SD_STG`; `check_stages.mjs` checks every number quoted in the four step lists against it.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea | split | **3D** `stg-hero` (Fig. 1): one round on a real position (`dists.code_edit` 64 to 67), then time in target passes | yes, 6 |
| Reading | You need, terms | full width | none | no |
| Reading | 1 Idle chip | split | 2D pass-time chart (log axes) | no |
| Reading | 2 One step | split | 2D real step strip (widget, toggles) | no |
| Reading | 3 The rule, the proof | split | 2D animation (Fig. 2), two rules on the same 16 guesses, 6 grouped steps | yes, 6 + 6 (one per rule) |
| Reading | 3 The second rule | split | 2D widget: your own p and q | no |
| Reading | 3 Exactness test, temperature 0 | full width | table (bars in a closed block) | no |
| Reading | 4 Tokens per step | split | 2D slider chart | no |
| Reading | 4 Real acceptance | split | 2D alpha-coloured text (click a token) | no |
| Reading | 4 Formula against runs | split | 2D chart | no |
| Reading | 5 Cost and the crossover | split | **3D** `stg-xo` (Fig. 3): step time at B = 1, 16, 64, 256 and at long context, H100 cost model | yes, 6 |
| Reading | 5 Measured on the laptop, published results | split | 2D chart | no |
| Reading | 5 What moves the crossover | split | 2D cost-model widget | no |
| Reading | 6 Drafters | split | **3D** `stg-dr` (Fig. 4): where each drafter reads from, measured acceptance lengths | yes, 6 |
| Reading | 6 Drafter table, lossy rules, choosing | full width | table | no |
| Reading | 7 Trees | split | **3D** `stg-tree` (Fig. 5): chain against tree, tree attention mask, means over 171 positions; four examples | yes, 6 |
| Reading | 8 In production | full width | knob grid, tables in closed blocks | no |
| Drafters measured | notes and findings | split | 2D table and bars (right) | no |
| Further reading | | unchanged (times updated) | | |

Data behind the stages: Fig. 1, the recorded p and q at four positions of the code-edit answer (Qwen3-1.7B target, Qwen3-0.6B draft, MLX), read greedily (draft guess = top q, kept while it equals the top p); its time step uses `SD.h100t` (check of 5 = 1.00 pass, derived), an illustrative 0.1 per draft pass, and the measured `ratio5` and `cDraft`. Fig. 3, `SD.h100t`'s terms (memory, arithmetic, 2.5 ms) at alpha 0.8, k 4, c 0.05 (the cost model's H100 default), context 1,024 and then 8,192; the 256-user column is dropped at 8,192 because its KV cache (275 GB) exceeds one H100 (80 GB, Memory technology). Fig. 4, `drafters.res` acceptance lengths on "Code: rename" and "Story"; Medusa and MTP not run. Fig. 5, `tree.examples` and the facts `treeChain4` to `treeTree32`. Kept 2D and why: `viz_ideas.md` R7 to R9.

The rule animation was 17 one-guess frames with a per-step caption; under the long-replay rule it is now 6 explained steps (the position, four groups of four guesses, the tally) with one step list per rule, and the caption became a readout of the step's numbers (coins, ratios, replacements), which the step list does not repeat. Section 2's three-item list became one paragraph: Fig. 1 now shows the step on real tokens, and every ledger key of the list is kept.

### Length judgement
| | Before (2026-11-12, `audit_pages.mjs`) | After |
|---|---|---|
| Reading, core | 6,932 words, 30 min | 8,231 words, 36 min |
| Reading, closed details | 1,821 words, 8 min | 1,821 words, 8 min |
| Drafters measured | 1,221 words | 1,232 words |
| Visuals in Reading (audit count) | 9 | 12, four of them 3D stages |

The 1,299 extra words are the step lists the rollout requires (hero 6, rule 6 + 6 of which one is hidden at a time, crossover 6, drafters 6, trees 6) and their source notes; they replace the hero caption and the script-written captions of the rule and tree animations, which the audit did not count. Nothing was cut except section 2's list, which Fig. 1 now carries. If the page must shrink: the hidden second rule list (136 words) could fold into a sentence, and the crossover list could drop its millisecond detail.

### Knowledge ledger
340 units: core 252, depth 27, fat 52, volatile 9 (`ledger.py check`: problems 0). Seven units added for the stages (section "added 2026-11-12"); no key reworded. The root's ledger still finds its seven units keyed on this page (problems 0).

### Checks (2026-11-12)
`checkpage.sh` (fail=0, emdash 0, errbox 1, clipped 0), `scripts/check_page.mjs <shots> full` (bad=0; its 2026-10-23 never-autoplay check is inverted: things play when scrolled into view, nothing moves under reduced motion), `check_stages.mjs` (problems 0), `check_data.py`, `recompute.py`, `ledger.py check` (problems 0).
