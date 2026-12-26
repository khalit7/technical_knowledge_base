# Gateways and routing: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` and writes `50_js_gw_data.js` from `run/`. Kind: **lesson** (lesson 18 of the agents course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: end of `viz_ideas.md`; length: `reading_time.json`.

## Rebuilt as lesson 18 (December 2026 course)
- **Reading**: `20_read_a` (start, 1, 2), `b` (3 to 5), `c` (6 to 8, summary). Ids and classes `gw-*`; figures `51_js_gw_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A5, ours), `f6_section.html` (A6: section 6 of the older frameworks page), `30_tab_adv_css` and `31_tab_adv_old` (the older page's whole Reading tab, ids `rd-s0` to `rd-s11` and `rd-dp` kept because other pages cite them, notes marked "December 2026" in `.gw-new`). Its scripts `21z` to `26`, `40` to `44` are unchanged.
- **Gateway lab** (`33_tab_ops`, `ops_head.html`, `24_js_labanim`, `33_js_a` to `d`): sections `ops-s-gw` and `ops-s-sim` of the older frameworks page's tab "Production stack". The raw recordings and their code stand in that page's `src/ops/`; `33_js_a_data.js` is the redacted extract.
- **Printed and run**: `run/gateway.py`.
- **Around it** (`run/`): `stand.py` (the stand-in provider: plays recorded replies, fails on command, has a cache of its own), `live.py` (`live.json`: finch's real loop and tools, in the course's sandbox), `price.py` (`price.json`), `which.py` (`which.json`), `long_try.json` (token counts and failures of hour-totals, try 1).
- **LiteLLM 1.114.2** (`run/again/`): `run.sh <venv> <out> '<commands>'` runs everything in a box without network; `balance.py`, `silent.py`, `words.py`, and the older page's `e1_routing.py`, `e2_failures.py`, `e3_amplify.py`; results beside them. Installed on 25 December 2026 with hashes, wheels only, every package at least five days old. **Never 1.107.0** (malicious, 21 October 2026).
- **Checks**: `check_numbers.py` (the lesson), `check_page.py` (the older page), `check_page.mjs <shots folder>`, `check_controls.mjs`, `check_stages.mjs`.

- **The gateway's tests**: `run/test_gateway.py` (`test_gateway.json`, ten cases; needs ports 8600 to 8602). `again/back.py` (`back.json`): does a run return to its address?

### Things to know about the numbers
- No model ran. Replies are fixed, so nothing here shows how a second model would have worked; the page says so.
- Prices are sums over recorded token counts of Qwen3.5-4B at Claude's list prices of 25 December 2026.
- 1 failed question in 100 is an assumption.
- The failures seen by `price.py` are finch's own errors and exit codes other than 0; five wrong results of the long try show neither.

## Review
### 2026-12-25, round 1 (newcomer and expert: `review/2026-12-25_*_v1.md`)
- **Section 6 had a wrong rule** ("pays only if new text at the cheap model costs less than cached text at the other") and wrong advice ("change once and stay": from reply 20 on this costs more). Now: the cost of one reply, three cases, one rule for all (`price.json`, "cases, in cents").
- **The small gateway crashed** at a reply cut off in the middle and at an unknown model name. Repaired, tested, runs of `live.py` made again.
- Section 7: the finding first; 44 against 43 of 92 tries, the rest in a closed box. Section 2: the nine questions by the client's tries, in seconds. Section 4: about 26 questions by draws alone, not 15; 10 of 20 draws gave 45,086. Section 5: what OpenAI changed and what is not known. Section 8: PyPI 13:23, Docker Hub 14:20.

### 2026-12-25, round 2 (newcomer: `review/2026-12-25_coldread_v2.md`; section 6 at 3, all others 4 or 5)
- Section 6: reply 20 runs through to the bill, with what Opus pays at reply 21 for the 564 tokens it missed; every other saving in a closed table (`price.json`, "the savings, step by step"). Section 2: the 60-second case (7 = 3 + 3 + 1) moved to the Advanced tab. Section 4: the draw before the 26, and the 26 as a sum. Section 5: the line with `reply.read()` stands there.

### 2026-12-26, round 3 (newcomer: `review/2026-12-26_coldread_v3.md`; section 6 at 3, all others 4 or 5)
- Section 6: the one reading is all text the new model reads for the first time until the end, 5.65 wherever it takes over; early wins because more replies save AND because less has been paid by the old model already (the second reason is the larger one here: the journal of reply 18 alone is worth 8 of the 12 cents). Two savings stand only in the closed table. Small repairs in sections 2, 4, 5, 7 and 8.

### 2026-12-26, round 4 (newcomer and expert: `review/2026-12-26_coldread_v4.md`, `review/2026-12-26_expert_v2.md`)
- **One rule for "already read".** The stand-in servers counted a model's own last reply as known (sections 3 and 4: 1,609, 20,249 and 42,825 tokens); section 6 and lesson 6 billed it as new. Claude's documentation bills it as new (Asst(2) + User(3) written to the cache), so `stand.py` was changed and `live.py` and `again/balance.py` run again: 1,515, 22,609 and 45,086. Our own recordings show that a server of one's own can keep its replies (A3).
- Section 6 rebuilt: one switch in a made-up try with round numbers (`price.json`, "a made-up try, in cents"), then one line with the recorded result; reply 21, the savings, taking turns, Haiku and all 230 tries stand in closed boxes.
- Section 3: 108 against 97 is no longer used as evidence for "weaker". Section 5: some providers need a mark. Section 7: nothing runs again; the rule with Haiku.

## Ledger
432 units with those of the frameworks page (marked `from`), 0 lost.

---

# The older page (October 2026): source notes

Child of Topic: agentic-frameworks. A new page (the Notion page held only an empty placeholder line). It extends the parent's Production stack tab (its gateway section) and links it rather than repeating it.

## Build and check
- `sh build.sh` writes `../index.html` from `parts/` (`01_head`, `02_split` (the split layout, skill template), `10_header`, Reading `20_read_a..f`; `39` Further reading). JS: `21_js_rd_common.js`, `25_js_s3.js` (renderer v2) and `99_js_tabs.js` are the skill templates, unchanged (storage key `fgw-tab`); `21z_js_fgw_scrub.js` is `RD.scrub`, the reader-driven replay widget; `22_js_fgw_data.js` (generated), `23`/`24` Reading figures, `26_js_fgw_fail.js`, `26_js_fgw_lim.js` (also exports the four limiter rules as `FGWLIM`), `26_js_fgw_route.js`; scenes `40_js_sc_req.js` to `44_js_sc_bud.js`.
- `python3 extract.py <raw run dir>` redacts and compacts the raw runs (kept outside the repo) into `recordings/fgw_runs.json` and fails on anything private; `python3 gen_data.py` writes `parts/22_js_fgw_data.js` from that file only.
- `python3 recompute.py` re-derives every number the page quotes (including the four rate limiters replayed on the recorded traces); `python3 check_page.py` checks the page embeds exactly the recordings and that 33 prose numbers match them.
- From the repo root: `sh html_utils/checkpage.sh <this page folder>`; `node <this page folder>/src/check_controls.mjs <this page folder>/index.html` clicks every control in both themes and widths and checks every stage plays when scrolled into view; `node <this page folder>/src/check_stages.mjs [shots dir]` checks autoplay, stepping to the end in every mode, one list item per step, nothing moving under reduced motion, the replay widgets never moving by themselves, and the split at 1400 px; `python3 html_utils/ledger.py check <page path>` checks the knowledge ledger (`ledger.json`). `check_page.py` flags the login name, which on this machine also appears (as a first name) in the comments of the unchanged skill templates `21_js_rd_common.js` and `25_js_s3.js`: run it with a neutral `HOME` (`HOME=/tmp/x python3 check_page.py`).

## What was run (6 October 2026, Apple M1 Pro 16 GB)
- LiteLLM 1.104.0 (`litellm[proxy]`, latest on PyPI, uploaded 3 Oct 2026), openai 2.54.0, anthropic 1.11.0 (constants only), Postgres 16 (Docker, for virtual keys).
- `code/fake_provider.py`: an OpenAI-shaped server scripted to answer, sleep, fail with 429/500/503/400-context or hang; three copies (A 0.2 s, B 1.0 s, C scripted). Extends the parent's `fake_upstream.py`.
- E1 `code/e1_routing.py`: 40 requests, 4 at a time, under seven strategy settings (litellm.Router).
- E2 `code/e2_failures.py`: 8 failure cases, sequential requests (litellm.Router).
- E3 `code/e3_amplify.py`: OpenAI SDK through the proxy to a hanging provider, three client settings.
- E4/E5 `code/e4_limits.py`, `e5b_budget.py`, `e5c_noreserve.py`: rpm_limit traces and budget runs on the proxy (`code/litellm_config.yaml`; `litellm_config_noreserve.yaml` adds `disable_budget_reservation: true`).
- E6/E7 `code/e6_cache.py`, `e7_translate.py`: response cache and Anthropic-format translation on the local model `mlx-community/Qwen3-4B-Instruct-2507-4bit` (the shared mlx_lm.server, every request through the shared lock).
- Router experiment: `code/r_tasks.py` (48 questions, seed 7), `r_run.py` (local model; Claude Haiku 4.5 through `claude -p` 2.1.291 with `--tools "" --strict-mcp-config --setting-sources project --system-prompt`, one call per question, 48 calls, $0.19 API-price equivalent), `r_score.py` (LiteLLM complexity router, offline).
- OpenRouter: public catalogue only (`inputs/or_models_slim.json`, `inputs/ep_*.json`), no account, no calls.

## Departures and caveats
- The rate-limit replay needs the run's sub-second clock offset, which was not recorded: fitted (`recompute.py`, PHI); stated on the page.
- The budget runs' in-run spend reads can precede LiteLLM's batched spend write; final spends were read back from `/key/list` after all runs (`spend_later`).
- The OpenRouter shares apply the documented inverse-square rule to input prices over all listed endpoints; the docs do not say which price or how many candidates, and the page says so.
- Grading of the router experiment is lenient on units ("2500 grams" counts for 2500); Haiku's raw grade before that was 39 of 48.
- No Langfuse/OTel here: tracing belongs to the LLM observability sibling.

## Overlap fix (2026-10-19)
This page owns the gateway, fallbacks, rate limits and budgets. Moved here from ML system design (whose sections 3 to 5 are now one paragraph each with links): the gateway's duties in order and the "Gateways in production" box (Uber GenAI Gateway, Envoy AI Gateway / Agent Router two tiers, Huyen, Kong and Portkey, cost and when not to run one) in section 1; fallback planning in section 3; RFC 6585, the two-customer token example, OpenAI's reservation, Envoy's charge-after with overshoot and its policy, concurrent-stream caps in section 5; rate limit, quota and capacity refusals (Anthropic 529) and the price-table caveat in section 6; tier, context and policy rules (prices, Huyen's intent classifier, Anthropic's August 2025 routing bug) in section 10. `check_page.py` carries a needle for each moved quote.

## The 2026-11-06 pass: split layout, 3D stages (renderer v2), explained and autoplaying animations
- **Split layout** (`02_split.html`, template, after `01_head.html`; `build.sh` also writes `data-to` for `#t-tab/id` links). Split: the idea and section 1 (Fig. 1 stage), 2 (Fig. 2), the recording of 3 (failure strips), 4 (Fig. 3), the recording of 5 (Fig. 4) and its replay widget, 6 (Fig. 5), 7 (cache table), 8 (translation cards), 9 (OpenRouter filters beside the formula), the experiment of 10 (router curve). Full width: the status table and cooldown rules of 3, the outage paragraph, the three-places table of 5, the rest of 6 and 10, 11, Depth.
- **Five 3D stages** (`25_js_s3.js` v2, unchanged), each on this page's recordings or LiteLLM's source:
  - Fig. 1 (`40_js_sc_req.js`): callers, the gateway's seven stations in source order, the upstreams (group "chat", fallback group, OpenRouter); three scenarios with their own step lists (first call 7 steps, cache hit 7, failing deployment 9: the recorded single-deployment case, 503 three times, no cooldown, fallback). The camera moves in on each station. Replaces the static HTML hero and the 2D pipeline stepper, whose captions became the step lists. The budget tank and the ten-slot rate-limit column in it are illustrative and the step text says what the code does.
  - Fig. 2 (`41_js_sc_route.js`): `FGW.e1`, one step per strategy; requests stream from the router to copies A and B in proportion to the recorded counts and pile up to them; the label says what the strategy reads; price tags on the cost steps. Replaces the strategy bars; the strategy table and the bullets became the step list.
  - Fig. 3 (`42_js_sc_retry.js`): `FGW.e3`, time along x, SDK, gateway and provider rows; the nine provider calls are matched to the SDK send whose chain made them (first call after the send, then one every 5 s timeout plus backoff, which reproduces the recorded order); the user's error as a red marker; the 0-retry and 60 s cases in steps 5 and 6. Replaces the retry-layer lanes; the bullets became the step list.
  - Fig. 4 (`43_js_sc_lim.js`): `FGW.e4.burst` through LiteLLM's rule, a calendar minute, a sliding log and a token bucket (the functions of `26_js_fgw_lim.js`), as glass tanks filling (counters) or draining (tokens), with piles of accepted (since second 50) and refused requests; a 23-request replay grouped into six stretches that each play their time. New visual; the step list gives the states (bucket 1.7 left at 54 s, 2.75 at 60.5 s) derived by those functions.
  - Fig. 5 (`44_js_sc_bud.js`): `FGW.e5.waves`, the 20 calls as tiles, the budget as a glass tank, reservations orange and spend blue, three modes with their own step lists; the $0.082 reservation shown shrinking to fit. Replaces the 2D budget animation and the four bullets.
