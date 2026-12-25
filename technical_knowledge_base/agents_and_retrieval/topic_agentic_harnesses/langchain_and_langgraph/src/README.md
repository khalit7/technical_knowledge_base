# State and LangGraph: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `run/` and writes `50_js_st_data.js`. Kind: **lesson** (lesson 14 of the agents course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: end of `viz_ideas.md`; length: `reading_time.json`.

- **Reading**: `20_read_a` (start, 1, 2), `b` (3, 4), `c` (5, 6), `d` (7 to 9, summary). Ids and classes `st-*`; figures `51_js_st_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A4, ours), `31_tab_adv_old` (the older page's whole Reading tab, ids `rs0` to `rs13`, with lines marked "December 2026"). Its scripts `22` to `29`, `40` to `42` are unchanged; `21_js_rd_common.js` draws for both tabs.
- **Printed and run** (`run/`): `saved.py`, `keyed.py`, `asks.py`, `graph.py`, `pause.py`.
- **Around them**: `stand.py` (a script in the place of the model, `script.json`; finch's tools in the course's sandbox; `send_message` writes a line into a file; the kill), `crash.py` (`crash.json`), `person.py` (`person.json`), `twice.py` (`twice.json`), `edit_again.py` (`edit_again.json`: the fingerprint saved with the reply), `again.py` (`again.json`: a second start whose script does not repeat itself, and the graph's kills with half a second for each reply), `delay.py` (`delay.json`: the kill a few milliseconds later; what waiting for the disk costs), `sizes.py` (`sizes.json`), `sizes_small.py`. No model was run. They need langgraph 1.3.6, langgraph-checkpoint 4.4.2 and langgraph-checkpoint-sqlite 3.2.0 in an environment of their own.
- **Rerun of the older page's scripts** e1 to e5 on langgraph 1.3.6: `runs/rerun/` (`compare.py` against `data/`).
- **Checks**: `check_numbers.py` (the lesson), `check_page.py` (the older page), `check_page.mjs <shots folder>`, `check_controls.mjs`, `check_stages.mjs`.

## Things to know about the numbers
- Replies 1 to 3 are recorded (Qwen3.5-4B, closing-time, run 2), the task's last sentence, replies 4 and 5 and what the script does after a "no" or a change overnight are ours; the page says so. So no claim about how a model reacts rests on these runs.
- "async" depends on chance, on how long a reply takes and on the disk: the lesson's tables count with half a second for each reply (`again.json`); instant replies only in A2, and it says so.
- A script that repeats itself hides a lost reply: never conclude from such runs that a key protects.
- A kill is SIGKILL to the process, not a power cut.
- Corrected on the older page: the default recursion limit is 10,000 from langgraph 1.0.6 and 10,007 from 1.1.4 (it said 1.1.0 and 1.2.0).
- The older frameworks page's section 3 and its lab part on durable execution stand on lesson 8's page (`plans_and_workflows`), not here.

## Review
### 2026-12-25, round 1 (newcomer, checker, expert: `review/2026-12-25_*_v1.md`)
- **Wrong conclusion corrected**: "in all these runs the shop received one message" was true only because the script repeats itself. The rule now stands in section 4, is tried in section 7 with a second start that decides differently, and is in the summary.
- **LangGraph** in three small pieces beside our own lines; the whole file closed. The table of kills has a reason in each cell.
- **The edit done twice**: 46 edits in 28 runs (not 64) would change the file again; solved in section 5 by the fingerprint saved with the reply.
- Section 9: four lines of code for running again with recorded results; Temporal's own page for the gap. Script, step, nine messages, open call, hash, answer file, exception and the state of section 8 are explained in the main line.

### 2026-12-25, round 2 (`review/2026-12-25_*_v2.md`)
- Section 7 tells the "async" failure as one numbered story before one table; the kills in step 5 stand in a closed box. 29 of 100 is called a hard case: `delay.py` finds none when the program lives 5 ms longer. The price of "sync" is measured there, too.
- Piece 3 with fewer names; the consequence of a second decision under the same key (section 4); why "May I?" ends without saving (6); the resume call (8); why the path must be the same (9); `TranscriptChannel` came in 1.3.2.

### 2026-12-25, round 3 (`review/2026-12-25_*_v3.md`)
- Section 6: the program says "Unclear" and not "Not done" when the files have changed, because the approved call itself may have changed them; asking works for every tool. Tried in `run/approve.py` (`approve.json`), told in A3.
- Small: what the kills of section 7 do and count; the second series in the closed box; one file name for each run (2); the check for receivers without keys (4); an example of a path that is not the same each time (9).

## Ledger
329 units, 0 lost.

---

# The older page (October 2026): source notes

`sh build.sh` writes `../index.html` from `parts/` (HTML parts in name order, then every `*.js` part in its own script, `99_js_tabs.js` last).

## Parts
- `01_head.html` shared CSS (from the context_engineering sibling), `02_split.html` the split layout and stage styles (skill template, unchanged), `10_header.html` title and tab bar, `05z_errbox.js.html` error box.
- Reading: `20_read_a.html` (CSS, nav, the core idea beside Fig. 1 with its step list, new terms, findings; s1 LangChain), `20_read_b.html` (s2 beside its graph, s3 beside Fig. 2), `20_read_c.html` (s4 in two splits plus durability, s5 beside the crash replay), `20_read_d.html` (s6 beside the interrupt stepper and its two step lists, then the rules; s7 beside the stream viewer; s8), `20_read_e.html` (s9 in two splits, then the functional API), `20_read_f.html` (s10 to s12), `20_read_g.html` (closed depth: dated table, mistakes, interview; footer; closes the tab).
- JS: `21_js_rd_common.js` and `99_js_tabs.js` (the explainer-page templates, storage key `flg-tab`; 2D animations play once in view), `22_js_data.js` (generated: window.FLG), `23_js_flg_graph.js` (2D graph drawer for s2 and s9), `24_js_flg_lanes.js` (process lanes, storage chart), `25_js_flg_read.js` and `26_js_flg_agent.js` (Reading, including the interrupt stepper), `27_js_flg_lc.js` (section 1), `29_js_flg_crash.js` (section 5 replay, a widget), `40_js_fig_common.js` (2D SVG: graph layout top to bottom, nodes, edges, self-drawing arrows, the checkpoint stack and the per-step tween for Figs. 1 and 2), `41_js_fig_hero.js` (Fig. 1), `42_js_fig_steps.js` (Fig. 2, its generated step lists and closed tables); the 3D renderer `25_js_s3.js` was removed on 2026-11-19 with the last 3D stage, `39_tab_more.html` Further reading.

## Data pipeline
1. Experiments (scripts as run in `code/`; they ran from a scratchpad folder with their own uv venv: langgraph 1.2.14, langchain 1.4.3, langchain-core 1.6.7, langgraph-checkpoint 4.2.0, langgraph-checkpoint-sqlite 3.1.1, langgraph-checkpoint-postgres 3.1.2, langchain-openai 1.6.7, psycopg 3.3.6, Python 3.12):
   - `e1_supersteps.py` seven graphs with no model (stream_mode tasks + raw checkpoints); `e1b_checks.py` repair of the stuck thread and compile checks.
   - `e2_crash.py` SIGKILL mid parallel step under sync, async and exit, an exception instead of a kill, and per-step overhead of each durability mode.
   - `e3_storage.py` stored bytes per super-step over 40 agent-shaped steps, add_messages against DeltaChannel, SQLite and Postgres 16 (Docker container `flg-pg`, `--rm`, stopped after the run).
   - `e4_interrupts.py` nine interrupt cases; `e5_more.py` streaming modes, subgraphs, Command.PARENT handoff, the store, the functional API.
   - `e6_real.py` the running example with Claude Haiku 4.5 through `claude -p` (Claude Code 2.1.291, tools off, `--setting-sources project --strict-mcp-config --no-session-persistence`), killed and resumed: scenario A sync, B exit. 9 model calls.
   - `e8_lcel.py` (added 2026-10-24, no model, seconds): LangChain's Runnables, one `prompt | model | parser` call with a fake model, the `@tool` schema, a retriever over fake embeddings, stack frames and microseconds per call against plain functions, which legacy imports moved. Run in a scratch uv venv: langchain-core 1.6.7, langchain 1.4.3, langchain-classic 1.0.8, numpy; output copied to `data/e8_lcel.json`.
   - `e7_agent.py` create_agent with HumanInTheLoopMiddleware and ModelCallLimitMiddleware on the local Qwen3-4B-Instruct-2507 4-bit (mlx-lm 0.32.0, shared server on 127.0.0.1:8090, every request under the shared `mlx_request.lock`), reviewer approve_all and check_path. 14 model requests.
2. `python3 redact.py <scratchpad>/agents` copies results into `data/` and recordings into `recordings/e6/` (whitelisted init record, labelled message ids, signatures, uuids, session ids and rate-limit events dropped, paths to /work, e-mail addresses and the login name scrubbed, em-dashes to ", " (none occurred)); it fails on any leak.
3. `python3 extract.py` writes `parts/22_js_data.js` from `data/` and `recordings/` only.
4. `sh build.sh`, then `python3 check_page.py`, `node check_stages.mjs` (2026-11-06, updated 2026-11-19: Figs. 1 and 2 and the interrupt stepper play in view at 1400, 920 and 390 px and step to their end in every mode with one list item per step, nothing moves under reduced motion, the crash widget does not play, every split is two columns at 1400) and, from the repository root, `node <page>/src/check_controls.mjs <page>/index.html` (every control at 390 dark and 920 light, card screenshots into `.shots/`). `check_page.py`: data part regenerates identically and is embedded; every recording's result text, tokens and cost appear once; each cost reproduces as input x $1 + output x $5 per MTok (Haiku 4.5 list price, no cache use); prose numbers match data (2026-11-06: also Fig. 1's step list: run A's times, calls, cost, 7 checkpoints and 19 writes); no em-dash or private string anywhere in the folder.

## Inputs
- `inputs/research.md` primary-source checks of the old page and history (by a research helper, 2026-10-06).
- `inputs/version_diffs.json` default recursion limit and feature presence in the 0.6.11, 1.0.0, 1.1.0 and 1.2.0 wheels.

## Departures from the method
- The child-page method suggests real model data where possible: here most mechanism experiments deliberately use no model, because exact, repeatable traces of the runtime teach the mechanism better than a model's variance; real model calls are used where cost and loss matter (Crash lab) and for create_agent (local model).
- No `recompute.py`: the page shows no fitted or derived defaults; `check_page.py` does the recomputation that exists (cost from tokens and list prices, prose against data).

## The 2026-11-19 pass: Figs. 1 and 2 drawn flat
Both 3D stages were wide graphs of named nodes, which the 3D rule (`visuals/three-d.md`, 2026-11-19) excludes: depth carried no information (parallel nodes stood one behind the other, state columns and slab stacks are counts that read as flat bars), and the camera made labels collide. Both are now 2D SVG step animations (`RD.anim`, cards `flg-h-card` and `flg-s-fig`, step lists `sx-hero` and `sx-s-<graph>` unchanged), with the same data, steps, figure numbers and captions: the graph top to bottom (inside the process band in Fig. 1), the model, state and checkpointer beside it at 560 px and wider, below it on a phone. Fig. 2 plays plan, execute and update inside each step's tween, marked by three phase pills; the pending writes stay in their tray, faded, after the update. `check_stages.mjs` now checks both as 2D animations (STAGES is empty); `check_controls.mjs` screenshots the new card ids. Ledger key 274 re-keyed to the new Fig. 2 note.

## The 2026-11-06 pass: split layout, 3D stages (renderer v2), explained and autoplaying animations
- **Split layout** (`02_split.html` after `01_head.html` in `build.sh`). Split: the idea (Fig. 1 beside the core sentence and its step list), 1 (text beside the prompt | model | parser card), 2 (text and code beside the drawn graph), 3 (Fig. 2 beside the text, the graph picker and the generated step lists), 4 twice (beside the checkpoint viewer; beside the storage chart), 5 (beside the crash replay), 6 (beside the interrupt stepper, card `s3stick`, sticky at every width through a page rule), 7 (beside the stream viewer), 9 twice (beside the create_agent graphs; beside the transcript viewer). Full width: new terms and findings, LangChain's tool and retriever outputs and cost, durability modes, the interrupt rules table and Command, 8 (a table), the functional API, 10 to 12 and the closed depth. Detail blocks that used to sit inside right-hand cards (calls, database at the kill, recording notes, the first request, the interrupt payload) moved to the left column, so no sticky card is taller than the window.
- **Two 3D stages** (`25_js_s3.js` v2, unchanged; scenes `40` to `42`), on the page's own recordings:
  - Fig. 1 (`41_js_sc_hero.js`, replaces the static SVG hero): the running example's graph on the floor (laid out as `FLGG.LAYOUT.real`), its shared state as columns in front, the model as an upright glass plate behind the diagnoses, the SqliteSaver as a stack of checkpoint slabs with the pending write and the interrupt as chips beside it, the process as a tinted floor plate. Seven steps play run A of section 5 (`FLG.e6.runs.A`): input, super-step 1, both diagnoses with one returning and saved as a pending write, the SIGKILL, process 2 resuming with only the lost call rerun and the reducer joining both diagnoses, propose_fix then interrupt(), process 3 approving. Times, calls, cost and the stored totals (7 checkpoints, 19 writes) are drawn from the data; slab counts per step follow LangGraph's checkpoint sequence (-1 and 0 for the input, one per finished super-step; the interrupt is a write, not a checkpoint), which ends on the recorded 7.
  - Fig. 2 (`42_js_sc_steps.js`, replaces the 2D super-step player and `28_js_flg_steps.js`, deleted): seven recorded graphs (`FLG.e1`), one step per checkpoint: the input, one step per super-step, then the end (or the failed update). Each super-step plays plan (triggered nodes outlined, trigger flows along their edges), execute (nodes run, pending writes land on a glass tray and flow to the checkpointer) and update (writes flow into the state's channel columns, whose height is the channel's version, and a checkpoint slab drops in) during its tween. The seven step lists are generated from the same checkpoints and swapped by the graph picker; the old per-frame caption and channel table became the step list plus a closed "Channels, versions and pending writes at this step" block (with versions_seen and the summary table).
- **Section 5's crash replay is a widget** (long-replay rule: 14 and 17 events): it never plays by itself, opens on the end of the run, and keeps its live caption; Fig. 1 plays the sync run in seven explained steps.
- **Section 6's interrupt stepper** keeps its nine frames per mode, now explained by two step lists (`sx-int-b`, `sx-int-a`, swapped by the mode toggle); the per-step caption was removed.
- **Kept 2D**: the drawn graphs of sections 2 and 9 (static structure that reads fully flat), the storage chart (a curve on axes), the crash lanes (a timeline), the prompt | model | parser card, checkpoint JSON and stream events (text). Code and API tables stay text.
- **Checks**: `check_controls.mjs` never-autoplay assertion inverted (the interrupt stepper must play in view, never under reduced motion; the crash widget must not); new `check_stages.mjs` (adapted from the Claude Agent SDK page); `check_page.py` checks Fig. 1's numbers and its login-name scan is now case-sensitive (the templates cite the page owner by his capitalised first name). Ledger keys 102, 274, 276 and 329 re-keyed to the reworded figure notes.
- **Length**: Reading core 31.8 min before (7,318 words) and 34.7 after (7,981 words a reader sees; the audit counts 9,022 because it includes the six hidden step lists of Fig. 2 and the hidden interrupt list); closed details 9.6 to 9.8. The growth is the step lists (Fig. 1 269 words, Fig. 2 about 165 per graph, the interrupt stepper 90), which carry what the old captions said one frame at a time plus the numbers each step draws. Header now says 35 min.

## Rebuild to the teaching contract (2026-10-24)
What changed and why:
- **Top**: the core idea in one sentence and a hero figure (`#flg-hero`, static SVG at the measured width: LangChain over StateGraph over the plan/execute/update loop, pending writes and checkpoints into the checkpointer, resume back to plan); "You need"; the old "in one screen" table became the new-terms table (term, what it is and why, section).
- **Section 1 rewritten** around what the page owns but barely taught: LangChain's Runnable interface, LCEL, the model, tool and retriever abstractions, and what they cost, measured (`e8_lcel.py`): one `prompt | model | parser` call drawn stage by stage with the real values, the `@tool` schema, a retriever, 0.2 ms and 6 against 2 stack frames per call. The release chronicle, funding, downloads, adoption and pricing moved to one closed dated table (volatile).
- **Lab tabs moved inline**: the Super-step lab's seven-graph player replaced the two-graph reducer card in section 3 (versions_seen and the per-graph table in closed blocks); the Crash lab's replay replaced the static two-run lanes in section 5 (every call, the database at the kill and the recording notes in closed blocks). Each explained one mechanism, so it belongs beside the claim. Tabs now: Reading, Further reading.
- **Predictions before widgets** (fan-out order, the join count, calls started with exit, e-mails sent); the crash answer is stated under the card.
- **Section 12** now opens with a comparison table (need, what a plain loop makes you build, what LangGraph gives), the "when a graph beats a plain loop" judgement this page owns; criticisms follow, with the measured cost of what is left of the abstraction tax.
- Mistakes became a closed one-line checklist (each is taught in a section); interview questions stay closed.
- Agent memory layers: the old page merged into Context engineering (same id now resolves there); section 10 and Further reading name Context engineering, section 8, and the Mem0 ADD-only finding is left to it (ledger `owned:`).
- Templates: `21_js_rd_common.js` and `99_js_tabs.js` replaced by the skill's (the old controller autoplayed once in view). SVG labels raised to 10.5 px or more.

Length: Reading core 32 min before (plus 6 closed, plus 7 in two lab tabs) and 32 min after (plus 10 closed, no lab tabs). The core absorbed the two labs' explanations and a new LangChain section the page owned but lacked, while the chronicle, adoption, built-in middleware list, schemas, mistakes and calls tables moved to closed blocks. Every remaining core paragraph carries a mechanism or a measured result that the sections after it depend on; the ledger has 224 core units and only 33 fat, so this is a dense page rather than a padded one, and the right length.

Ledger (`src/ledger.json`, `python3 html_utils/ledger.py check` problems 0): 329 units: core 224, depth 49, volatile 22 (all in the dated table on this page), owned 1 (Context engineering), fat 33; units 322 to 329 were added by hand for script-rendered tables.
