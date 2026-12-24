# Source of Shipping a model: export and torchao

Lesson 23 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the model is lesson 7's `../../a_small_gpt/src/lesson7/code/gpt.py`, trained 600 steps on the book.

- **Programs and output**: every program on the page is a file in `lesson23/code/`. `python -B lesson23/measure.py <folder>` (torch 2.16.0, torchao 0.18.0, CPU, 4 threads, a C++ compiler; about five minutes) runs each as a file of its own, then the variants that the text mentions, and writes `lesson23/l23.json`; `--keep` keeps a `gpt.pt` that is already there. `lesson23/rough.py <folder>` runs `code/speed.py` and `pieces.py` apart and writes `rough.json`.
- **Build**: `bash build.sh` writes `../index.html`; `lesson23/build_data.py` puts programs, output and rough times in place. An output that was not recorded stops the build. `lesson23/time.txt` is the reading time.
- **Checks**: `python3 -B lesson23/check_numbers.py` (hand examples without PyTorch, numbers of text and figures against the record), `node lesson23/check_lesson.mjs [folder]` (animations, figures, overlaps, reduced motion), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Advanced**: taken from torch.compile (`#tcp-s11`), Making training fast (`#fst-s12` to `#fst-s12d`) and the topic root (`#cmp-s9`), ids kept. Records and scripts of those runs (Apple M1 Pro, 2.14.1) are in `adv/`; `adv/build_adv.py` writes `parts/40_js_sh_adv.js`.
- **Left to others**: number formats and quality (Quantization and precision for deployment), serving (Fewer bytes), the compiler's insides (16, 17), operators under export (21), subclasses (22).
- **Colours**: blue numbers and what is in a file, orange scales and the second text, green right, red wrong.

## Review round 2 (2026-12-24)
After a second cold read and an expert. The zero point has a table of four weights of one group before any byte is counted, and the bytes are a table. Section 4 names three things in order of weight (layout, ids, one text and none); why an error cannot leave a shared loop, the default of the check and other processors are closed. Runs added to `measure.py`: `torch.compile` on the turned table, the two loaders, the four weights; to `pieces.py`: the float32 copy of the 16 small matrices. Advanced A2 has one rough run on a card (made by the reviewer, not by these scripts). Core reading 33 minutes, 9 more in closed blocks.

## Review round 1 (2026-12-24)
After a cold read, a checker and an expert. New: the table of wrong inputs with the check off and on (`code/bad_inputs.py`, each input in a process of its own), the two `torch._check` lines that go into the package (`code/repaired.py`), the time of a layer as a fixed cost and a cost for each row (worked out by `build_data.py` from the columns for 1 and 512 rows), an empty input and a wrong id in `code/ship.py`. Core reading 33 minutes, 8 more in closed blocks. The rough times now come from `code/speed.py` and `pieces.py`.

## Built as lesson 23 (2026-12-24)
New page, so no reading time before. Core reading 27 minutes, 5 more in closed blocks. Ledger: 51 inherited units (49 in Advanced or Reading, 2 fat), 33 core. No graphics card was free, so the page has no time from one.
