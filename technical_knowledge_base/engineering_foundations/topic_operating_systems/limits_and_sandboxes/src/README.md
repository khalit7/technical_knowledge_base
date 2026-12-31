# Source of Limits and sandboxes

Build: `bash src/build.sh`. It runs `lesson18/fill.py`, which puts the recorded outputs into the text.

## Built as lesson 18 (2026-12-31)
New page. Reading 33 min plus 5 in closed asides: nine walls need nine short sections, each with one run. The Advanced tab was taken over from lesson 17's page (its A4 to A8, A10, A12 are A1 to A7 here, same element ids), with corrections: runc has the quadratic weight since 1.3.2; Docker 29.1.3's filter counted against Linux 6.8; MemoryQoS on by default since Kubernetes 1.37 but setting nothing by itself; size a memory limit by anon plus shmem, not by the peak.

- `lesson18/generated.py`: the program of the puzzle, harmless on purpose. `walls.py`: 32 runs, one per combination of five walls, into `out/walls.json`. `run.sh [name]`: the smaller runs. `guest.sh`, `by_hand.sh`, `greedy.py`: in the virtual machine only. All containers are named os-l18-... and have hard limits.
- `lesson18/count_profile.py`: Docker's filter against the system call table (`inputs/`).
- Checks: `lesson18/check_numbers.py` (text against runs), `lesson18/check_listings.py` (runs every printed command), `lesson18/check_lesson.mjs` (figures in a browser).
- Advanced: `gen_data.py` writes `parts/22_js_data.js` from `raw/`; `recompute.py` checks it. `exp/` holds the scripts of October 2026.
- `lesson_plan.md`, `terms.json`, `ledger.json`, `viz_ideas.md`.
