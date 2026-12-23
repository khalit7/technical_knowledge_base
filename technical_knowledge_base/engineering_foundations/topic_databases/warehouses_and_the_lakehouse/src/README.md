# Source of Warehouses and the lakehouse

Lesson 15 of the databases course (new page, 2026-12-23). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Measurements**: `python -B lesson15/measure.py WORLD_PARQUET WORK_FOLDER [parts]` (pyiceberg 0.12.0, deltalake 1.7.0, DuckDB 2.0.1, pyarrow 27.0.0) writes `lesson15/l15.json`; `writer.py` is one of its two parallel programs. Files, rows and bytes repeat, except the number of refused commits and a few bytes of the lists. All parts take about 25 minutes (each part can run alone), most of it `small` and `top`. The sizes of list files depend on the length of the work folder's path.
- **Programs on the page**: `lake_1.py`, `look.py` (in an aside), `lake_2.py`, `lake_3.py`, run one after the other in one Python session; their output is recorded in `out_1.txt`, `out_look.txt`, `out_2.txt`, `out_3.txt`, so a build does not need Iceberg.
- **Build**: `bash build.sh`. `lesson15/build_data.py` writes `parts/50_js_lh_data.js` and fills `@@FILE@@`, `@@OUT@@` and `@@T@@` (`lesson15/time.txt`).
- **Figures**: `parts/51_js_lh_figs.js`: one drawing (pointer, lists, files) for the three animations; six still figures.
- **Advanced**: A1 to A7 are sections 8, 9, 10 and 12 of the older page (also in lesson 14's Advanced tab when this was written), with scripts 22 to 46. The old animation of the commit race is replaced by section 5 of the lesson; its text stayed. A8 is new.
- **Ledger**: 133 units with the ids of lesson 14's ledger.
- **Checks**: `lesson15/check_numbers.py`, `node lesson15/check_lesson.mjs [folder]`, `terms.json`, `ledger.json`.

## After the first review (2026-12-23)
A newcomer reading and an expert check. Corrected: most of the 727.5 MB of lists are old top files (`metadata.json`), kept by default, and expiry does not remove them, so a table with many commits needs three jobs; a commit that adds a column makes no snapshot; the four steps of a deletion hold when files are written anew; 4 requests, not 1. New: what a list is made of (three layers, with a figure), the lost update in a plain folder run with two users, the removal of old list files in the program and in the big table, the parts of the sum behind "30 times", what day size would justify a partition. The slogan is now "Files that never change, and one pointer that moves". The first program only makes, changes and counts; the look at the files is in an aside.

## After the second review (2026-12-23)
Corrected: steps 2 to 4 of a deletion come after the next append, because right after the delete the newest list still notes the replaced files with their smallest and largest values (measured: one part of the newest list names them, none after an append). The program and the big table follow this order; the table now counts the parts that name the replaced files. Partitioning is rewritten: first when it is worth it, then a table of its own with the column `sent_day`, the exact condition, and why `sent_at` is not read. "Which one, when?" says how the product deletes with plain files.

## After the third review (2026-12-23)
A deletion has five steps everywhere (delete, the next append, expire, remove the old data files, remove the old list files): text, table, program, animation b, summary, interview. In the drawings the append of section 4 is list 6, so section 5 starts from list 6. The library's check of section 5 (pyiceberg `update/validate.py`) looks at files that are new and at files noted as deleted; in our run it already stopped at the new one.
