# Source of lesson 10

The plan is `lesson_plan.md`; the course's drawings and small machine are `../../src/world/`.

- **Build**: `bash build.sh`. `lesson10/fill.py` writes `parts/40_js_om_data.js` and fills `@@OUT name@@` (output of a run), `@@V name@@` (a value or table rows) and `@@FILE name@@` (a program, as it was run). The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Runs**: `bash lesson10/run.sh` (containers with a hard limit and no swap, on the PC's kernel 6.8), `run.sh guest [free|kill|group|swap|strict|stock]` (virtual machines with 1 or 2 GB, 6.12: a whole machine out of memory, swap, kernel settings). **Never run these programs outside a container or a virtual machine.** Each part writes `lesson10/out/<name>.txt`.
- **Not steady**: how many pages the notebook has when the kernel kills; `oom` in `memory.events` with several workers at the limit (6 and 31 seen for one kill); the major faults per pass with swap (one of four starts fell to 13,000 in its last pass, another to 27,000). The guest's disk is a file on a fast disk, so its swap is fast.
- **stock** shows why "available" fell by less than the trainer took: the empty frames kept ready at each CPU are not in "free".
- **Checks**: `python3 lesson10/check_numbers.py` (hand-written numbers against the runs), `node lesson10/check_lesson.mjs` (figures, the animation).
- **Advanced**: A1 and A3 to A6 are sections 6 and 10 to 13 of the former Virtual memory page with their ids; data in `parts/22_js_data.js` are the runs of October 2026 (Linux 5.10, ARM laptop), whose scripts and raw files are in `../../virtual_memory/src/exp` and `raw`. A2 is the page replacement simulator of the start page (`parts/31_js_sim_rp.js`). A7: the Debug lab's cases oom_kill, worker_oom, oom_score and swap. Corrected: who may lower `oom_score_adj`, which neighbours swap-in reads on Linux 6.8, what `--memory` alone allows. NUMA stayed out (lessons 5 and 7).

- `lesson10/again.py` (does the kernel kill again if the victim frees too little: `out/again.txt`, `oom_kill` 4 in one start here and three of the last reviewer) and `lesson10/gaps.py` (what list C's 130 MB consist of, by mallinfo2: `out/gaps.txt`), added 2026-12-31 from the last expert check.
