# Source of "A circuit end to end: which heads pick the indirect object, and is anything left out?"

Lesson 8 of the interpretability course (page prefix `it8`). Build with `bash src/build.sh` (needs `l8/out/*.json`; the runs themselves are not needed to build).

## Built as lesson 8 (2026-12-16 course)

New page, built 2027-01-02. Eight core ideas: the circuit, path patching, zero/mean/resample ablation, faithfulness, backup heads, completeness, minimality, automatic circuit discovery (ACDC and edge attribution patching). The title sharpens the course plan's "A circuit end to end: indirect-object identification" into the course's "name: plain question" form.

What the runs showed (all numbers on the page come from `l8/out/` through `l8/make_l8_data.py`):
- GPT-2 small on Wang et al.'s regenerated prompts: mean LD 3.65 over 10,000 (published 3.56), IO above S 99.4% (99.3%).
- Path patching with a rule fixed before the runs (5% of the LD, draw A) recovers the name movers, negative name movers, the four S-inhibition heads, two duplicate-token, two induction and one previous-token head; the rule was revised once after seeing that it merged S-inhibition into the name movers (first output kept, `gpt2_discover_v1.json`).
- Wang et al.'s circuit kept alone: 90% of the LD on 5 new draws (published 87%); random 26-head circuits at most 11%; our 23-head circuit 65%; the naive circuit (no negative or backup heads) 117%.
- The three name movers knocked out: the LD barely moves (published: a 5% drop); 11.8 turns positive, backup heads grow.
- Completeness fails, by less than published: Wang et al.'s four greedy sets score 1.28 to 1.80 on our test draw (they report up to 3.09), our greedy search at most 1.17, random halves at most 0.98; clear against zero, cannot tell against random halves. Minimality follows Wang et al.'s scores (rank correlation 0.93), two backup heads near zero in both.
- magpie (3 seeds, found on half A, tested on half B): the same roles in 5 to 7 heads, backup heads included; faithful; not complete in seed 1; ACDC at tau 0.01 keeps every circuit head plus 4 to 10 others.
- ACDC on GPT-2 small (draw 21): tau 0.1 keeps 7 heads, all in Wang et al.'s circuit; 0.03 keeps 28 heads, 22 of the 26; 0.01 keeps 245 edges on 47 heads, all 26. The graph implementation is checked in out/graph_check.json (every edge kept reproduces the model to 3e-5).

## Files
- `build.sh`: data, then parts, then numbers (`@@key@@` from `l8/out/prose.json`) and the reading line. Fails on a key with no number (`L8_DRAFT=1` fills them with [pending] for a draft).
- `parts/`: `01_head`, `02_split`, `10_header`, `20_read_a` (styles, section menu) to `20_read_l` (claims, verdict table, Summary for later), `20_read_z`, `30_tab_adv_a` (Advanced), `39_tab_more` (Further reading), `21_js_rd_common.js`, `22_js_it8_data.js` (written), `24_js_it8_figs.js` (figures), `99_js_tabs.js`.
- `l8/cm.py` (hooked GPT-2 small and magpie, checked against the reference implementations), `l8/data.py` (Wang et al.'s prompts from their `ioi_dataset.py`; magpie's 200 prompts and ABC twins), `l8/circ.py` (knock-outs, path patching, the discovery rule, copy scores, attention), `l8/graph.py` (the edge graph, EAP, ACDC), `l8/graph_check.py`.
- Runs (world venv; card 0 under the bench lock, or CPU): `gpt2_run.py behaviour|discover|evaluate|greedy`, `gpt2_graph.py eap|acdc|verify`, `magpie_run.py <seed>`, `magpie_graph.py <seed> <tau>`, `examples.py`. Logs and large files in `~/kb_data/interp/l8/` (PROGRESS.md there is the run log).
- `inputs/ioi_lists.json`: the names, places, objects and templates taken from Wang et al.'s code.
- `lesson_plan.md`, `terms.json` (term order), `ledger.json`, `viz_ideas.md`.
- Automatic search, run alone (draws 22 to 26): ACDC's best circuit (tau 0.01, 245 edges) keeps LD 0.80 to 1.11 against the whole model's 3.46 to 3.79; EAP's top edges of the same counts about 0. EAP's head ranking: AUC 0.97 to 0.99 over draws 21 to 25. ACDC at tau 0.003 was stopped unfinished (not on the page).

## Checks (2027-01-02)
Reading 30 min, plus 8 in closed asides; Advanced 7. term_order 0 problems; ledger 444 units (core 370, depth 64, fat 10), 0 problems; checkpage fail=0; verify_layout 0 problems; cut_tables ok at 1280 and 1400; screenshots looked at (1400 light and dark, 920, 390 dark). check_stale not run: the page is not in pages.json yet.

## Review v1 (2027-01-02)
Applied fixlist_v1 (20 items). New runs: `gpt2_run.py probs` (CPU; LD and P(IO) for every circuit and knock-out on draws 11 to 15, the 13-head naive circuit of Wang et al.'s section 4.3, completeness of the five best sets on every draw against K = empty and random halves; out/gpt2_probs.json); `magpie_run.py 0|1|2` rerun with the role rule's 0.2 minimum attention share (circ.discover att_min) and P(IO). The rule change, the 5% bar's status and magpie as the unseen test are now said in the main line. Section 8's per-threshold numbers, section 4's above-100% warning, section 5's backup naming and section 2's head-by-head comparison moved into closed asides to keep the main line at 30 minutes.

## Review v2
- Completeness verdict (lead's decision): not complete by Wang et al.'s criterion (clear against K = empty); greedy against random halves: cannot tell. One sample of random halves in the text (gpt2_probs.json); figure 8's 50 halves labelled.
- Receiver table and draw A / test draws defined in section 2; minimality So far is a description, not a verdict.
- Control `python gpt2_graph.py verify_paper` (CPU, ~3 min): Wang et al.'s circuit under the edge-level run-alone test, draws 22..26 -> out/gpt2_verify_paper.json.
- Checks: term order 0, ledger 460 units 0 problems, checkpage fail=0, verify_layout 0, cut_tables ok 1280/1400. Reading 30 min + 14 closed, Advanced 8.
- Review v3: figure 8 plots gpt2_probs_pts.json (the verdict's halves and sets, draws 11..15); `python gpt2_run.py probs_pts` (CPU, ~7 min).
