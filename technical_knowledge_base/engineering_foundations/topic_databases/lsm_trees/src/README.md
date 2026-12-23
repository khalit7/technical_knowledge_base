# Source of LSM-trees

Lesson 8 of the databases course (new page, 2026-12-23). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Measurements**: `python -B lesson8/measure.py [parts]` with the course's environment (PostgreSQL 18.7 through `dbw.py`, port 55408; RocksDB 11.14 through `lsm.cpp`, which it compiles) writes `lesson8/l8.json`. It works in the course's data folder for lesson 8; a run of all parts deletes it, a run of single parts leaves the event files there. Bytes and counts repeat; seconds are rough. The `stall` part does not wait for the disk and depends on the timing of the background work: rerun it and its table changes a little. A full run takes about 25 minutes.
- **Hand example**: `lesson8/by_hand.py` (asserts), `mini_lsm.py` and `try_it.py` (printed on the page; `build.sh` runs `try_it.py` and prints what it says).
- **Build**: `bash build.sh` writes `../index.html`. `lesson8/build_data.py` writes `parts/50_js_lt_data.js` and fills `@@FILE@@`, `@@PART write@@`, `@@OUT try@@`, the filter table and `@@T@@` (`lesson8/time.txt`).
- **Figures**: `parts/51_js_lt_figs.js`: one drawing for the five animations (sections 2, 3, 4, 6, 7) and six still figures. Orange = in memory, new or being compared; blue = on the disk; grey = done or out of date.
- **Advanced**: sections 6 and 7 of the older page "Storage engines and indexes" (also still in lesson 4's Advanced tab, A6 and A7, when this was written), and A6, more of this lesson's runs. The laptop's numbers say so. The stage and the lab were not copied; the lab is linked.
- **Length** (audit, 230 words a minute): Reading 31 min and 7 in closed asides; Advanced 12.
- **Ledger**: 69 units with the ids of lesson 4's ledger: core 54, depth 4, owned by lesson 4 (the lab) 11.
- **Checks**: `lesson8/check_numbers.py` (text against `l8.json`), `node lesson8/check_lesson.mjs [folder]` (animations, figures, overlaps, reduced motion), `terms.json`, `ledger.json`.

## After the first review (2026-12-23)
A newcomer reading and an expert check. The rule of section 8 is now "a page that collects few new keys before it is written", with checkpoints as the third cause (`larger`: one and ten). RocksDB at 128 MB: only memtables and block memory grow (8.8; the earlier 4.5 also had larger levels and files). New runs: `copies` (share of page copies in the log), `check` (a get before each put), `short` (ranges of ten ids), `unsynced` (the range in A6); `tiered` now watches the folder every 2 ms, merges included. The app makes the version 7 id, not the INSERT. Section 6 has the example in two levels and the rule that a higher level is newer.

## After the second review (2026-12-23)
Every number in the main line now has its sum or its reason beside it, or stands in A6. Section 3 names the second memtable, the cause of the write stall; the table there shows memtable sizes against time, with the sum bytes x events / 25 MB. A larger memtable does help on a slow disk (the first review's text said the opposite). Section 8 counts in bytes per event instead of factors. Tiered is first counted by hand on six files. New runs: `quarter` (a checkpoint after every 250,000 events) and `memtables` (the slow disk with 2, 8 and 32 MB, and tiered). The lower limit of a level (8 MB here) and the rule that overlapping files of level 0 go down together are from RocksDB's `version_set.cc`.

## After the third review (2026-12-23)
Fewer numbers. Section 8 gives the idea by hand, then one table with the main case, then one number for each thing that changes it; the other settings are in an aside, the rest in A6. Leveled against tiered: six files, both ways waiting for three. "Places to ask" is defined at the levels. Corrected: the look before each write costs one block for about 28 events, not ten, because RocksDB's block counter also counts what merges read (99,382 minus 63,464).

## After the fourth review (2026-12-23)
The levels are one example in four steps (before the merge, after it). The full disk starts from section 8's 310 bytes and says that only 122 had been written yet. Sizes of the levels and the other sums of the slow disk are in A6.

## After the fifth review (2026-12-23)
Section 8 shows both engines in the same three settings in one table (PostgreSQL with ordered ids, 254, must not stand beside RocksDB with random ones, 345: like for like it is 78). The parts of the sums, the checkpoints and the log are in the aside. The levels say what starts a merge, why there are levels, and the price.

## Polish after the sixth reading (2026-12-23)
The bill's table shows the parts of every sum, and the text says why the opening had about 13,200 bytes for each event. The levels say what a limit counts and why about ten files lie below. The sum of the stall is in an aside. That flushes go before merges (RocksDB's Rate Limiter page) was taken out again: the expert showed that it is not the reason for the 17 files.

## Review as lesson 8 of the databases course (2026-12-23)
A new page. Six rounds, raw reports in `review/`; after round six 19 of 22 parts stood at 4 or 5 and three at 3 (the levels, the bill for a million events, the full disk). They were repaired; the expert checked the repair (one wrong reason taken out, tested), and a new newcomer read these parts and "Reading and space" once more: all four at 4 (`coldread_v7`). After that the lead added two clauses and the calm store's 3 blocks beside the 18 of the piled-up one (`l8.json`, "short ranges").
