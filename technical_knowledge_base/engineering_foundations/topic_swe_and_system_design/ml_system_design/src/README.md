# ML system design: putting models in products (source)

Lesson 13 of the SWE and system design course. Build: `bash src/build.sh` (needs `../../src/world`, whose drawing file is included, not copied). The section below describes the page as it is; the older sections under it are the history of the earlier version, most of which now sits in the Advanced tab.

## Rebuilt as lesson 13 (2026-12-16 course), 2026-12-22

**What changed and why.** The page was a reference on ML system design for a reader who had met the terms. As a lesson it needs one problem, one app and measured runs. The new Reading tab has eight sections on the course's app; the old Reading moved to closed blocks in a new Advanced tab, in its old order. The title is now "ML system design: putting models in products" (Notion and `pages.json` still have the old one: the lead renames).

**Length.** Reading: 28 min before (plus 15 in closed details), 30 now (plus 5 in closed asides; 26 before round 1); Advanced 48; Cost-quality lab 3; Further reading 3. The plan said 30 to 35. Eight ideas are taught, each with one number and one figure, and nothing was added to reach the range.

**Files.**
- `parts/20_read_a.html` to `20_read_f.html`: Reading. `29_js_l13_figs.js`: its figures (2 course diagrams, 2 charts, 7 steppers). `30_tab_adv_a.html` to `c`: Advanced. `23_js_adv_shim.js`: draws the old widgets when their tab or block opens. `31_*`, `32_*`: Cost-quality lab. `39_tab_more.html`: Further reading.
- `lab/`: `l13_synth.py` (the seeded conversations), `l13_model.py` (features, threshold, bill), `l13_offline.py` (three seeds in memory, the eight weeks), `l13_more.py` (1,000 data sets of the wrong count, 600 of the eight weeks, 40 of quiet weeks, with the model and with a tree), `l13_service.py` and `l13_flag_run.py` (the service and the run on Postgres), `l13_app.py`, `l13_breaker_check.py` (the breaker's test call ended in every way, one process), `l13.yaml`, `l13_runs.py` (fallback and pasted-page runs on the course's world), `l13_calc.py` (arithmetic), `l13_data.py` (writes `out/l13.json` and `parts/22_js_l13_data.js`; its asserts hold the statements of the text). Results: `runs/`. Prices, one provider, dated: `data/prices.json`.
- Checks: `check_figs.mjs` (Reading figures, every step at three widths), `check_stages.mjs` and `check/check_ui.mjs` (Advanced and the lab; both open the closed blocks first), `check_js.mjs` with `recompute.py` and `models.py` (lab and latency bar against Python).

**Setup of the runs.** Ryzen 9 9950X, Docker 29.1, CPU only, no GPU used; Postgres 17.6 on 2 cores and 1 GB, service or app on 1, each model stub on 1, load script on 2. Counts are exact and repeat with the seed; times are rough.

**Corrected.** Lambda H100 $3.99 to $4.59 (hardware lesson 13, read 2026-12-19) and what follows from it; Sonnet 5.5 to 5.6 with cache reads at $0.10; the cached worked budget to $25,050 a day; one provider in the lab (GPT and Llama rows dropped, own GPUs from lesson 6, the second provider assumed to cost the same). The LiteLLM recording is labelled a demonstration with scripted providers. Character.AI's "95% cache rate" was not found in its post on 2026-12-22; the text says so.

**Round 1 (2026-12-22).** Newcomer scores: opening 5, s1 5, s2 5, s3 4, s4 3, s5 4, s6 4, s7 3, s8 4, summary 5; the expert found 6 errors and 6 doubtful points. What changed:
- The decision: one per conversation, at the pause (user silent for ten minutes), defined in s1 and used in s2, s4, the summary and A1. The synthetic data already decided once per conversation, so A's and B's numbers did not move. The service now also sees the reply to the last message, so the miscounted example is 8 rows, not 7, and the skew's cost is higher. `at_message_id` is the last stored row before the pause.
- The fallback code: `Client` turns every error before the first token into `ModelError` (httpx's own errors got no fallback before and could leave the breaker's test call open). New runs: refused, name not found, line dropped, users who leave; the breaker's test call in one process. Step 3 and the figure say when the first test really comes; the times come from the run.
- s3: 40 more seeds; "within two weeks" in place of "week 5". s6: both limits, the price without thinking, the monthly cap, the fair comparison and where the lines cross. s7: why the beginning matters, why 45%, `cache_control`. s8: "and this step can pass it", skipping, how an agent acts. A8: prices 2 to 80 times apart. A7: `prompt_cache_key` optional from GPT-5.6 on.

