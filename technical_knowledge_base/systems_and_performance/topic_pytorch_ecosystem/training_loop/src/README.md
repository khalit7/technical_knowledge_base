# Source of The training loop

Lesson 5 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson5/code/`; they need the world's `book.txt` beside them. `python -B lesson5/measure.py` (torch 2.16.0, CPU, 4 threads, about two minutes) runs them in a temporary folder, with the broken orders, the missing pieces, the crash, the repeats and the counts of kept bytes, and writes `lesson5/l5.json`.
- **Build**: `bash build.sh` writes `../index.html`; `lesson5/build_data.py` puts programs, output, table rows and the figures' data in place. An output that was not recorded stops the build. `lesson5/time.txt` is the reading time.
- **Checks**: `lesson5/check_numbers.py` (hand calculations, numbers of text and figures against the record), `node lesson5/check_lesson.mjs [folder]` (animations, figures, overlaps, reduced motion), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Changes from run to run**: the output of `twice.py` (how many losses differ, and where first) is another one each time; that is its point. The kept bytes vary by a few.
- **Kept bytes** are the memory in use as the C library counts it (`mallinfo2`, Linux), after a warm-up of three steps.
- **Words**: a step is one round of the loop, the update is the line that moves the parameters.
- **Colours**: blue read, orange changed or wrong, green as in the run without a stop.

**Review round 1** (cold read, checker, expert): the usual size worked out in the main line, with the empty memory beside it; the 0.00000001 that AdamW adds; scores without a slope; why an idle move can exceed the step size; the three short forms in `alice.py`; the program that saves everything (`resume.py`); `weights_only=True` is no guarantee; the drawing of two threads; the table on 1, 2 and 4 threads. That parallel adding starts at 32,768 numbers and that the deterministic line makes it serial: `aten/src/ATen/native/cpu/IndexKernel.cpp`, v2.16.0.

**Review round 2** (cold read, expert): the share 0.394 in the main line and squares in millionths; the rule of the order completed (after this batch's backward); the step size comes back with the optimiser's state; the pickle program, the half-file table and the real scripts moved into closed boxes. How `nn.Embedding` adds on its way back: `aten/src/ATen/native/Embedding.cpp`, v2.16.0, lines 151 to 173, read and tested by the expert review.
