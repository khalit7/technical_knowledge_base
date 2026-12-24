# Source of Combining tensors: indexing, broadcasting, matmul

Lesson 2 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson2/code/`. `python -B lesson2/measure.py` (torch 2.16.0, CPU, cards hidden) runs them, every expression quoted in the text, the last layer of the small GPT and the count of Python's instructions, and writes `lesson2/l2.json`. Nothing here needs a GPU.
- **Training on the wrong loss**: `python -B lesson2/train.py` writes `lesson2/train.json` (six runs of a small network, all eight words in every step; about 10 seconds).
- **Build**: `bash build.sh` writes `../index.html`; `lesson2/build_data.py` puts programs and output into the text. An output that was not recorded stops the build. `lesson2/time.txt` is the reading time.
- **Try it**: `parts/52_js_ct_lab.js` works out a + b for two shapes in the page. `lesson2/make_lab.py` asks PyTorch for all 256 pairs (`lab.json`), `node lesson2/check_lab.mjs` compares the shape and the error text.
- **Checks**: `lesson2/check_numbers.py` (numbers in the text and in the figures against the records and by hand), `node lesson2/check_lesson.mjs [folder]` (three animations, figures, overlaps, reduced motion, every pair of Try it), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **The puzzle** is the world's `f01_broadcast.py`, written with `reshape` and typed numbers, because lesson 1 does not teach `view`.
- **Einsum** is a closed aside: Math, Matrices, section 5 owns it. The same Math lesson finds a broadcasting bug with three words; this one owns the rule as PyTorch applies it, its messages and the defences.
- **Colours**: in section 2 purple is what is stretched; in section 5 the three colours are the three rows of the table.

## Built as lesson 2 (2026-12-24)
New page, so no reading time before. Core reading 31 minutes, 6 more in closed blocks (28 before review round 1). The length comes from seven ideas with one worked instance each; round 1 added gather by hand on three rows and the reason for .log(); round 2 added what F.cross_entropy does with probabilities instead of scores. Ledger: 3 inherited units of the page "Tensors, the dispatcher and autograd" (expand; ids 31, 237, 238), all in Advanced; stride 0 itself stays with lesson 8.