**Round 2 (2026-12-22).** Newcomer scores: opening 5, s1 5, s2 5, s3 4, s4 4, s5 3, s6 4, s7 5 (router 4), s8 5, summary 4; the expert found 3 errors and 4 doubtful points. What changed:
- The data set of sections 1 to 4 is now seed 21, the middle of the three by the cost of the skew ($479; seed 11 gave $616). Of the 43 data sets tried then, a few lose nearly the whole gain: the group with three messages and no other sign is then just above the line.
- s4's "372" was wrong: `l13_flag_run.py` compared with B's answers from the second service, the one that counts replies too. It now uses the first service's answers, and `l13_data.py` checks the value against the in-memory run and against B's offline misses.
- `l13_numbers.py` (new, run by `build.sh`): every number typed in the Reading must follow from the prices, the arithmetic or another page (claims), or be listed as a setting or source; tokens are checked in `l13_data.py`.
- s5: one call in words before the code; an answer without a token is an error (new run "no token"); a breaker that counts only whole replies is simulated in `l13_cut_sim.py` with the world's `Breaker`. The breaker's exact times moved to A1.
- s3: the quiet week's cost. s4: how shadow finds B out, in the main line. s6: requests a minute, Haiku's thinking. s8 and the summary: who judges an answer, reasons for the new advice.

**Round 3 (2026-12-22).** Newcomer scores: opening 5, s1 5, s2 5, s3 3, s4 4, s5 3 with the code and 4 without, s6 4, s7 5, s8 4, summary 4; the expert found 2 errors and 2 doubtful points. What changed:
- s2: how often the wrong count takes most of the gain now comes from 1,000 data sets (`lab/l13_more.py`, `runs/l13_more.json`): 314 have the three-message group above the 20% line, and there it takes 80% or more of the gain; round 2's "6 of 43" was a lucky draw.
- s3: why training on flagged conversations works in quiet weeks. The selection uses only the model's own features, so the share of yes for given features does not change; 40 data sets of eight weeks without the bug cost the same as training on every label. The limit (a simple model that fits simple data) is in the aside.
- s5: the code moved into a closed aside and shows `class TwoModels`; the breaker's price for judging the whole reply; thinking models and the deadline.
- `l13_numbers.py` stops `build.sh` before the page is written. The threshold, the deadline, the breaker's settings and the 20 tokens are compared with the code, and `lab/l13_sentences.txt` holds every sentence with a number or a token as last read: a changed or swapped one stops the build until `--accept`.
- A1's median in the simulation is the true one (71%).

**Round 4 (2026-12-22).** Newcomer scores: opening 5, s1 5, s2 5, s3 4, s4 4, s5 3, s6 4, s7 4, s8 5, summary 5; the expert found 3 errors and 4 doubtful points. What changed:
- s3: round 3's reason was not the whole reason. A group that is never flagged gets its chance from weights fitted elsewhere; that fits our simple data, and fails for a decision tree (`tree` in `lab/l13_more.py`, 40 data sets). The full reason is in an aside. The alarm and the repair now come from 600 data sets (`loop`): the ranges overlap, and 3 sets are not repaired in week 6. `loop_more` and `skew_more` are gone from `l13_offline.py`.
- s5: the breaker's timeline, judging a call at its end and the simulation left the main line; they are in A1. The figure now follows the four steps of one call. Step 1 goes to the second provider without counting a failure. "Think" is explained at its first use.
- s4: the sum of what B misses and A looks at. s6: why the test program's replies count as more tokens; the GPU's price per reply holds at 10 million a day. s7: why all earlier messages are sent now.
- `l13_numbers.py`: sentences with a number in words are locked too, and the second provider's deadline is compared with the first.

**Round 5 and final polish (2026-12-22).** Newcomer scores 4 or 5 in every section; the expert found 3 small errors. What changed:
- s4: A pays for all 1,300 extra looks ($2,600); with B's $6,400 of misses this gives the table's difference. s6: the GPU's price per reply at 100,000 a day, and where 370,000 comes from. s7: the aside asks "what if"; why the last reply counts as new; the 5 minutes.
- s3: the training schedule, and why the repair takes two weeks (checked in memory with a window of one week: 38 of 40 data sets repaired in week 5, against 21 with two). The tree's harm comes and goes.
- s1, s5, summary: a pointer forward, the second provider has no breaker, what the Release row means for the reply.