- **Long replays became widgets** (`RD.scrub`: back, forward, scrubber; no play button, no autoplay, opening on the last frame): the 40-request strategy replay and the 11-case attempt replay (closed blocks) and the four-limiter replay with its limit slider (section 5, now in the right column of a split with its own paragraph).
- **Kept 2D**: failure strips (a timeline), cache table, translation cards, OpenRouter bars with filters, router curve: tables, text and curves read best flat.
- **Motion**: templates `21_js_rd_common.js` and `99_js_tabs.js` (key `fgw-tab`); no `RD.anim` remains; stages play once half in view, pause off screen, stop on any control or at the last step, never move under reduced motion.
- **Checks**: `check_stages.mjs` new; `check_controls.mjs` no longer asserts that nothing autoplays (it asserts every stage plays in view, and clears the saved tab between widths); `check_page.py` gained four needles for the Fig. 2 step list (wall times); ledger: 21 units re-keyed to the new wording (10, 11, 19, 58, 63, 65, 66, 71, 75, 76, 126, 127, 132, 174, 177, 178, 179, 181, 323, 342; 360 to drop a quoted reading time), problems 0.

Length: Reading core 34.2 min before (7,862 words), 38.5 after (8,856); closed details 17.2, unchanged; Further reading 2.9, unchanged. The growth is the step lists (about 1,700 words over seven lists, of which about 500 sit in the hidden lists of the other scenario and budget modes, read only when chosen) and the paragraph that walks Fig. 1, which carries what the old HTML hero said in boxes; the strategy table, the section 2, 4 and 6 bullet lists and five captions were cut against them. Visuals inline (audit, SVG and cards): 8 before, 11 after, plus 5 stages on canvas.

