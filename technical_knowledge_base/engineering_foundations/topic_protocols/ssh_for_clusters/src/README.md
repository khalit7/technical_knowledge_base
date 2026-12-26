# Source of SSH for clusters

Lesson 21 of the protocols course (new page, 2026-12-26). The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Runs**: `sh lesson21/run.sh [names]` starts one container without a network and runs `lesson21/measure.py` (channel, config, tunnel, wrong, shared, others) and `measure2.py` (small, thousand, again, cut, breaks, quiet, morning, box) and `measure3.py` (walk: the commands of sections 1, 2, 3, 5, 8 and the tmux ones that a reader can type, in the page's order with the three lines in the config file; life; afterbreak; round2; lastcheck: which window holds the login, and what `-O check` says on a dead line; onefile). Outputs: `lesson21/out/`. `thousand` alone takes more than five minutes.
- **Stand-ins**: `lesson21/notebook.py` (a web server with one page, for the notebook and the dashboards), `lesson21/train.py` (one line per second, for the training). Said on the page.
- **Chosen, and said on the page**: files of 4,000 bytes, the router's memory of 5 s, `ServerAliveInterval` 2 in the run and 30 in the configuration.
- **Which configuration**: section 1's timings and the tunnel's clock were taken with a login of their own; sections 2 and 3 give the same outputs in `walk`, and `fill.py` asserts it. The box: a login of its own for each run.
- **Not run**: 100,000 files (calculated), a real Jupyter (the page SSH, Advanced, section 8 has one), a browser, a cluster with Slurm, a machine that ends programs at log-out.
- **Build**: `bash build.sh` writes `../index.html`. `lesson21/fill.py` asserts what the text claims, writes `parts/45_js_l21_data.js` and fills `@@OUT name@@` and `@@V name@@`. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Figures**: `parts/51_js_l21_figs.js` (two animations, nine still figures, the live box).
- **Checks**: `python3 lesson21/check_numbers.py`, `node lesson21/check_lesson.mjs [folder]`, `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Ledger**: units of the page SSH that this lesson teaches from zero, with that page's numbers. The depth and those units stay there.
