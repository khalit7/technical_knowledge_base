# Operating systems: the map: sources and how to rebuild

`bash build.sh` writes `../index.html` from `parts/` and the recorded runs. New page of 2026-12-31: lesson 21, the last of the operating systems course (plan: `lesson_plan.md`). Prefix `mo-` (Look up `lk-`, Practice `pr-`).
- Reading: `20_read_a.html` (opening, 1, 2), `_b` (3: slow, killed, stuck), `_c` (3: lost, container), `_d` (4 to 7, summary, part 6, interview); figures `51_js_mo_figs.js`.
- `lesson21/`: the five broken programs and their repaired versions; `run.sh [name ...]` runs them, the healthy job and the six cases (`cases/`) in the lab's container and keeps the output in `out/`. Only in a container with limits: they fill memory, hang or are killed.
- `lesson21/fill.py`: puts programs, outputs and values into the page, stops if a run no longer says what the text says, and turns `[[13]]` into a link to lesson 13. `@@LINES x.py 4,6-7@@` prints lines of a program with their numbers.
- `lesson21/collect.py` copies the "If you see this" tables of all lessons into `lookup_rows.json`; `lookup.py` groups and merges them (each row must be used once). After a change in a lesson's table: run `collect.py`, then `build.sh`.
- `lesson21/practice.py`: decision tree (`TREE`) and drill, reworded from the Debug lab of the topic root (`cases/old_drill.json`, `cases/old_tree.json`).
- `run.sh typed`: the page's commands typed into terminals (`docker exec -it`); `run.sh after`: what `docker inspect` still says when the container's main program has ended.
- Checks: `python3 lesson21/walk_tree.py` (every case through the tree), `node lesson21/check_search.mjs` (pasted messages in Look up), `python3 lesson21/check_facts.py` (every number, command and sentence taken from a lesson is looked up there; sums; tables unchanged), `node lesson21/check_lesson.mjs [folder for screenshots]`.
