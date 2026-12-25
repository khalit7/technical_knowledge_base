# Source of lesson 15, Fast attention

`bash build.sh` assembles `../index.html` from `parts/`; `lesson15/build_data.py` fills in programs, recorded output, table rows and figure data. What was not recorded prints as "open", and `check_numbers.py` refuses such a page.

- `lesson15/code/`: the programs of the page. `same_numbers.py`, `one_row.py`, `filled_up.py` and `tiles.py` run on the CPU; `puzzle.py`, `only_flash.py`, `packed.py` and `varlen.py` need a card.
- `lesson15/on_cpu.py` writes `cpu.json`. `lesson15/on_card.py <part>` writes one key of `card.json` (parts: programs, names, reasons, times, model, packed, compile, extra, flexcost, round2, blocks); it needs the course's `src/model` and `src/world` on `PYTHONPATH`.
- `lesson15/tiles_card.py` (CPU) writes `tiles.json`, the counts of the tile card in Advanced A4 (`parts/52_js_fa_tiles.js`); `lesson15/m1.json`: the older measurements quoted in A6, taken over from lesson 12's page.
- `lesson15/check_numbers.py`: numbers in the text against the recorded ones. `lesson15/check_lesson.mjs [folder]`: figures in a browser.
- `ledger.json`: what the page took over; `terms.json`: order of terms; `lesson15/time.txt`: reading time.

**Things to know**
- Kernel names, tile counts and bytes kept repeat exactly; times do not. Times are medians of five rounds in which all settings take turns.
- The order of the backends was read from the running library (`_cur_sdpa_kernel_backends(with_priority=True)`) and PyTorch's reasons from its warnings, not from the C++ source.
- The older measurements in Advanced A6 come from the page Making training fast (PyTorch 2.14.1, Apple M1 Pro) and were not repeated.
- Colours: blue flash and the first text, green efficient, orange the mask tensor and the second text.