## The 2026-10-24 rebuild to the teaching contract
Editing only, no new runs. What changed and why:
- **Top**: the core idea in one sentence and a new static hero (callers, the gateway's duties in the order a request meets them with the three decisions whose rules differ from the config's wording highlighted, model groups and a fallback group), "You need", new terms in one paragraph. The old "whole page in one screen" findings list was cut as fat: every finding is said once in its section. Provenance ("What is real on this page") is a closed block.
- **Lab tabs dissolved into Reading** (each explained one or two mechanisms): the four-limiter replay replaced the old recorded-ticks chart inline in section 5 (it also exposed that a calendar-minute window lets the same 19 through, now said); the OpenRouter endpoint chart with filters replaced the simpler inline one in section 9; the router threshold slider with a labelled curve replaced the static curve in section 10 (default lands on the measured complexity router: 42 of 48 at 25%). The strategy replay (section 2), every failed attempt (end of section 4), every budget call (section 6) and the 48-question table (section 10) are closed blocks beside their sections. Tabs now: Reading, Further reading.
- **Ownership gaps filled** (brief, OWNERS row): cascades (FrugalGPT, read 24 Oct 2026) beside routers in section 10; semantic caching and its gateway-specific risks (shared across tenants, frozen replies, invisible false hits) in section 7, linking the Caching page's Threshold lab for the measured false-hit rates; a new section 11 compares the tools by design (LiteLLM, OpenRouter, Portkey, Envoy AI Gateway / Agent Router, Azure API Management and Cloudflare AI Gateway; docs read 24 Oct 2026) and puts every volatile price, fee, roster and version in one dated table (closed).
- **No autoplay**: mode switches used to start playback (`an.play()`); removed. `check_controls.mjs` confirms no caption changes before input.
- **Moved to closed blocks**: production gateways (Uber, Envoy, Huyen), the three admission answers in their own words with Envoy's YAML and Anthropic's cache-aware ITPM, two recorded failure cases (allowed_fails 1, context window), the router approaches table in full, Sakana Fugu, the old "your setup" checklist, interview rehearsal (one new question: router or cascade).
- **Deleted as fat**: the findings summary, the common-mistakes block (each restated a section; the gateway-429 against provider-429 point moved into section 6), pointers to the removed tabs, headings restated as sentences.
- `check_page.py`: three phrase needles updated to the new wording (same numbers).

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute) | 38 min (8,792 words) | 33 min (7,566 words) |
| Reading, closed details | 2 min | 17 min |
| Other tabs | 14 min (three labs plus Further reading) | 3 min (Further reading) |
| Visuals inline | 5 | 8 (hero, request stepper, strategy bars, failure strips, retry lanes, four-limiter replay, budget stepper, router curve; plus the OpenRouter bars and translation cards) |