- s5's code, after the expert check: a 4xx other than 408 and 429 is our mistake (lesson 11's `Rejected`, `Client` and `guarded`, copied into `l13_app.py`, with its two changes to the app: `Rejected` gives the credit back and is answered 500): the breaker does not count it and the test's place is given back. 400 and 422 do not go to the second provider; 401, 402, 403 and 404 do, with a log line; a refusal by the second is logged too. Checked in one process, also through the app's own route with a faked database (`l13_breaker_check.py`); the Docker runs used the version before, and none of their faults is a 4xx.

**To change at publish** (outside this folder; section numbers are the old ones, the table below says where each went):
- `pages.json` and Notion: the title "ML system design: putting models in products"; prereqs lessons 12 and 6. `OWNERS.md`: this page's row still names the old sections.
- Section numbers: Caching (Reading and Further reading: "section 6", "section 7"); System design case studies ("section 4" for embeddings, "sections 4, 6 and 7", "section 7", "section 8", and "section 6" twice: the Lambda H100 price, now $4.59 in A7, and the price of Sonnet 5.5, now 5.6); the course root's Advanced ("sections 4, 6 and 7", "section 8", "Fig. 4"); the Claude family page ("section 6", prompt layout, now section 7).
- Titles and state on the course root: "LLM and ML services", "Becomes lesson 13", "being rebuilt".
- Reading times (28 min, about 26 min): cards on other pages, `html_utils/check_times.py --fix`.

**Dropped.** The six-turn prefix-cache animation: section 7 has the same lesson with lesson 6's reply length and current prices. The one-hour entry, the minimum length and the parallel-request miss from its caption are in A7.

**Ledger.** 430 units: core 9, depth 286, owned 15, fat 120, problems 0. Core counts only units still in the main line in recognisable words; the new main line was written afresh, so nearly every old unit is depth. The 14 units newly marked fat are tab names, titles, a build line and link cards. Three units of an old rollout example were taken out of fat and restored in A4.

**Where each old section is now** (for links from other pages that name a section):

| Old section | Its short form in the Reading | Its full text |
|---|---|---|
| The idea in one screen | opening and summary | A2 |
| 1 Frame the problem: objective, metric, baseline | section 1 | A2 |
| 2 The data loop, training-serving skew, feature stores | section 2 | A3 |
| 3 Offline evaluation against online metrics, rollout | section 4 | A4 |
| 4 Serving shape, latency budget, batch, embeddings | (section 5: deadline on the first token) | A5 |
| 5 Feedback loops, drift, monitoring | section 3 | A6 |
| 6 LLM applications: ladder, cost of a request, worked budget, prompt layout | sections 6, 7 and 8 | A7 |
| 7 Running an LLM service: gateway, tenants, caches, failure ladder, prompt retention | sections 5 and 7 | A8 |
| 8 The design interview | summary, "Both designs on one page" | A9 |

Element ids `rd-...` of the old sections still exist, inside the closed blocks.

## The earlier version (to 2026-12-21)

