# Source of Tensors: shape, dtype, device

Lesson 1 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson1/code/`. `python -B lesson1/measure.py` (torch 2.16.0, cards hidden) runs them, the runs 1 to 3 of the puzzle, every expression quoted in the text, and the count of Python's instructions, and writes `lesson1/l1.json`. `PY=<python> sh lesson1/run_gpu.sh <owner>` runs the parts with a GPU under the course's lock and writes `lesson1/gpu.json` (one RTX 5090).
- **Build**: `bash build.sh` writes `../index.html`; `lesson1/build_data.py` puts programs and output into the text. An output that was not recorded stops the build. `lesson1/time.txt` is the reading time.
- **Try it**: `parts/52_js_ts_lab.js` works out two operations in the page. `lesson1/make_lab.py` asks PyTorch for all 240 cases (`lab.json`), `node lesson1/check_lab.mjs` compares shape, dtype, bytes, numbers and error texts.
- **Checks**: `lesson1/check_numbers.py` (numbers written in the text and in the figures against the records), `node lesson1/check_lesson.mjs [folder]` (animations, figures, overlaps, reduced motion, every pair of Try it), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **The puzzle's table** is that of the world's `f08_not_implemented.py`, which lesson 9 follows to its cause; its loss (1.4498) is therefore not lesson 0's 1.3002.
- **Advanced** (A1 to A4): units 45 to 55 of the page "Tensors, the dispatcher and autograd" (its ledger ids), read again on 2.16.0. Corrected on the way: that page gives float16's largest number as the reason for multiplying the loss; the reason is small slopes that become zero. Its units 56 to 59 (the way between the two memories, pinned memory) wait for lessons 6 and 11.
- **Colours**: in section 5 blue and orange are the two old rows; in section 6 blue is the original, orange the changed copy.

## Built as lesson 1 (2026-12-24)
New page, so no reading time before. Core reading 32 minutes, 5 more in closed blocks, 5 in the other tabs (29 and 4 before review round 1). The length comes from seven ideas with one worked instance each and from reading the three errors at the end; variants of promotion and the ranges are in Advanced. Ledger: 11 inherited units, 10 depth, 1 core.

Review round 1 (three readers): the reading order in three dimensions is written out for window 0 and drawn (`ts-f-order`), run 2 goes step by step, a run with 3 places shows that its message depends on the sizes, section 2 uses the opening's table, the old dtype names have their own table, seeds are "same calls, same shapes", and the section menu follows the scroll. Round 2: one table crosses out dimension 1 for every candidate, both losses at place 0 are worked out (`code/one_place.py` prints them; the page shows its output).
