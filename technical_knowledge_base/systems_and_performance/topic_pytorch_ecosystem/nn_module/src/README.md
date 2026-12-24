# Source of nn.Module

Lesson 4 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson4/code/`. `lesson4/measure.py` (torch 2.16.0, CPU, 4 threads) runs them, their variants, the world's `f03_plain_list.py`, and the small GPT for Advanced, and writes `lesson4/l4.json`. Run it from `../../src` with `PYTHONPATH=$PWD/world:$PWD/world/stages:$PWD/model` and `KB_TMP=<a folder for its files>`.
- **Build**: `bash build.sh` writes `../index.html`; `lesson4/build_data.py` puts programs, outputs and errors into the text. One that was not recorded stops the build. `lesson4/time.txt` is the reading time.
- **Try it**: 14 ways to store an attribute, with PyTorch's own answers; `python -B lesson4/make_lab.py` copies them from `l4.json` into `parts/52_js_mo_lab.js`. Run it after `measure.py`.
- **Checks**: `lesson4/check_numbers.py` (numbers in the text and the figures against the records), `node lesson4/check_lesson.mjs [folder]` (animation, figures, overlaps, reduced motion, every choice of Try it), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **One GPU run**: `lesson4/gpu.json`, the list model after `.to("cuda")`, run by the course's lead.
- **puzzle.py** needs `batches.py` and `alice.txt` of lesson 0 beside it.
- **Colours**: blue is registered or changed by training, orange is not registered, green is the repair.

## Built as lesson 4 (2026-12-24)
New page, so no reading time before. Core reading 33 minutes, 4 more in closed blocks, 5 in the other tabs (29, 3 and 4 before the reviews). Ledger: 24 inherited units, from Making training fast (365 to 371), the topic's root (107 to 110) and Tensors, the dispatcher and autograd (191 to 203), all run again on 2.16.0. The size of a file written by torch.save depends on its name (12,761,515 bytes as `a.pt`, 12,761,939 as `model.pt`, and 12,764,807, the old page's number, when written to memory), so the page says about 12.76 MB. The two middle layers of the puzzle do get slopes, only no update.

The order differs from the course's plan: the ready parts come before registration, so that the reader has counted 4,907 numbers before the puzzle is answered, and .to comes before buffers, because a buffer is the answer to a failed .to.

Review round 1 (three readers): section 4 states the whole rule of registration (Parameters, Buffers, modules) and the later sections keep to it; the small copy of nn.Module is in a closed block; Linear's numbers stand before the calculation; section 5 says when to make the optimiser; seven statements were corrected (what print(net) shows, what a new dtype reaches, nanoGPT's count, the loading report, tied weights after assign=True, the file size, the names of Buffers).

Review round 2 (two readers): Linear on two rows and the shapes of the whole model in section 3; three statements corrected (the loading report, what `.to("meta")` does to tied weights, where the error with two devices was run).
