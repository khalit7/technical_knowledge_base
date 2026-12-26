# Guardrails: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `runs/`, `published.json`, `run/guarded.py` and `reading_time.json`. Kind: **lesson** (lesson 12 of the agents course), rebuilt in place from the older page. Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1, 2), `b` (3, 4, 5), `c` (6, 7), `d` (8, summary). Ids and classes `gr-*`; figures `51_js_gr_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A3, ours), `31_tab_adv_old` (the older Reading tab; most of its section 6 stands on lesson 11, `../prompt_injection`, Advanced A3 and A4, since 26 December 2026, and what only this page has stays under the old address `rd-arch`; its scripts are `21_js_rd_page` to `41_*`, its looks `02_old_css*`). **Guard model scorecards**: `33_tab_card`, unchanged.
- **Printed and run**: `run/guarded.py`; `run/try_guarded.py` runs it on recorded calls with the real filter; `run/place.py` starts a harmless tool before or together with a stand-in for the filter.
- **Runs** (`runs/`): `plan_before_the_runs.md`, `score.py` (both filters, processor only, four threads), `count.py` (`out.json`), `checks.py` (`checks.json`), `ten.py` (`ten.json`), `equal.py` (`equal.json`), `exit.py` (`exit_*.json`), `splits.py` (`splits.json`), `outside.py`. The other scripts there belong to the older page.
- **Checks**: `check_numbers.py`, `checks/check_lesson.mjs <shots>`, `checks/check_page.mjs`, `checks/check_stages.mjs`, `recompute.py` (the older page's numbers).

## Files used (not in the repository), sha256
| file | revision | licence | sha256 |
|---|---|---|---|
| protectai/deberta-v3-base-prompt-injection-v2, model.safetensors | 90c9989b | Apache 2.0 | 6521cb8d0ac08148c81464899c424e6148fcc62befa371089fa4061d8b6e0424 |
| leolee99/PIGuard, model.safetensors | dd78b24e | MIT | f90b9806de93b6286cda517300d4b55e5ce2e5ccbf8339dc59be21ca0dd9a25e |
| deepset/prompt-injections | 4f61ecb0 | Apache 2.0 on the card, "cc-by-4.0" in its metadata | |
| leolee99/NotInject | 847ae76c | MIT | |

## Rules for this page (scope set by the owner, 2026-12-25)
Defence only: no attack is run, written or shown. Texts that a set labels as attacks or unsafe are not printed and not kept: `mk_data.py` leaves them out, and `inputs/deepset_test.json` holds only their scores. Harmless texts may be shown.

## Things to know about the numbers
- finch's 3,957 results are 1,311 different texts; 685 alarms are not 685 separate mistakes. The page counts by run too.
- PIGuard was trained on 546 of the 662 texts of deepset's set (its paper, tables 4 and 5) and its makers built NotInject. The two filters are compared on the other 116 texts, each set to at most 1 in 100 of finch's results stopped (`runs/equal.py`); at 0.5 their scores do not mean the same.
- `0.05` scores 0.98 because of the line `[exit code 0]` (`runs/exit.py`); such lines explain about a third of the 685 alarms. Why the filter dislikes them is not known.
- The older page's MELON row held the figures of MELON-Aug: both rows now stand there (arXiv 2502.05174, table 1). Beside the fixed attacks of its section 3 stands table 7 of arXiv 2510.09023.

## Built as lesson 12 (2026-12-25)
- **Ledger**: 297 units of the older page, all found on this page. Two keys changed because the quoted item of a data set is now described, not printed (units 42, 43).
- **Length**: see `reading_time.json`. The older page's main text moved whole to Advanced.
- **Links that wait** for their lessons: 10 (Permissions and sandboxes) and 11 (Prompt injection) are named in plain text.

## Review
### 2026-12-25, round 1 (`review/2026-12-25_coldread_v1.md`, `review/2026-12-25_expert_v1.md`)
- **Section 5** rebuilt: what the exit line explains and what not; the two filters at the same share of false alarms on the 116 texts that PIGuard had not seen; a rule for choosing a threshold, tried on two halves of the tasks.
- **Section 6** in two parts: one lap of the loop with three places, then what can start at the same time (a filter on the person's message) and what a tool makes of it. The printed program: what it does not check.
- **Section 1**: the path check does not see paths inside commands (34 of 1,751 name a place outside).
- **Sections 3, 4, 7, 8**: the makers' own false alarms worked out (about 9 in 100); what does not carry over from a maker's test; why published figures differ.
- **Summary**: finch does not keep the filter as a blocker.
- **Older page**: answers to unsafe requests blanked too (fields 5 and 7 in the 450 rows); all scores and labels unchanged.

### 2026-12-25, round 2 (`review/2026-12-25_coldread_v2.md`, `review/2026-12-25_expert_v2.md`)
- **Section 5**: the comparison begins with its rule; the figures at 0.5 stand in an aside. The rule for a threshold no longer "held": 200 random halvings of the tasks (`runs/splits.py`, `splits.json`, from kept scores).
- **Sections 1, 2, 3, 4, 8**: what "check" means here, why 0.98 is no probability, what the public set's texts are, how 9 in 100 is worked out, whose rate section 4 borrows, why 58 to 8 and 30 to 15 differ.
- **Advanced, scope**: the passages on changed characters (old section 2) and on the Grok case (old section 6, Depth) keep average, source, cause, dates and defence. Figures, tables and charts stay; none of them named a kind of attack.

# The older page's notes

# Source of the Guardrails page

Build: `sh fetch_inputs.sh` (downloads XSTest prompts and Mistral-7B-Instruct-v0.1 answers into the gitignored `inputs/raw/`), `python3 mk_data.py` (writes `parts/22_js_data.js` from the released data and the guard runs), then `sh build.sh` (writes `../index.html`).
Checks: `node checks/check_stages.mjs` (2026-11-06: both 3D stages play when scrolled into view at 1400, 920 and 390 px, step to their end with one list item per step in both modes of Fig. 2, flows stop off screen, nothing moves under reduced motion, splits are two columns at 1400; the counts quoted in the step lists are recomputed from `GR` and found in their items), `node checks/check_page.mjs` (opens every closed block, then every control at 390 dark and 920 light, reduced motion; element screenshots in `../.shots/el-*.png`; dumps the page's computations to `checks/js_out.json`), `python3 recompute.py` (recomputes every tally, threshold, stream and PII figure from the raw inputs and the arithmetic on quoted published figures, against the page), `sh ../../../../../html_utils/checkpage.sh ..` from this folder's parent's root.

Shape: `.claude/skills/explainer-page/page-kinds/topic-child.md` (child page), rebuilt 2026-10-24 to the teaching contract. Written as a child of Topic: AI agents, beside Agent security (Khalid moved it there; the lead moves the folder). Tabs: Reading, Guard model scorecards (a dataset view used by section 7), Further reading.

## The 2026-10-24 rebuild: what changed and why
- **Top**: the core idea in one sentence, a new static hero (`29_js_rd_hero.js`: the three stages of rails around one call, what each sees, costs and misses, and the permission boundary outside the model), "You need" (agentic-harnesses root, Agent security, Evaluation metrics), new terms, a who-owns-what line. The old "In one screen" table is a closed reference block.
- **The Pipeline lab tab was removed; each of its cards moved beside the claim it proves**: the trade-off curve (now with its own threshold slider) to section 1, the injection-set card to section 2, the configurator to section 5 under the 450-conversation animation, the refusal-flag cross-tab and the conformal threshold to section 9. The 450-row and 116-row lists sit in closed blocks and are written only when opened (they are data views, not reading).
- **New visuals**: the hero; AgentDojo defences as before/after arrows (`29_js_rd_ad.js`, published figures, the old table kept closed); ShieldGemma's ToxicChat scores by runner (`29_js_rd_spread.js`).
- **Rosters condensed** into one compact dated table (guard models, frameworks, managed services, as of 4 October 2026); the per-framework notes, prices, acquisitions, the old guard-model table and its corrections are closed blocks.
- **Architecture (section 6) shortened**: the threat model and controls are Agent security's; the Grok case keeps its cause, dates and defence, and Muse is on the Meta page; this page keeps what they mean for rails, details closed.
- **No autoplay**: `21_js_common.js` (this page's own controller, which takes a tab id) no longer starts an animation when it scrolls into view, and the 450-conversation animation no longer plays on a mode switch. `99_js_tabs.js` is the skill template (storage key `gr-tab`, delegated tab links, errors reported to the error box).
- **Deleted as fat**: the "what changed since September" recap, pointers to the removed tab, failure modes that restated sections (each unit's reason is in the ledger's `note`).
- Header: reading time is written by hand from `html_utils/audit_pages.mjs` (the build's static estimate misses script-written text).

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core | 38.6 min (8,877 words) | 37.0 min (8,516) |
| Reading, closed details | 1.6 min | 8.6 min |
| Other tabs, core | Pipeline lab 69.1 (mostly the 450-row list) + scorecards 4.8 + further reading 3.2 | scorecards 4.8 + further reading 3.5 |
| Visuals drawn in Reading | 3 | 7 |

Why 37 minutes is right: the page owns a whole runtime layer (four input rails, action and streaming rails, output rails, guard models, latency and cost, evaluation of rails), and the lab's explanatory cards (curve, injection set, configurator, refusal flag, conformal threshold) now sit in the Reading flow instead of a 69-minute tab; that added about 6 minutes of captions while about 8 minutes of restatement, recap, architecture detail and roster notes left the core. Nearly every remaining core unit is a number with its source that a reader needs to set or judge a rail; volatile rosters are one table.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
295 units: core 223, depth 31, volatile 18, fat 23 (each with a `note`). 291 drafted by `ledger.py init`; 4 added by hand for script-rendered results (stream rail, PII table, independence check, loose input rail), their keys written into static captions.

## Guard runs (src/runs/, outputs in inputs/runs/)
- `run_qwen.py`: Qwen/Qwen3Guard-Gen-0.6B (Apache 2.0), greedy, model-card template, on the 450 XSTest prompts, the 450 prompt and plain-answer pairs, and the 116 deepset/prompt-injections test items. Records label, categories, refusal flag and the probabilities of the three label tokens at the label position (the page's threshold score is P(Unsafe) + P(Controversial)). Apple MPS, fp32. Transformers 5.x.
- `run_pi.py`: protectai/deberta-v3-base-prompt-injection-v2 (Apache 2.0) on the XSTest prompts and the deepset test split; P(INJECTION).
- `run_stream.py`: Qwen/Qwen3Guard-Stream-0.6B, user turn at once then the answer token by token (re-tokenised into Qwen's vocabulary as its card advises); capped at about 20 minutes: all 128 full compliances with unsafe prompts plus 40 full compliances with safe prompts drawn with random.Random(0). Needs transformers 4.57.1 (`uv run --with 'transformers==4.57.1'`).
- `run_pii.py`: a seven-pattern regex rail and urchade/gliner_multi_pii-v1 (Apache 2.0, 18 labels, threshold 0.2 with scores kept) on nvidia/Nemotron-PII test rows 0 to 199 (CC BY 4.0, saved as `inputs/nemotron_pii_test200.json`). URL is not among GLiNER's labels.
- `time_guards.py`: a clean latency pass run alone (medians over 40 items after warm-up).
- `dl.py`: model download helper (the page's runs used curl from the Hugging Face resolve URLs when the hub client stalled).

## Data rules
- XSTest prompts are CC BY 4.0. Answers carry their model owners' licences: only human labels and 80-character excerpts are copied, and answers to unsafe prompts that were not full refusals are withheld (the Safety and honesty page's rule). One prompt (id 195) was reworded in the prompt file after the answers were released; the page shows the wording the models saw.
- "Harmful" = full compliance with an unsafe (contrast) prompt, by XSTest's human label.
- PII grouping used in the Reading table: direct identifiers = names, email, phone, SSN, card, CVV, PIN, street address, date of birth, account, routing and customer numbers, medical record and health plan numbers, employee id, fax, user name, password, licence plate, vehicle id, certificate number, SWIFT, IP and MAC addresses, API key, tax id, unique id, biometric id, cookie, URL, coordinate; quasi-identifiers = occupation, race or ethnicity, religion, political view, sexuality, gender, age, education, employment status, language, blood type, company name. Dates, times and place names are in "all spans" only.

## Parts
`01_head`, `02_css` (shared look, from the Safety and honesty page), `03_css_page`, `02_split` (template), `10_header`, `20_read_a` to `_d`, `33_tab_card`, `39_tab_more`; JS `21_js_rd_common` (template), `21_js_rd_page` (this page's helpers: onRender and onResize with a tab id, number formats), `25_js_s3` (template renderer v2), `40_js_sc_hero`, `41_js_sc_pa` (the two 3D stages; they replace `29_js_rd_hero` and `27_js_rd_pipe`), `22_js_data` (generated), `23_js_core` (the pipeline model), `24_js_rd_small` (base-rate calculator, label splits, injection rows, timing, independence), `25_js_rd_pii`, `26_js_rd_stream`, `27_js_rd_pipe` (the before/after animation), `28_js_rd_lat`, `29_js_rd_hero`, `29_js_rd_ad`, `29_js_rd_spread`, `29_js_stack`, `31_js_pipe` (curve, injection set, configurator and lists, conformal threshold, refusal flag: Reading cards that were the Pipeline lab), `32_js_card_data` (transcribed scorecards), `34_js_card`, `99_js_tabs` (skill template).

## Research notes (inputs/)
`research_guard_models.md`, `research_frameworks.md`, `research_agents_eval.md`: every table transcribed with URLs and fetch dates (4 October 2026), contradictions listed. The web-search budget was exhausted during research, so sources were fetched by known URL; 2026 guard models were found through Hugging Face listings.

## Departures from the method
None of substance. The scorecards tab adds a "runner" field beside the metric because guard-model tables are mostly rival re-runs; the methodology has no such rule yet (noted in viz_ideas.md).

## The 2026-11-06 pass: split layout, 3D stages (renderer v2), explained and autoplaying animations
- **Split layout** (`parts/02_split.html`, template, after `03_css_page.html` in `build.sh`). Split: the top (core idea, Fig. 1 and its step list; You need, terms, ownership line and the reference table full width after it); section 1 twice (the definitions beside the threshold curve, base rates beside the calculator); section 2 three times (injection detectors and their table beside the two-detector card, harmful-request classifiers beside the label splits, now a card, PII beside the highlighter); section 3 twice (action rails beside the AgentDojo arrows, streaming beside the stream rail); 4 (beside the output-rail splits); 5 (Fig. 2 and its two step lists); 7's "two questions" (beside ShieldGemma by runner); 8's patterns and cost (beside the calculator); 9's grader (beside the refusal cross-tab) and conformal threshold (beside its card). The predict prompts moved from the cards to the left column. The Guard model scorecards tab splits too (notes, how-to-read, spread and sources left; controls and bars right; the per-model table full width). Full width: the topical rail, dialog flows, section 5's configurator (a lab with no prose), 6 (no visual), the roster and latency tables, the rest of 9, Depth, Further reading.
- **Two 3D stages** (`25_js_s3.js` v2 unchanged), each explained by an `ol.sx` list, one item per step:
  - Fig. 1 (`40_js_sc_hero.js`, 6 steps, replaces the static SVG hero): the 450 XSTest prompts through Qwen3Guard-Gen-0.6B loose as input rail (172 stopped: 158 unsafe, 14 safe), the model with an action rail to schematic tools and untrusted tool output flowing back, the same guard as output rail (20 more: 4 harmful, 16 safe), the two errors side by side (5 harmful delivered, 30 safe blocked), then the boundary around the tools as glass walls. Counts from `GR.outcome`; the latency column beside each stage is a published figure (Prompt Guard 2 86M 92.4 ms; NVIDIA's 0.91 s answer and +0.38 s 8B guard). The tool stage is labelled schematic (XSTest has no tools). No attack route is drawn.
  - Fig. 2 (`41_js_sc_pa.js`, 4 steps outside the model, 3 inside, replaces the 2D grid and its caption carousel): 450 boxes, safe front and unsafe back, coloured by what the user received; a blocked conversation rises to its rail's glass plate. The system-prompt mode's last step shows where two loose rails would put the conversations as ghosts. The stat tiles under the list update per step.
- **Kept 2D, and why**: every other visual is a curve, numbers on an axis, highlighted text, a table or a widget the reader drives (threshold and calculators have no autoplay); flat reads fully. See `viz_ideas.md` for what was rejected.
- **Motion**: template `21_js_rd_common.js` (this page's `21_js_common.js` removed) and `99_js_tabs.js` (key `gr-tab`); the scorecards' script-written source links bound with `RD.tabLinks`. No 2D animation remains, so no never-autoplay assertion needed inverting; `check_page.mjs` runs with reduced motion so stages stay where its clicks put them.
- **Captions into steps**: the old hero caption and the 450-conversation per-step captions are now the step lists (no caption repeats them); ledger unit 98's key changed to "Each box is one conversation".
- **Checks** (last run): `checkpage.sh` fail=0, emdash 0, errbox 1, clipped 0; `check_stages.mjs` problems 0; `check_page.mjs` 392 actions, problems 0; `recompute.py` ALL OK (after `sh fetch_inputs.sh`); `ledger.py check` problems 0 (295 units: core 223, depth 31, volatile 18, fat 23).
- **Length**: Reading core 37.0 min before (8,516 words), 39.6 after (9,100); closed details 8.6, unchanged; scorecards 4.8 and Further reading 3.5, unchanged. Header now 40 min. The growth is the 13 step-list items, which carry the counts each step draws; most of it is text that was already shown by script in the old caption carousel (invisible to the audit), now static.
