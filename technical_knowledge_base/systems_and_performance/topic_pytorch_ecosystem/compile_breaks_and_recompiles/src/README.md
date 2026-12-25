# Source of "When torch.compile does not help"

Lesson 17 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs**: `lesson17/code/` holds every program on the page.
- **Counts** (compiled graphs, runs, readings) come from the CPU and need no card: `lesson17/facts.py` (every count in the text) and `lesson17/counts.py` (the puzzle's four versions, 12 blocks). A backend of our own counts how often it is called and how often its result runs. `lesson17/on_cpu.py` runs them, the programs and the puzzle, and writes `cpu.json`.
- **Times** come from one RTX 5090: `lesson17/on_card.py <part>` runs one part, each under 100 s, and adds it to `card.json`. Parts: puzzle1 to 3, causes1 to 6, second1 to 3 (started twice with one cache folder), first1 to 3, short1 to 3, turns1 to 3, counter, again. Every run that must compile has an empty cache folder of its own. Close comparisons run in turns inside one program, each version with its own copy of `model.py` (`steady.py`, `counter.py`).
- Both need `PYTHONPATH` with `../../src/world`, `../../src/model`, `../../running_on_a_gpu/src/lesson11/code` (timing.py) and `lesson17/code`. Paths are taken out of all recorded output.
- **Build**: `bash build.sh`. `lesson17/build_data.py` puts programs, outputs and tables into the text and writes `parts/50_js_cb_data.js`; the sentences that interpret the times are in `lesson17/texts.json`, and `check_numbers.py` checks them against the record. `lesson17/time.txt` is the reading time.
- **Reading time**: 33 minutes, 11 more in closed details (`html_utils/audit_pages.mjs`), 25 in the other tabs. Ledger: 151 units taken over, none lost.
- **What the alarm costs** (`causes.py`): all eight versions in one program, in random turns, differences taken round by round. Eager minus compiled in two versions of the puzzle's program measured only the lost saving, because the eager model has the alarm too.
- **NumPy**: Dynamo replaces many NumPy functions by its own; `np.linalg.norm` alone is no break, `float(...)` around it is.
- **The counter's readings cost 0.17 s, not 4 s**: the graph is the same, so Inductor finds its code in the cache folder.
- **Checks**: `node lesson17/check_lesson.mjs [folder]`, `python3 -B lesson17/check_numbers.py`, `terms.json`, `ledger.json`.
- **Advanced**: copied from lesson 16 (its A3, A4, A8, A9, A10, A12 and part of A14 are A1 to A7 here), with the old ids (`#tcp-s3`, `#stg-brk` and so on). `adv/build_adv.py` writes `parts/22_cbr_data.js` from `adv/inputs/`; the programs are in `adv/exp/`. Corrected for 2.16.0 here: `dynamic=True` compiles twice for the six lengths, not four times.
- **Ledger**: the units of those sections, with their number in lesson 16's ledger (`from`).

## Traps
- Put a line that is to be counted into the block itself. In a helper function it becomes a compiled piece of its own: three rows of the repair table said 12 runs, and it is 8.
- `explain`'s number of breaks is compiled graphs minus 1; its list of reasons is what counts.
- After a break in a loop the called functions are still compiled; after the recompile limit they are not.
- `explain`'s `op_count` is not the number of operations of all graphs; the page does not use it.
- A module's whole number (`self.steps += 1`) is a fixed value for Dynamo even if nothing uses it (`allow_unspec_int_on_nn_module`, off).
- Two functions that share a helper share nothing in the cache of versions, but two compiled copies of one function do: give each version its own `model.py`.
- Compile times with a filled cache folder say nothing about compiling: one start with the cache switched off does not empty it.
