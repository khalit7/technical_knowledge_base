# Source of The CPU budget of a job

Lesson 7 of the operating systems course (new page, 2026-12-31). The plan is `lesson_plan.md`; the course's drawings and small machine are `../../src/world/`.

- **Runs**: `bash lesson7/run.sh [name ...]` keeps what each run printed in `lesson7/out/`. Place: the lab's container on this PC's kernel (6.8; Python 3.13, PyTorch 2.16 CPU build), with `--cpus` as the limit; `share` in the lab's virtual machine (Linux 6.12); the first line of `seen` plain on the PC. `seen`, `many` and `busy_threads` use pip's NumPy (2.6, OpenBLAS) from the lab's Python folder, because Debian's NumPy has no thread pool. Everything runs three times (`seen` and `budget` count and do not measure, `busy_threads` shows who used the CPU time: once).
- **Which start is shown**: the middle one of three, by clock (`wide`), sum (`request`), steps per second (`sweep`, `sweep4`), CPU time (`many`), ms per step (`loader`).
- **Build**: `bash build.sh` writes `../index.html`. `lesson7/fill.py` writes `parts/40_js_cb_data.js` and fills `@@V name@@` and `@@FILE name@@`; `show=1 python3 lesson7/fill.py` lists the values. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Outputs that are cut** (the page says so): `cpu.stat` after the run with 16 threads, four of its lines.
- **Times from counters**: the clock of `many.py` is the number of periods in `cpu.stat` / 10 (the periods in which the group had something to run), so the page says "about".
- **Figures**: `parts/51_js_cb_figs.js` (one animation, nine still figures). The busy-waiting figure is a sketch and says so; the animation of the budget is worked out by hand and says so.
- **Advanced tab**: the old material of `scheduling_and_cpu_time` (sections 7b, 7c, 8, 9, 11, the tool table of 10, mistakes 1, 2, 5, 7), rewritten in the course's words. `advanced/old_runs.json` holds the runs it still shows (ARM laptop, Linux 5.10), taken from that page's data; its two 3D stages were not taken over, their steps are the animation and the tables here.
- **Added after the first reviews**: `passive` (2 and 3 threads at limit 4, 8 at limit 8, waiting busily or asleep), the four settings of `many`, `busy_threads`, `spin` (how long OpenMP waits busily), `evaluator` (the part's problem). `spin.c` and the ideas of the last two are the expert reviewer's. The weight 59 for 512 shares was read by the reviewer; `check_numbers.py` recomputes it with runc's formula, and the lab's containers (256 shares) read 35.
- **Not stable**: the middle step with 16 threads at limit 2 (8 to 95 ms), because about two steps fit into a period; table and figure show the range.
- **Checks**: `python3 lesson7/check_numbers.py` (text against the runs), `node lesson7/check_lesson.mjs [folder]` (figures in a browser), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Corrected against the old page**: weight 39 for 1,024 shares is history (newer runc and crun give about 100); some programs do read the limit now (Go 1.25, nproc 9.8); a budget of 1 gives 1 thread and 0 workers; `cpu.pressure` and `cpu.max.burst` exist on today's kernels.
- **Not measured here**: memory nodes (one node only), how the extra CPU time that remains with sleeping threads divides up, OpenCV and tokenizers, Kubernetes.

- `lesson7/last_check/`: the last reviewer's runs of 2026-12-31 (thirteen and not sixteen CPUs: `loops.py`, `thr.py`; fourteen busy OpenBLAS threads: `blas.py`; two programs in one group and nice: `two.py`; outputs `runs.txt`, `blas.txt`).
