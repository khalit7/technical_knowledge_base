# When the answer key is wrong: sources and how to rebuild

`bash build.sh` writes `../index.html` from `parts/`, the course's world (`../../src/world`) and two data files that `lesson4/fill.py` writes from `inputs/`.

## Built as lesson 4 (2027-01-01, benchmarks course)
New page (plan: `lesson_plan.md`). Material came from the old page "Knowledge and reasoning benchmarks" (`../../knowledge_and_reasoning/src/for_lessons/`), read again at its sources on 1 January 2027.
- **Reading**: `20_read_a` (opening, 1 to 3), `_b` (4 to 7), `_c` (8, 9, where it stands, summary, interview); figures `51_js_wk_figs.js`, stage `36_js_sc_key.js`; element prefix `wk-`, classes `pr-`. 31 minutes, 5 more in closed asides.
- **Advanced** (`30_tab_adv.html`): MMLU by subject (`32_js_map.js`), what the two repairs measure, tools, six physics tests, how HLE was made, dated scores and old claims.
- **Ledger**: 79 units: core 48, depth 19, volatile 5, owned 1, fat 6 (four are navigation or said twice; one described a mode of the stage that is gone; one retold a question of HLE).

Corrected against the old page:
- "27 virology items in a row have a wrong key" is the order of MMLU-Redux's file, not of MMLU: there the same questions lie scattered. Taken out.
- 95.2% "not the model's fault" holds for four physics tests together; for HLE's physics part it is 90 of 98 = 91.8%.
- Tools on HLE-Diamond: +15.9 to +32.2 (the makers' table changed).
- HLE's share of mathematics: 41%, read from Figure 3 of the paper.

Questions of HLE and GPQA are never shown or retold here, not even those that audits describe.

## First review (2027-01-01)
A newcomer and an expert read the page. Corrected:
- The ceiling also falls with questions that have no right option: (106 + 36) / 5,700 on MMLU-Redux.
- The table of section 8 counts one thing only, keys corrected by the experts (paper, Table 46): 14, 31, 49%.
- HELM's score "before" is on all questions of the subject (166 in virology), not on the 100 checked.
- College chemistry and human sexuality are out of the stage: some of their scores before and after cannot come from the same answers (the test is in `check_numbers.py`; Advanced A2 says so).
- Missing points are no upper limit of what a model lacks: luck and agreement with a wrong key hide gaps.
- HLE-Physics: 47.3 and 78.7% are means of four attempts with tools; the 98 rejected answers come from another run.
- On a phone the stage shows the cubes and the bars in turn, with the models' names.

`lesson4/text_with_figures.mjs` makes a text version with the words of the drawings.

## Last check (2027-01-01)
- Section 3: the rise of 26 to 36 points is shown, the new order is not. `lesson4/sim_ranks.py` (from the expert review) picks 43 of 166 questions at random, without faulty questions: a score moves by up to about 13 points, about 8 of 10 ranks change. The stage therefore writes no ranks.
- The stage has virology only. Professional law (82 of 1,534 questions, -5 to +8 points) and logical fallacies (two of ten rises within chance) are out by the same simulation.
- The border of 599 in section 9 is from counting the coins; lesson 2's short cut gives 623.

## Data (`inputs/`)
`redux_all.json`, `redux_seq.json`, `mmlu_test_sizes.json`: counts and labels of MMLU-Redux 2.0 (CC BY 4.0) and sizes of MMLU. `tables.json`: MMLU-Redux Table 2, HLE-Verified Table 2. `facts.json`: numbers read from the pages named in it. The small model's run: `../../src/world/runs/` (`key` in `numbers.json`).
Checks: `lesson4/check_numbers.py` (derived numbers), `lesson4/check_lesson.mjs` (figures and controls in a browser).

## To update when scores change
"Where it stands" with its date and section 9's real score (`20_read_c.html`), `facts.json` for the tools, Advanced A6. A new audit of HLE or HLE-Diamond: sections 6 and 7.
