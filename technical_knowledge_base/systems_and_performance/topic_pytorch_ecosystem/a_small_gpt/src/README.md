# Source of A small GPT, and proof that it is right

Lesson 7 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson7/code/`; `gpt.py` is the course's `../../src/model` written shorter, with the same names and, for the same seed, the same numbers. `lesson7/measure.py` (torch 2.16.0, transformers 5.27.1, CPU, 4 threads) has the parts `programs`, `proofs` (the wrong versions, made from `gpt.py` by replacing named lines, through every check), `book` (A, B and C on the book), `repair` (the combined problem), `seeds` (A and C, five seeds), `extra` (the own start without the tie; the loss at the end of short texts), `round1`, `longer` (3,000 steps, five seeds, about 40 minutes), `round2` and `join`, which writes `lesson7/l7.json`. Set `KB_TMP=<a folder for its files>` and `OMP_NUM_THREADS=4`.
- **Build**: `bash build.sh` writes `../index.html`; `lesson7/build_data.py` puts programs, outputs and errors into the text. One that was not recorded stops the build. `lesson7/time.txt` is the reading time.
- **No-peeking figure**: `python -B lesson7/make_lab.py` writes the recorded 64 x 64 changes of A, B and C into `parts/50_js_sg_0data.js`, in ten levels. Run it after `join`.
- **Checks**: `lesson7/check_numbers.py` (text, tables and figures against the records, the count by hand), `node lesson7/check_lesson.mjs [folder]` (animation, figures, overlaps, reduced motion, the no-peeking figure), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Colours**: blue is right or allowed, orange is a wrong version or a place that should not have moved.

## Built as lesson 7 (2026-12-24)
New page, so no reading time before. Core reading 34 minutes, 8 more in closed blocks, 6 in the other tabs (32 before the review). Every cell of the table "Which proof finds what?" is a run.

Review round 1 (three readers): section 3 has one head by hand and a fifth step in its animation (the wrong way back undoes the wrong way in); section 7 explains why softmax twice stops near 3.55; section 8 trains A and C for 3,000 steps (`measure.py longer`): C (heads cut wrongly) is ahead at 600 steps with all five seeds, about level at 1,200 and behind at 3,000 with all five. Why a short view helps early is not known, and the page says so. `measure.py round1` holds the other checks of that round.

Review round 2 (two readers): section 8 shows C's cut on the real sizes, section 3 is lighter (program and the reason for the refusal are closed) and counts places from 0, softmax twice is told as one run of five (`measure.py round2`).
