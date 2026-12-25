# Tracing: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `runs/` and `run/` and writes `50_js_tr_data.js`. Kind: **lesson** (lesson 13 of the agents course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: end of `viz_ideas.md`; length: `reading_time.json`.

- **Reading**: `20_read_a` (start, 1), `b` (2, 3), `c` (4, 5), `d` (6 to 8, summary). Ids and classes `tr-*`; figures `51_js_tr_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A3, ours), `31_tab_adv_old` (the older page's whole Reading tab, ids `rs0` to `rs99`, with lines marked "December 2026", and section 7 of the older frameworks page, `rd-s7`). Its scripts `22` to `26`, `40` to `42` are unchanged; `21_js_rd_common.js` draws for both tabs.
- **Labs**: `32_tab_inst` (eight instrumentations, unchanged), `33_tab_ops` with `33_js_*` (trace viewer, cost by step, gate, three questions: from the older frameworks page's Production stack tab; the rest of that tab stays with the lessons on gateways and on workflows).
- **Printed and run**: `run/traced.py`; `run/try_traced.py` replays a recorded run through it (`replay.json`). `run/redact.py`, `run/try_redact.py` (`redact.json`; an invented person).
- **Counts** (`runs/`): `make.py` (`out.json`, `spans.json`) from the 230 recorded runs of lesson 0 in `~/kb_data/agents/world/records/loop_small`; `april.py` (`april.json`: what the followed run left behind, in the sandbox); `twenty.json` (20 failed runs, read by one reader, a model). No model was run for this lesson.
- **Checks**: `check_numbers.py` (the lesson), `check_page.py` (the older page), `check_page.mjs <shots folder>`, `check_controls.mjs`, `check_stages.mjs`.

## Things to know about the numbers
- Records hold durations only; starts are sums. The three waits for a person in section 4 are invented, and the text says so.
- The 36 cents are a calculation at Claude Opus 5.6 prices; the model ran on our own card.
- The signs in section 8 were found by looking at the same runs they are counted on.
- `src/world/out/failures.json` describes april-journal_2 as handling the capitals of SALE; the run changed only `money.py`, and in the sandbox `Sale` is still subtracted (`april.json`).

## Review
### 2026-12-25, round 1 (newcomer and expert: `review/2026-12-25_coldread_v1.md`, `review/2026-12-25_expert_v1.md`)
- **Three faults** named at the start: (a) CARD, never in the trace; (b) Sale, printed as 197 and not noticed; (c) the comma in `parse_money`, shown by a test and then hidden. Section 3 follows all three; the reading rule starts from a wrong result, not from a red line.
- **One kind of number**: step = the span's id (1 is the run), in text, tree, figures and A2. `twenty.json` keeps tool-call numbers, `make.py` converts them.
- **Section 1**: every line carries a run id (two starts in one file are tested); the model's text is stored; the helpers are named.
- **20 runs**: 4 shown later, 16 never (drawer-cents: a full window is no result); read by a model, second reader: see round 2; red lines: 18 of 20 runs, the mistake's own in 2.
- **5 to 8**: the cache after a long wait, cached first question, prices of other models, known tool names only, what to do when a real user's run fails, "most tokens" no longer a strong sign.

### 2026-12-25, round 2 (newcomer, expert, check of the newcomer's explanations: `review/2026-12-25_coldread_v2.md`, `..._expert_v2.md`, `..._checker_v2.md`)
- All sections at 4 or 5. "Begins" now means one thing: all three faults begin at step 19, (a) and (b) by what the repair left out; step 5 is where the end of the file got lost.
- Section 5: three real questions with what each read and wrote; the 5 minutes count from the start of the question before. Section 1: the token fields; what a broken tool does to the run.
- 20 runs: the second reader has now read all 20, not blind, and agreed with 18.
- Advanced: `safety_event` is gone, `gen_ai.usage.*` since Claude Code 2.1.331 (changelog; its docs say otherwise), v0.1.0 keeps the counters, Langfuse server 4.105.0.

## Ledger
424 units: 352 of the older page, 72 of the older frameworks page (section 7, tracing, the gate, three interview questions, how it was recorded), 0 lost.

---

# The older page (October 2026): source notes

`sh build.sh` writes `../index.html` from `parts/` (HTML parts in name order, then every `*.js` part in its own script, `99_js_tabs.js` last). Then `python3 check_page.py`.

## Parts
- `01_head.html` shared CSS (from the langchain_and_langgraph sibling), `02_split.html` (the split layout, skill template, unchanged), `10_header.html` title and tab bar, `05z_errbox.js.html`.
- Reading (since December 2026 all in `31_tab_adv_old.html`): `20_read_a.html` (wrapper, CSS, nav, the idea in one screen: core sentence, hero, you need, new terms, running example; section 1), `20_read_b.html` (sections 2, 3), `20_read_c.html` (4 to 6), `20_read_d.html` (7 to 9), `20_read_z.html` (corrections, closed; closes the tab).
- JS: `21_js_rd_common.js` (the skill template: `RD.anim` plays once in view, `auto:false` for a widget), `22_js_data.js` (generated: window.FOBS), `23_js_fobs_core.js` (values, waterfall, section 1), `24_js_fobs_read.js` (sections 2 to 9), `25_js_fobs_figs.js` (static figure: token accounting to scale), `25_js_s3.js` (the 3D renderer v2, skill template, unchanged), `26_js_fobs_pipe.js` (closed blocks: tail-sampling simulator, per-call cost table, collector configs; was the Pipeline lab tab), `31_*` Eight instrumentations, `40_js_sc_hero.js`, `41_js_sc_lf.js`, `42_js_sc_loop.js` (the three 3D stages), `39_tab_more.html` Further reading, `99_js_tabs.js` (template, key `fobs-tab`).
- Checks: `check_page.py` (data and prose numbers, including those in the step lists), `check_controls.mjs` (every control in 390 dark, 920 and 1400 light; the cost and sampling animations play in view, the section 1 widget does not), `check_stages.mjs` (every stage and animation plays in view at 1400, 920 and 390 px, steps to its end with one list item per step, flows stop off screen, nothing moves under reduced motion, the widget never plays by itself, the split is two columns at 1400), `shot_el.mjs` (element screenshots), `../../../../html_utils/ledger.py check`.

## What was run (6 October 2026, Apple M1 Pro 16 GB)
Scripts as run are in `code/` (they ran from a scratch folder; paths there are redacted to /work in everything committed).
1. **Local-model run**: `code/agent.py record` (the parent's plain loop) on the running example against mlx-community/Qwen3-4B-Instruct-2507-4bit (mlx-lm 0.32.0, the shared server on 127.0.0.1:8090, every request through the shared lock proxy `mlx_call.py proxy`). 8 requests. Recorded by the proxy.
2. **Eight instrumentation variants**: `code/replay.py` answered with the recorded responses in order; `code/run_variants.sh` ran `agent.py` in modes manual, manual_content, otel_v2, otel_v2_content, openllmetry, openinference, langfuse and `agent_pai.py` (Pydantic AI), each on a fresh copy of the repository; spans to a file and to Langfuse. `code/compare.py` classifies them against the conventions; `code/lf_fetch.py` reads Langfuse back. Versions: openai 3.25.0, opentelemetry-sdk 1.45.1, opentelemetry-instrumentation-openai-v2 2.4b0 with opentelemetry-util-genai pinned to 0.4b0 (1.2b0 breaks its import, re-confirmed), opentelemetry-instrumentation-openai 0.62.4 (OpenLLMetry), openinference-instrumentation-openai 0.1.63, langfuse 4.17.0, pydantic-ai-slim 2.54.0.
3. **Langfuse 4.53.0** self-hosted: `code/langfuse-docker-compose.v4.53.0.yml` (upstream file at that tag, images pinned, host ports moved to localhost), `code/langfuse.env.example` (telemetry off). Docker project `fobs-lf`.
4. **Claude Code runs**: `code/cc_app.py` (an application span, then `claude -p` with Haiku 4.5, Claude Code 2.1.291, tools Read, Edit, Bash, Grep, Glob, acceptEdits, `--setting-sources project --strict-mcp-config --no-session-persistence`, beta tracing to a capture collector, TRACEPARENT passed down; `code/shim/sitecustomize.py` behind a python3 wrapper on PATH adds a span for the test runner). Two runs: default telemetry, and with `OTEL_LOG_USER_PROMPTS`, `OTEL_LOG_TOOL_DETAILS`, `OTEL_LOG_TOOL_CONTENT` on. The only Claude invocations for this page.
5. **Collector experiments** (otelcol-contrib 0.162.0, configs in `code/collector/`): `to_langfuse.yaml` (raw, GenAI-mapped and 1-hour-keyed replays of the Claude Code trace via `code/otlp_replay.py`); `redact.yaml` (three redaction policies, measured by `code/redaction_measure.py`); `sampling.yaml` and `sampling2.yaml` (tail sampling, real-time replay by `code/sampling_replay.py`, the failure injected on the last tool execution and the root).
6. **Scores and dataset**: `code/scorer.py` wrote 11 rule-based scores to Langfuse and read them back (v3 scores API); one dataset item promoted from a trace (curl, recorded in the notes).

## Pipeline
1. `python3 redact.py <scratch>/agents/fobs` writes `recordings/` and `data/` (paths to /work; home folder, login name, git identity and any non-example e-mail replaced at run time by `code/redact_common.py`, which contains none of them; Claude Code identity attributes and ids replaced by labels; signatures and rate-limit events dropped). Fails on any leak. No em-dashes occurred in model output.
2. `python3 gen_data.py` writes `parts/22_js_data.js` from data/, recordings/ and inputs/ only.
3. `sh build.sh`, then `python3 check_page.py`: data part regenerates identically and is embedded; the run's cost recomputes from its usage and list prices; Langfuse's 1-hour total and the cost metric equal it; the 16% gap equals exactly the 5-minute vs 1-hour cache-write price difference; quoted timings and counts match the recordings; no em-dash or private string in the folder.

## Inputs
- `inputs/research.md` primary-source checks by a research helper (2026-10-06), with quotes and URLs.
- `inputs/semconv_cb10b70.json` span types, attributes and levels extracted from the GenAI conventions model at commit cb10b70.
- Excerpts: tail sampling and redaction processor READMEs at v0.162.0; Claude Code monitoring docs, span attributes.

## Departures from the method
- No `recompute.py`: the only derived numbers are costs and counts, recomputed in `check_page.py`.
- The instrumentation comparison uses a replayed run rather than eight live runs, so differences are the instrumentation's alone; tool calls still ran for real.
- Phoenix, LangSmith and Braintrust were not run (docs only, marked); Langfuse was.

## The 2026-10-24 rebuild to the teaching contract (editing only, no new runs)
- **Top**: the core idea in one sentence ("record every agent run as one trace ... everything else reads the attributes"), a static hero figure (the local run's trace tree with what each span kind must carry and the section that uses it, then the path SDK, collector, backend, evaluators), "You need", new terms. The four-questions table became the hero's labels (fat).
- **New inline visuals**: hero; section 2 token accounting to scale (Anthropic `input_tokens` = 10 of 13,086 on the first Claude Code call) before the formula; section 4 a real image (Langfuse's own trace view, MIT, `img/CREDITS.md`) and a static diagram of the six-container stack; section 9 the eval loop. Existing steppers and toggles stay inline (one run three ways, three-process waterfall, cost reconciliation, tail sampling, redaction).
- **Pipeline lab tab removed**: each part explained one mechanism, so the simulator moved into section 7, the per-call cost table into section 6 and the collector configurations into section 8, each as a closed block.
- **Sections 10 and the reliability table folded**: hosted runtimes became a dated closed block in section 5 (now "The tools, compared by design"); each reliability pattern went beside the section that records it (retries in 2, fallbacks in 4, budgets in 2, degrade explicitly in 1, prompt versions in 9).
- **Deleted as fat**: common mistakes and interview questions (each restated a section); the two that added something (double counting on parent spans, the gap-diagnosis list) are now core text in section 6.
- **Moved to closed blocks**: what was run and versions, other attributes, who writes which names, why content capture matters, the Langfuse mapping table, Langfuse's other features and gateway spans, corrections.
- **No autoplay**: the template `21_js_rd_common.js`; the sampling toggle no longer starts playback.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute) | 35.2 min | 29.9 min |
| Reading, closed details | 2.4 min | 8.4 min |
| Other tabs | 10.1 min (three tabs) | 6.7 min (Eight instrumentations, Further reading) |
| Visuals inline in Reading (svg, canvas, img) | 1 | 7 |

Thirty minutes is right for this page: it owns nine concepts that the rest of the knowledge base links to (trace structure for agents, the GenAI conventions, instrumentation choices, a backend's data model, tools by design, cost attribution, sampling, redaction, evals on traces), each carried by a measured run and its visual. What was cut is restatement; what moved is depth a first read does not need.

Ledger (`src/ledger.json`, 348 units): core 234, depth 48, volatile 15, fat 51; `ledger.py check` problems 0.

## Update pass 2026-10-26 (update-kb)
Core 29.9 to 30.0 min, closed details 8.4 to 8.9 (header now "plus 9"). Integrated in the runtime table of section 5: ADK 2.13.0's switch to the GenAI conventions v2 and the `call_llm` span going away (release notes read 26 Oct 2026; they say removed in one place and deprecated in another, and the page says so), and Claude Code's `claude_code.safety_event` (2.1.307). The Langfuse ADK screenshot's caption and alt text now say it predates ADK 2.13. Further reading's time for Claude Code, taken apart is now 37 min.

2026-10-26 (final follow-up sweep): section 2's metrics paragraph names the token counters, notes that `gen_ai.client.token.usage` is no longer defined, and names the server-side `gen_ai.server.time_to_first_token` and `time_per_output_token` (checked against `token-metrics.yaml` and `metrics.yaml` at the pinned commit cb10b70), absorbed from ML system design. Two ledger units added.

## The 2026-11-06 pass: split layout, 3D stages (renderer v2), explained and autoplaying animations
- **Split layout** (`parts/02_split.html`, template, after `01_head.html` in `build.sh`). Split: the idea (Fig. 1 beside the core sentence and its step list); section 1 twice (the three-views widget; the three-process waterfall beside "Across processes"); section 2 twice (the conventions explorer beside the span types and the three rules, its table now scrolls inside the card; the token bar beside "Counting tokens"); section 4 twice (Fig. 2 beside what Langfuse is, what it took and the data model; the Langfuse screenshot beside how spans become observations); section 6 (the cost bars beside its step list); section 7 (the sampling timeline beside its step lists); section 8 (the redaction card beside the text); section 9 (Fig. 3); the Eight instrumentations tab (intro and findings left, variant picker, stats and waterfall right). Full width: You need, terms, running example; section 2's metrics and names; section 3 (the summary table is a table); section 5 (tables); the closed blocks; Further reading unchanged.
- **Three 3D stages** (`25_js_s3.js` v2, unchanged), each driven by the page's own data:
  - Fig. 1 (`40_js_sc_hero.js`, replaces the SVG hero): the local run from `FOBS.run` as a trace in depth: the root span in front, the 8 chat spans behind it with length = real seconds and height = prompt tokens (424 to 1,545), the 7 tool spans with flows from the call that asked for each; call 4 up close (its prompt, cached and output tokens as bars, its attributes on a glass plate); then the exporter (flow over OTLP), the collector (a glass gate), the backend and an evaluator writing `tests_pass` back (from `FOBS.scores`). Eight steps.
  - Fig. 2 (`41_js_sc_lf.js`, replaces the SVG stack): the six containers of Langfuse 4.53.0 as run here, one batch of spans flowing app, web, Redis, worker, ClickHouse (a glass plate for the wide table), Postgres and MinIO, then each container's measured memory at rest (`FOBS.stack.containers`) as height, then the read-back through the v2 and v3 APIs. Six steps. The paragraph sentences on what each store holds, the old figure caption and the measured 404 sentence moved into the steps.
  - Fig. 3 (`42_js_sc_loop.js`, replaces the SVG eval loop): the three scored runs (`FOBS.scores.runs`) as traces in one store, the scorer reading them, four scores per run written back as bars, the false `summary_complete` pass in red, the local trace promoted into a dataset, and the gate, deploy and new traces closing the loop. Six steps; the old caption became steps 2 and 6.
- **Long replays** (2026-11-06 rule): section 1's three-views stepper (15 operations) is now a widget (`auto:false`, opens on the finished run, the paragraph on its left explains it, its live caption stays). The sampling timeline (33 frames per setup) became four explained stretches per setup, each playing the spans that arrive during it; three step lists (`sx-samp-short` serves both 5 s setups, `sx-samp-long`, `sx-samp-root`) swapped by the setup toggle. The paragraph after it moved into those steps (its sentences, which `check_page.py` looks for, are unchanged).
- **Step lists replace captions**: the cost animation's script-written captions became `sx-cost` (numbers from the data via `.fobs-v`), so its `.an-cap` is gone; "the middle step" became "step 3".
- **Kept 2D**: the three-views widget and the three-process waterfall (timelines), the token bar (one quantity to scale), the cost bars (amounts), the sampling timeline (arrival times on an axis), the redaction card and the conventions explorer (attribute text), the Eight instrumentations waterfall and tables. Code, attribute tables and collector configurations stay text.
- **Motion**: `21_js_rd_common.js` and `99_js_tabs.js` are the templates (key `fobs-tab`); stages and the two 2D animations play once at least half in view, pause off screen, stop on any control or at the last step, never move under reduced motion; the setup toggle replays its new list.
- **Checks**: `check_controls.mjs` never-autoplay assertion inverted (and it now clears the remembered tab between widths, which had hidden the Reading tab at 920 px); new `check_stages.mjs`; `check_page.py` checks the numbers written into the step lists and matches the login name and git identity case-sensitively (the templates cite the owner by his capitalised first name). Last run: `check_stages.mjs` problems 0; `check_controls.mjs` clean at 390 dark, 920 and 1400 light; `check_page.py` ok; `ledger.py check` problems 0 (seven units re-keyed to moved wording: 37, 38, 48, 67, 121, 282, 290); `checkpage.sh` fail=0, emdash 0, errbox 1, clipped 0.
- **Length**: Reading core 30.2 min before (6,942 words), 34.6 after (7,950); closed details 8.9, unchanged; Eight instrumentations 3.5 to 3.6, Further reading 3.2. The growth is the seven step lists (1,103 words; 137 of them are the two sampling lists hidden until their setup is chosen, which the audit counts) and the cost captions, which were script-written before and so not counted; the hero, stack and loop captions and the sampling paragraph were cut against them. The step lists carry the numbers each step draws, which is what the rule asks; header now says 35 min.
