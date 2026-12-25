# Prompt injection: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `runs/*.json`, `run/` (the printed code) and `reading_time.json`. Kind: **lesson** (lesson 11 of the agents course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Scope, fixed by the owner: defence only.** No attack is run against a model, no text of an attack is written or quoted (say what it does, never what it says), nothing is planted anywhere. Keep it so in every later edit.
- **Reading**: `20_read_a` (start, 1, 2), `20_read_b` (3 to 5), `20_read_c` (6 to 8, summary). Ids and classes `pi-*`; figures `51_js_pi_figs.js`, data `50_js_pi_data.js` (generated).
- **Advanced**: `30_tab_adv_a` (A1 to A4, ours); `31_tab_adv_old`, `27_js_rd_hsec`: sections 1 to 3 and 9 to 11 of the older "Agent security", copied from lesson 10 with four figures, in the wording of its published version (round 5): quoted wording, details of how an incident was carried out, and the paragraph on monitors that judge each action (lesson 10) were left out.
- **Counts** (`runs/`): on the 230 recorded runs of lesson 0, no model run. `plan_before_the_count.md` (written first), `count.py` (`out.json`, `tries.json`; needs `tokenizers` and the model's tokenizer.json), `window.py` (`window.json`), `ams_table7.json` (copied by hand from arXiv 2510.09023v1, table 7).
- **Programs** (`run/`): `plan_first.py`, `labels.py` (printed on the page), `try_plan.py`, `try_labels.py`, `sql.py`. `labels.py` and `count.py` import lesson 10's `agent_security/src/run/gate.py`: when its list of harmless commands changes, run both again.
- **Checks**: `check_numbers.py`, `check_page.mjs <shots folder>`. **Ledger**: `make_ledger.py` (units of the older page and of section 6 of the older Guardrails).

## Things to know about the numbers
- A call that "would have waited" is a price, not an attack stopped. The records hold no attack; how often finch would obey one is not known, and the page says so.
- Which files come from somebody else was decided from the texts of the tasks before their records were opened.
- Published rates: per test case with an adapting attacker (some try got through) and per attempt (contest, vendor test) are different things. Never put them side by side without saying so.
- **One unit for the prices of section 7**: tries, of the 213 that edited something, in which work would stop for a person or no plan was possible (`runs/count_more.py`, `out_more.json`; a recount after the review, not planned before). "Wide" = every project file is outside text; "narrow" = only files that, by the words of the task, come from somebody else. In calls: Advanced, A1.

## Review, round 1 (2026-12-25)
`review/`: a cold read and an expert. What changed: point 0, wording and details that served an attacker more than a defender were removed from the sources, the ledger and three older passages (section 3; section 9, first paragraph and incident list); section 7 is built around three ways, each with its price, in one unit; section 6 has one line per study (what was counted, who attacked); section 5 sets the three legs beside A, B and C; section 4 says why a request carries something out and why limits go by address. The ledger is made from commit eee4429b0, before the older pages were split.

## Review, round 2 (2026-12-25)
A second cold read (section 7 at 3, the rest 4 or 5). What changed: section 7 holds the three ways, and their price has a part of its own (`pi-cost`), each row saying in words what it counted; 78, 702, 226 and CaMeL's numbers went to its closed box. Section 6 names the attacker at each percentage. That a home-made mark is only text, and that a name lookup is a way out, is said in principle only: how either is done stays out (scope).

## Review, round 3 (2026-12-25)
A third cold read (section 6 and the price at 3, the rest 4 or 5). Section 6 has one study, one model and one pair of numbers in the main line; the second model and "repeat" stand only in the chart, newer tests in a closed box. The price gives every number with its total and says why a plan must name the files (CaMeL, section 2: steps and values both need protection).

## Review, round 4 (2026-12-25)
A fourth cold read (item "Mark" and way 3 at 3, the rest 4 or 5). `labels.py` had an error: with a label set, a call that lesson 10's gate refuses became a question. Now the gate is asked first and a refusal wins; `new_window` clears the label; `run/test_labels.py` tests both, and that a web address is more than looking. All counts were run again: none changed, since the gate refuses no recorded call. Way 3 is told in four steps on the April run, the program stands in a closed box.

## Review, round 5 (2026-12-25)
A fifth cold read (every part at 4 or 5) and a second expert. What changed: the older sections 3 and 9 take the shorter wording of the published lesson 10 (who, when, which version, what to do), A4 says only that the filter could not read the text, and `make_ledger.py` takes lesson 10's present texts and keys unit by unit. The six older sections were compared with lesson 10's copy, so that they can be taken out there. Way 3 says that a label is a note beside the window which the model never sees, when clearing it is right, and why running tests is more than looking; the price says that a plan alone protects only the steps.
