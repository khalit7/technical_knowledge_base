# Source of Proxies, timeouts and retries

Lesson 10 of the protocols course (new page, 2026-12-26). The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Runs**: `sh lesson10/run.sh [names]` starts one container without a network and runs `lesson10/measure.py` in it: puzzle, two, first, three_times, speakers, clocks, case, moved, careful, words, job, twice, patient, nine, crowd. `S=box.py sh lesson10/run.sh` runs all 1,152 settings of the live box at a tenth of the time. The outputs are kept in `lesson10/out/`.
- **Own app**: `lesson10/service.py` (the world's app with switches: careful, small lines while the model thinks, limit for the model, faults, room, turning away, jobs, `request-id`). `lesson10/world10.py` starts it and warms the resolver, so every request costs name, connection and one trip, 0.24 s.
- **Chosen, and said on the page**: a model of one word a second (90 words), limits of 3, 10, 120 and 300 s, room for 10 questions of 0.1 s, app away for 6 s. nginx's 60 s is its own value.
- **Not run**: the OpenAI and Anthropic libraries are not in the image. `as_library.py` follows the rule read in their code (openai 3.76.1, anthropic 2.25.0); the page says so.
- **Outputs are cut** by `fill.py` (four headers, the times to one digit except in the puzzle, columns of `ss`, the middle of the streamed answer).
- **Build**: `bash build.sh` writes `../index.html`. `lesson10/fill.py` writes `parts/40_js_pr_data.js`, fills `@@OUT name@@`, `@@V name@@` and `@@FILE name@@`, and holds the live box's rule in Python; it prints a line if rule and world differ.
- **Figures**: `parts/51_js_pr_figs.js` (one animation, eleven still figures); `parts/52_js_pr_box.js` is the live box.
- **Checks**: `python3 lesson10/check_numbers.py` (text against the runs), `node lesson10/check_lesson.mjs [folder]` (animation, figures, box against `out/box.json`), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Ledger**: units 225 to 326, 400 to 408 and 469 of `http`. The long old texts stay in the HTTP page's Advanced tab, sections 8 to 12.
