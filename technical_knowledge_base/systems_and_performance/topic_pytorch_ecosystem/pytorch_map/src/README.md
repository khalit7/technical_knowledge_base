# Source of PyTorch: the map

Lesson 25 of the PyTorch course (new page, 2026-12-25). The plan is `lesson_plan.md`, the drawings are in `viz_ideas.md`.

- **Build**: `bash src/build.sh` writes `../index.html`. `mk_lessons.py` first reads today's title, sections and minutes of lessons 0 to 24 from their built pages into `lessons.json`; `page_text.py` turns `<<13#fm-peak>>` into "lesson 13, section 2" with the link. When a lesson changes, build again: section numbers follow by themselves.
- **Numbers**: `quoted.json` lists what this page takes from each section; the build stops if a wording no longer stands there.
- **The runs of the opening**: `lesson25/three.py` and `look.py` (CPU, a few seconds; run them inside the folder, they read `book.txt`), output in `three.out` and `look.out`. `alice.py` is lesson 5's file.
- **The first checks of the tables**: `lesson25/checks.py` runs them on this PyTorch (`checks.out`; with `cuda` the three that need a card, `checks_card.out`). `lesson25/checks_review.py` does the same for the rows added after the first review (`checks_review.out`; with `cuda` the memory path of section 2, `checks_review_card.out`). `oom.py` measures the out-of-memory example (`oom.out`, needs a card), `checks_r2.py` provokes the statements of the second review (`checks_r2.out`), and `printed.py` takes every line of code of section 2 out of the built page and runs it (`printed.out`; with `cuda` those for a card, `printed_card.out`).
- **Ecosystem map**: `map/` (its own README), data built by `python3 src/map/gen_data.py`, checked by `python3 src/map/validate.py`.
- **Checks**: `python3 -B src/check_numbers.py` (every number of the Reading tab against the lesson it links to, calculations, links), `node src/check_stages.mjs [folder]` (tabs in three widths, the drawing, reduced motion, privacy), `terms.json` (term_order.py), `ledger.json` (ledger.py: 67 units came with the Ecosystem map, 36 are the page's own core units).
- **Colours**: orange is the place the step is at; everything else is neutral.
- **Not covered by the checks**: check_numbers.py proves numbers, not sentences, and accepts a number that stands in any lesson section linked from the same section of this page.
