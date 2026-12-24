# Source of Running on a GPU

Lesson 11 of the PyTorch course (new page, 2026-12-24). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Programs and output**: every program on the page is a file in `lesson11/code/`. `lesson11/on_card.py <part>` runs them and their variants on a GPU, one part at a time, each under a minute, and writes `card.json`. Parts: programs, late, waits, queue, first, steps, copies, loop, memory, claims. `on_cpu.py` runs what works without a card and writes `cpu.json`. Both need `PYTHONPATH` with `../../src/world`, `../../src/world/stages` and `../../src/model`. `on_card_2.py blocks | causes` (review round 1) holds the runs behind the four rules for memory and behind the causes that the text names. Its part `pause` (review round 2) times copy and matmul on the card itself, the matmul after a rest, the 2 MiB limit of small copies, and late errors with CUDA_MODULE_LOADING=EAGER. `growing.py`, `more_memory.py` and `late_quiet.py` belong to Advanced.
- **Nothing here fills the card**: the out-of-memory programs set their own limit first (`set_per_process_memory_fraction`).
- **No program may be named like a Python module** (`numbers.py` broke `import torch` for the whole folder).
- **Build**: `bash build.sh` writes `../index.html`; `lesson11/build_data.py` puts programs, outputs and errors into the text. One that was not recorded stops the build. `lesson11/time.txt` is the reading time.
- **After a new measurement**: tables in the text are typed by hand; `lesson11/check_numbers.py` names each number that no longer fits.
- **Checks**: `check_numbers.py`, `node lesson11/check_lesson.mjs [folder]` (both animations, figures, overlaps, reduced motion), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Where it ran**: one RTX 5090 with nothing else on it; a second card in the same computer was 89 to 100% busy.
- **Colours**: violet is a call, blue is work on the card or memory in use, orange is reserved and unused or a mistake, striped is waiting.

Core reading 32 minutes, 5 more in closed blocks, 7 in the other tabs (28 before review round 1). Ledger: 23 inherited units, from Making training fast, the topic's root and Storage, strides and views. The Mac numbers in Advanced are the older pages' and were not run again.

Review round 1 (cold read, checker, expert): section 7 now starts with four rules for blocks and shows how expandable_segments cures one case and not the other; section 5 takes its tables apart and says that ordinary memory with non_blocking waits for the queue (above 2 MiB, round 2); a plain .to("cuda") stands in every list of waiting lines. Withdrawn: 0.004 ms for a tiny sum (it is Python's time), and two causes that were not measured. The block sizes, the retry before "out of memory" and the 20 MiB portions of expandable segments come from PyTorch's source at 2.14.1 (Memory allocators); the sizes and results were run on 2.16.0, the source of 2.16.0 could not be fetched.

Review round 2: section 5 leads with one loop (154 MB, 20 ms of other work) in three ways, each as a sum; no other work is in a closed box, the four-way table of the line alone in Advanced A5. Section 7 keeps the main example open and puts the arithmetic of expandable_segments (12 and 17 portions of 20.97 MB) into a closed box. The 20.3 ms are explained as far as measured: the copy stays at 5.3 ms, the matmul falls from 16.6 to 14.7 after a pause; clock or power limit is not settled.
