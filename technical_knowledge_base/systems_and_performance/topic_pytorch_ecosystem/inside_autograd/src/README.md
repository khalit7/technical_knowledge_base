# Source of Inside autograd

Lesson 10 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson10/code/`. `python -B lesson10/measure.py` (torch 2.16.0, on the CPU) runs them, their variants with one line replaced, and the counts, and writes `lesson10/l10.json`. `lesson10/anomaly_time.py` (what anomaly mode costs, a rough time) is run apart and writes `anomaly_time.json`.
- **Build**: `bash build.sh` writes `../index.html`; `lesson10/build_data.py` puts programs, output and the figures' data in place. An output that was not recorded stops the build. `lesson10/time.txt` is the reading time.
- **Checks**: `lesson10/check_numbers.py` (the hand examples without PyTorch, and the numbers of text and figures against the record), `node lesson10/check_lesson.mjs [folder]` (animations, figures, overlaps, reduced motion), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Advanced**: the section on autograd of the old page "Tensors, the dispatcher and autograd" (section A3 of lesson 8's Advanced tab), whole. `adv/autograd_graph.py` and `adv/autograd_lab.py` ran again on the CPU with 2.16.0 (`adv/inputs/`); `adv/build_adv.py` writes `parts/22_tda_data.js`. The records of MPS and all times are the old ones (2.14.1, Apple M1 Pro) and say so. The ids and anchors are the old ones (`#rd-s3`, `#stg-graph`, `#tda-*`).
- **The C++** is quoted at v2.16.0.
- **Nodes run** are counted with a hook on every node, removed after each `backward()`.
- **Left to others**: checkpointing as a tool (lesson 13), an operator with a kernel (21), the compiled way back (16).
- **Colours**: blue values and what is kept, orange slopes, green ready or right, `--bad` the error.

## Built as lesson 10 (2026-12-24)
New page, so no reading time before. Core reading 33 minutes, 7 more in closed blocks. Ledger: 106 inherited units, all in Advanced or Further reading, and 24 core.

**Round 1 (2026-12-24)**, after a cold read, a checker and an expert: a node keeps a tensor only for a marked input, used to show why the memory model stops in step 2; the two losses have their program, `lesson10/code/losses.py`, and say where `retain_graph` is; optimisers with `fused=True` do not raise the counter (SGD, Adam, AdamW); `saved_variable.cpp` is quoted at v2.16.0. The look back at Part 2 went to lesson 11.

**Round 2 (2026-12-24)**: what a recorded write in place does to the record; the error message names the node that kept its own result, or the last recorded maker of a kept input; look for writes into the tensor or any view of it; a few operations (convolution) keep both inputs anyway; `fused=True` also on an RTX 5090 (`lesson10/card.json`, script `card.py`), and the order of one block is the same there.
