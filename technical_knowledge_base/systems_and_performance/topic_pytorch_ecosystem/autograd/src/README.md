# Source of Autograd: slopes for free

Lesson 3 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson3/code/`. `python -B lesson3/measure.py` (torch 2.16.0, on the CPU) runs them, the broken variants, the runs of the puzzle, the sweep over step sizes and the counts of kept bytes, and writes `lesson3/l3.json`.
- **Build**: `bash build.sh` writes `../index.html`; `lesson3/build_data.py` puts programs, output, table rows and the figures' data in place. An output that was not recorded stops the build. `lesson3/time.txt` is the reading time.
- **Checks**: `lesson3/check_numbers.py` (the hand example worked out without PyTorch, and the numbers of text and figures against the record), `node lesson3/check_lesson.mjs [folder]` (animations, figures, overlaps, reduced motion), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Kept bytes** are counted with `saved_tensors_hooks`, a shared block once, the small GPT's own parameters left out.
- **Words**: a step is one round of the training loop, the update is the line that moves the numbers.
- **Left to lesson 10**: nodes, saved tensors, version counters, hooks, `retain_graph`, a custom Function.
- **Colours**: blue values, orange slopes, purple what `.grad` holds; green the cleared run, `--bad` the run that never clears.

## Built as lesson 3 (2026-12-24)
New page, so no reading time before. Core reading 32 minutes, 5 more in closed blocks. How much a forgotten clearing hurts depends on the step size and on the number of steps (after 300 steps it even helped at 0.1), so the text speaks of this run only and the sweep is in a closed block.

**Review round 1** (cold read, checker, expert): the optimiser's lines beside ours, and that it skips a None silently; the hand calculations of sections 1 and 3 written out; the sweep as means of 50 steps, with 4,000 steps added; the tie in `argmax`; the 3.5 GB counted instead of calculated.

**Review round 2**: the rule that results inherit the mark (section 3), used again in section 6 and the checklist; why `exps.grad` differs; where the wrong slopes of section 7 come from; how far new slopes oppose the stored sum (measured); the limits of `gradcheck` and the gap of float32 moved to Advanced A6. `lesson3/move_first.py` holds the two lines that need a graphics card. Ledger: 12 inherited units, 10 core, 2 depth.

**After the targeted reread**: a few sentences (unmarked leaves, the -1 and the +0.6 behind own_loss's wrong slope, the tie in argmax). Why the stored sizes grow from step 100 on although 55% of the new slopes oppose them: over three series of batches, slopes of the same sign added 81.8 to 84.5, opposing ones took away 79.8 to 81.4, and those larger than the stored number crossed 0 and took away only 0.5 to 1.2.