- `build.sh` writes `../index.html` from `parts/` (same scheme as the parent root; Reading CSS in `02_read_css.html`, Reading parts `20_read_a.html` (the idea, s1) to `20_read_f.html` (s8)). Reading JS: `21_js_rd_common.js` (the skill template: animations play once in view), `24_js_rd_prefix.js`, `25_js_rd_arch.js` (box-row diagrams: metric ladder, LLM ladder), `28_js_rd_gaps.js`, `29_js_rd_lat.js`, `30_js_rd_fb.js`, `26_js_s3.js` (the 3D renderer v2, template, unchanged), `33_js_sc_kit.js` (shared scene pieces) and the scenes `34_js_sc_hero.js` to `37_js_sc_llm.js`; `99_js_tabs.js` is the template (storage key `msd-tab`). `02_split.html` (template, unchanged) comes after `01_head.html` in `build.sh`. See the 2026-11-07 section below.
- `models.py`: Python copy of the page's models (the Cost-quality lab, formerly Gateway lab, and the prefix-cache turns; the autoscaling burst model `scale()` is kept but no longer on the page) and the section 1 and section 14 arithmetic. `recompute.py` writes `recompute_out.json` and prints the figures quoted in the Reading; `node check_js.mjs` (run from `src/`) compares the page JS with it (the lab, the prefix turns and, since 2026-10-24, section 4's latency bar via `models.latency_e2e`).
- `check_stages.mjs` (run from the repo root, 2026-11-07): see below.
- `check/check_ui.mjs` (run from the repo root): under reduced motion, checks that the stepper and the prefix animation sit on step 0 (nothing moves by itself), clicks every control at 390 dark and 920 light, checks for errors, NaN, undefined and sideways scroll, saves card screenshots to `../.shots/`.
- `litellm_fallback.py`: the local LiteLLM 1.104.0 Router run (mocked providers, no network); output in `inputs/litellm_fallback_run.json`. Run with `LITELLM_LOCAL_MODEL_COST_MAP=True uv run --no-project --with litellm==1.104.0 python litellm_fallback.py` from a scratch directory.
- `inputs/`: research notes with verbatim quotes, URLs and versions (`research_*.md`, gathered 2026-10-04), the MLPerf latency rows, the LiteLLM run.
- `viz_ideas.md`: visuals built and rejected.
- Shape: a topic child (`page-kinds/topic-child.md`). Until 2026-10-19 the Reading had fourteen sections following one request through the model layer; since 2026-10-24 it has eight sections in the order a design is made (below).
- Shared figures with the parent: 2,209 tokens/s per H100 (Llama 3.3 70B FP8, TP2, TensorRT-LLM 8a9c66c), $4.59 per GPU-hour (was $3.99), derate 0.5, peak factor 2, m7i.xlarge $0.2016/h, 1M daily users x 10 messages, 1,000 input / 400 output tokens (the Scale simulator's defaults). Prices from `models_and_training/topic_llm_landscape/src/data/aa_snapshot.json` (2026-10-01).
- Overlap fix (2026-10-19): sections 3 to 5 (gateway, routing and fallbacks, token limits and quotas) and section 8 (GPU autoscaling) were cut to one paragraph each plus links. Their depth lives on the owners: Gateways and routing (3f15c17b0d0d81e4a964c129a3e520ae) for the gateway, fallbacks, limits and budgets, LLM serving in production (3f35c17b0d0d818aa406da1f7a784c62) for replica routing, autoscaling and cold starts; what those pages lacked was moved there first. The autoscaling animation was removed; the Gateway lab was renamed Cost-quality lab. Section numbers are unchanged so links from other pages still land. Reading time now about 40 minutes (9,126 words at 230 per minute).

## 2026-11-07: split layout, four 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2, as `26_js_s3.js`), `21_js_rd_common.js` and `99_js_tabs.js` (key `msd-tab`) copied unchanged; `build.sh` cats `02_split.html` after `01_head.html` and writes the em-dash check as bytes. `02_read_css.html`'s `#t-read .an-ctl` rules no longer reach the stage bars (`:not(.stg-bar)`). `23_js_rd_hero.js` (2D hero), `27_js_rd_skew.js` (2D skew toggle) and the model-layer box diagram in `25_js_rd_arch.js` were removed; the stages replace them.
- **Four stages**, each with an `ol.sx` step list on the left and no per-step caption:
  - Fig. 1 `stg-hero` (5 steps, `34_js_sc_hero.js`) replaces the 2D hero: the online lane in front (ticket, features now, model, action, outcome), the offline lane behind (event logs as a stack, feature pipeline, train, offline eval as glass plates, registry), the loop back into the logs, the deploy arc, the two dashed must-agree links, then a close view of the model box with the four LLM rungs as stacked plates. Its caption became the steps. Schematic, no numbers.
  - Fig. 2 `stg-skew` (5 steps, `35_js_sc_skew.js`) replaces the 2D before/after toggle and its script-written captions: the customer's tickets on a timeline (today drawn wider, said in the label), the nightly SQL's window (7 calendar days before today, UTC) and the stream's window (last 168 hours) as tinted glass on the floor, the counts 3 and 5 as bars (`window.MSD_SKEW` counts them from the ticket times), the model learning one and serving the other, then the value logged at serving feeding the training row. Illustrative ticket times, labelled.
  - Fig. 3 `stg-serve` (5 steps, `36_js_sc_serve.js`, new): batch, online and streaming lanes by who waits; the streamed reply drawn to scale from `window.MSD_LAT` (0.09 s prefill, TPOT 64 / 4,418 s, 5.9 s for 400 tokens); one two-GPU replica's 4,418 tokens a second shared by 64 conversations (69 each, 2,209 per GPU); Little's law at 116 messages a second (1 million users x 10 / 86,400): about 700 open replies against 2 or 3 for a 20 ms request. The latency slider stays as a widget in its own split beside the TTFT and TPOT text.
  - Fig. 4 `stg-llm` (5 steps, `37_js_sc_llm.js`, new) replaces the 2D model-layer box diagram: one chat request through gateway (A), cache (F), router (B), small and large models, the second provider and the usage log (H), with dots in proportion to the Cost-quality lab's shares and three budget bars (cost per 1,000 requests, mean TTFT, errors) that move between steps; the numbers are `MSD_GW.run` on the lab's presets naive, tuned, outage without and with fallback (`window.MSD_LLMPATH`). Step 4 adds the recorded LiteLLM 1.104.0 run (`window.MSD_LITELLM`, copied from `inputs/litellm_fallback_run.json` and compared with it by `check_stages.mjs`): two `RateLimitError`s on claude-sonnet-4-5, then gpt-4o, 3.41 s measured including the script's 0.5 s pause. The component table stays full width below it.
- **2D animations with step lists**: the feedback-loop stepper (`sx-fb`, its four script captions moved into the list; card `s3stick`) and the prefix-cache animation (`sx-pc-before`, `sx-pc-after`, one item per turn, swapped by the mode buttons; the token counters stay; the price caption moved to the left column so the card stays compact on a phone).
- **Splits**: the idea (Fig. 1), 1 (metric ladder), 2 (Fig. 2), 3 (gaps staircase), 4 (Fig. 3; then the latency slider), 5 (feedback stepper), 6 (LLM ladder; then the prefix animation), 7 (Fig. 4). Full width: "You need" and new terms, the serving-shape table, the staged rollout, the four monitoring layers, the what-changes table, the cost derivation and worked budget, the component table, section 8 and every closed block. The Cost-quality lab tab stays full width (a reader-driven tool with many controls); Further reading unchanged.
- **Kept 2D, and why**: the metric ladder and LLM ladder (a stack of labelled boxes reads at once flat; Fig. 1's last step already shows the rungs in depth), the gaps staircase (bars against a schematic axis), the latency slider (a number on a time axis, reader-driven), the feedback stepper (24 tickets on one score axis), the prefix-cache bars (prompt lengths on one token axis).
- **Checks**: `node <page>/src/check_stages.mjs [shot dir]` from the repo root: at 1400 light, 920 light and 390 dark the four stages and two animations play when scrolled into view, reach their last step in every mode with one list item per step, stop redrawing off screen and never move under reduced motion; splits are two columns at 1400 only; every number in the step lists matches `MSD_SKEW`, `MSD_SERVE`, `MSD_LLMPATH` (the lab's model), `MSD_PREFIX` and the LiteLLM recording.
- **Phones**: under 520 px the stages look along their long axis or move in close per step (Fig. 4), lanes a step is not about lose their names, and model tiers are named only in the step text.
- **Ledger** (problems 0): 430 units: core 179, depth 127, owned 15, fat 109. Units 43, 74, 75 and 177 re-keyed to their new wording; 6 units added for the new step-list facts (the LiteLLM recording, the lab numbers on the request path, the two feature windows, who waits).
- **Length**: Reading core 23.1 to 28.5 min (5,306 to 6,557 words), closed 15.3 unchanged, Cost-quality lab 3.0 and Further reading 4.0 unchanged. The growth is the step lists (1,328 words), which carry what the script-drawn captions of the skew toggle, the feedback stepper and the prefix animation said (the audit did not count those), the old hero caption, and the request path's numbers that were only in the lab; 172 of those words sit in the prefix animation's second mode, so one mode reads in about 28 minutes. Nothing knowledge-bearing was cut.

## The 2026-10-24 rebuild to the teaching contract
**Ownership changed.** OWNERS.md (brief of 2026-10-24) gives this page ML system design as an interview and design discipline: framing, the online and offline data flow, feature pipelines and training-serving skew, offline evaluation against online metrics, serving shape and latency budgets, feedback loops and drift, and LLM application design worked as designs. The old page was mostly LLM-service infrastructure, much of it now owned by Gateways and routing, LLM serving in production, Caching and Production eval engineering. So the Reading was reorganised around the discipline, in the order a design is made:

| New section | What it holds | Came from (old section) |
|---|---|---|
| The idea | core sentence, hero loop, running example (support assistant, escalation model), you need, new terms | new; running example from 14 |
| 1 Frame | metric ladder, Rules of ML #1 to #4 and #39 (quotes rechecked against the live page 2026-10-24) | 14 steps 1 and 2; new |
| 2 Data loop and skew | skew before/after, Rules #29, #31, #32, feature store and point-in-time (linked to the owner), LLM skew; Michelangelo and Chronon in depth | 13 |
| 3 Offline and online | Rule #37's gaps (quotes rechecked), nondeterminism, the staged rollout; Istio, KServe, Argo in depth | 10, 1 (nondeterminism) |
| 4 Serving shape | batch, online, streaming table, the latency budget with a slider, goodput, Little's law; batch terms, async jobs, DoorDash, embedding services in depth | 7, 13, 2 |
| 5 Feedback and drift | feedback-loop stepper, hidden loops, Rule #36, four monitoring layers, prediction bias and action limits (Sculley et al., rechecked against the paper's text), the Anthropic postmortem | 12, 1 (quiet failure); new |
| 6 LLM applications | design ladder (RAG root and agentic-frameworks root quotes reused verbatim), what changes table with the cost derivation, worked budget, prefix-cache animation | one screen, 1, 14, 9 |
| 7 Running an LLM service | the model layer figure, a component table naming each owner, then closed blocks: the six facts in detail, engine metrics, gateway and limits, multi-tenancy, caches, failures and the degradation ladder, observability | 1, 2, 3, 4, 5, 6, 8, 9, 11, 12 |
| 8 Interview | method and timing; rehearsal steps and three non-obvious mistakes in closed blocks | 14, Common mistakes |

- **Visuals inline: 2 before, 9 after** (see `viz_ideas.md`). New: hero, metric ladder, skew before/after, gaps staircase, latency slider, feedback stepper, LLM ladder. The prefix animation moved from s9 to s6 and no longer plays on a mode switch; the model-layer figure moved from the top to s7.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` replaced by the skill templates; `check_ui.mjs` asserts step 0 at load.
- **Deleted as fat** (ledger): wind-ups, navigation and "how to skim" text, section pointers, the illustrative rollout story, the glossary (terms are defined at first use and listed at the top), and the Common mistakes list except the three that add something (each other mistake restated a section).
- **No real image**: the obvious candidate, Sculley et al.'s Figure 1, is not openly licensed; this page is about a discipline, not a physical object.
- Section numbers changed; old numbers quoted on other pages are listed in the lead's report.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute) | 38.6 min | 23.0 min |
| Reading, closed details | 1.2 min | 16.3 min |
| Cost-quality lab | 3.0 min | 3.0 min |
| Further reading | 3.5 min | 4.0 min |
| Visuals inline (Reading) | 2 | 9 |

Why this length: the core now carries the six ideas a design needs (frame, data loop, evaluation gaps, serving budget, feedback and drift, the LLM ladder with its cost), each with its visual, plus one table for what running an LLM service adds. The infrastructure detail that other pages own in depth but do not yet carry word for word (tenancy tiers, cache measurements, failure table, engine metric names) is kept in closed blocks rather than cut, so nothing is lost; it can shrink further once the owners absorb it.

## Ledger (`ledger.json`, `python3 html_utils/ledger.py check` prints problems 0)
424 units: core 175, depth 139, owned 3 (LiteLLM internals on Gateways and routing, KEDA thresholds on LLM serving in production, Feast's offline and online calls on ML platforms and workflows), fat 107, volatile 0.

2026-10-26 (final follow-up sweep): units kept closed here moved to their owners and are now one linking sentence each: the rollout machinery (Istio `mirrorPercentage`, KServe `canaryTrafficPercent`, Argo `successCondition`) to Production eval engineering section 8; the OpenTelemetry GenAI metric names to Tracing (then "LLM observability") section 2; the Virtual Token Counter and llm-d's `InferenceObjective` priority to LLM serving in production section 2 (which also took "30-100+ seconds per switch", kept here as the cold-start reason); Anthropic's Priority Tier to Gateways and routing section 6. The shadow cost rule and the per-tenant split stay here as design rules. Ledger units 117, 127, 128, 198, 201, 202, 238 and 239 relabelled `owned:`. The semantic-cache facts were already on Caching.

## 2026-10-26 ownership sweep
Prompt-caching prices and economics across providers belong to Caching (section 11); the four-caches block keeps one sentence plus a link, ledger units 169 and 170 relabelled. This page keeps prompt layout for prefix-cache hits (section 6).