The core fell by 5 minutes while absorbing three lab tabs (about 10 minutes of tab reading) and gaining cascades, semantic caching risks and the tools comparison. It stays at 33 minutes because almost every unit is a recorded mechanism with its number: each section is one rule from the source, one recording that tests it, and what follows for an agent. About 900 of the core words are widget text (tables, captions, counters), which the audit counts. Cutting further would mean dropping recordings, which the ledger shows are core.

Ledger (`ledger.json`, 382 units drafted from the old page): core 294, depth 66, fat 17, owned 2 (the five rate-limit algorithms on Reliability engineering; the Stripe news on the parent), volatile 3 (kept in the dated table on this page); `ledger.py check` problems 0.

Images: none. This is a mechanism page; no physical object teaches here, and a vendor dashboard screenshot would be an unclear licence and add nothing a recording does not show.

## Update pass 2026-10-26 (update-kb)
Core 32.9 to 34.0 min (header 34). Integrated: the gateway as the prize for its provider keys, with the LiteLLM 1.107.0 signed-release compromise and what to do (section 1 costs; chain owned by Agent security section 3); OpenAI models on Vertex AI in private preview (section 3 fallbacks); Claude API `2026-10-21` (sampling parameters return 400, SDKs send `Authorization: Bearer`) in section 8; the dated table's LiteLLM row; two checklist rows. The budget-run segmented control now wraps (it overflowed at 390 px in Linux Chromium fonts). `check_page.py` flags the login name as a forbidden string, so in a cloud sandbox whose home folder name is also an ordinary English word on the page, run it with a neutral `HOME`.

2026-10-26 (final follow-up sweep): the three-refusals paragraph adds Anthropic's Priority Tier as reserved capacity (absorbed from ML system design; dated, no longer sold to new buyers as of October 2026); the retry paragraph links Reliability engineering section 14 for the SDK's own retries; the provider-version note now says Service APIs carries the version change (section 2) and the provider API comparison (section 7), and Auth section 1 the key's move to `Authorization: Bearer` (Service APIs never had that). One ledger unit added.
