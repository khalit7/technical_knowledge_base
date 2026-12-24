# Source of Dataset and DataLoader

Lesson 6 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson6/code/`. `lesson6/measure.py` (torch 2.16.0, CPU, never more than 4 processes) runs them and the further checks in `more.py`, and writes `lesson6/l6.json`. Names as arguments run only those. Needs `KB_TMP=<a folder with book.txt>` and the course's world on `PYTHONPATH`.
- **On a card**: `lesson6/on_card.sh` (takes the machine's lock, well under a minute) runs `on_card.py`: the three runs of the opening, the four ways to copy, reading back too early, the card in a worker. It writes `lesson6/card.json`; the argument `back` repeats only the reading back.
- **Build**: `bash build.sh` writes `../index.html`; `lesson6/build_data.py` puts programs, outputs and results into the text. One that was not recorded stops the build. `lesson6/time.txt` is the reading time.
- **Checks**: `lesson6/check_numbers.py` (numbers written by hand against the records), `node lesson6/check_lesson.mjs [folder]` (both animations, figures, overlaps, reduced motion, Try it, whose arithmetic must give the counts of real workers), `terms.json`, `ledger.json`.
- **Colours**: blue is the model or a ready batch, blue-green is work of a worker, orange is waiting or a filler.

## Built as lesson 6 (2026-12-24)
Core reading 33 minutes, 6 more in closed blocks, 6 in the other tabs (after review round 1). Ledger: 28 inherited units from Making training fast, Tensors, the dispatcher and autograd, and the topic's root.

The plan expected PyTorch's, NumPy's or Python's global generators to repeat between workers. In 2.16.0 they do not; a generator stored in the dataset does, and that is what section 6 shows. On the card the model is 1,792 wide with 8 layers, which gives a median step of 49 to 51 ms, close to the stand-in's 50.

Review round 1 (cold read, checker, expert): section 7 first says that Python hands work over and goes on; section 9 keeps the rule in the main line, shows that starting a loader draws from PyTorch's generator, and moves the count of the drawn numbers to a closed box; what a worker shares by start method is in a box in section 5; the counts of section 6's repair were made with another seed than the printed program's and are now its own.

Review round 2: section 7 opens with what a run gains (`on_card.py more`: 40 rounds of copy and work, ordinary against pinned), with a timeline; section 9 shows the lines that start the loader and then restore; section 3 shows pad.py in two parts; section 4 says that the model's size was chosen, and what a smaller one gave.

Review round 3: section 9 and the summary say first that a run which goes on in the middle of an epoch must not use `shuffle=True`; the way out for a run that already does is in a closed box and was run (`way_out` in `more.py`), and the list of what the file must hold stands in one place. Section 4 has the rule for a round, and `tight` in `more.py` counts how two workers fall behind when a step is 1 or 2 ms too short. Section 7's caption says that the copy's length is worked out, not measured. The four ways to copy and the two repairs that do not work are now in closed boxes.
