# Source of Fitting in memory

Lesson 13 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson13/code/`; `timing.py` is lesson 11's. `lesson13/run_card.py <part>` runs them and their variants on a GPU, each part under a minute, and writes `card.json`, and `traces.json` for the memory after every piece taken or given back. Parts: programs, extra, trace, more, round1 (after the first review: times in turns, the early stop, recording, out of memory), vocab, limits, ways <0 to 4> (checkpointing against pieces, one model for each call), round2 (which blocks, the place to work with more windows), steps (the first step against later ones, limits, who borrows the place to work), snippets (the code blocks of Advanced as printed), snapshot, adv, grid.
- **Nothing here fills the card**: `limit.py` and the variants set their own limit first.
- **Build**: `bash build.sh`; `lesson13/build_data.py` puts programs, outputs and some numbers (`@@V name@@`) into the text, and `python lesson13/build_data.py js > parts/50_js_fm_data.js` writes the data of the figures (run it by hand after a new trace).
- **The calculator** (Will it fit?): `lesson13/calc.py` holds the same sums as `parts/52_js_fm_lab.js` and compares them with the measured grid. Change both together; `check_lesson.mjs` compares the two.
- **Units**: MB is 1,000,000 bytes; MiB only in PyTorch's messages and in its viewer.
- **Checks**: `check_numbers.py`, `node lesson13/check_lesson.mjs [folder]`, `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **The older numbers** (Advanced, A4 and A7: Apple M1 Pro, PyTorch 2.14.1) come from `making_training_fast/src/exp/` and were not run again.
- **Colours**: blue parameters, green the optimiser's memory, orange slopes, violet kept for backward, turquoise made again, yellow on its way, grey the place to work.

`turns.py` lets the ways take turns: single runs jump by up to 50%. Peaks are compared in a program started anew or after `empty_cache()`: a piece that is used again can be a little larger than the tensor in it.

Review round 1 (2026-12-24): section 2 names all six amounts of the peak; the message and the checkpointed peak in section 5 are sums with named parts; checkpointing repeats 12 of 16 multiplications (early stop); the 59.0 MB without training are results, not the workspace; the calculator's factor 5.25 became 5 slopes and the scores, both derived.

Review round 2 (2026-12-24): section 2 shows the mountain (75.7 MB) before the place to work on top; section 5 leaves the last block out; section 7 measures checkpointing against pieces on four models and asks for three test steps.

The kinds in `traces.json` are found by matching the pieces with the tensors that autograd kept; the sum agrees with `max_memory_allocated()` to 0.005 MB for the small model.
