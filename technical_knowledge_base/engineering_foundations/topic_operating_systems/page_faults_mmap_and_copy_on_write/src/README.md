# Source of lesson 9

The plan is `lesson_plan.md`; the course's drawings and small machine are `../../src/world/`.

- **Build**: `bash build.sh`. `lesson9/fill.py` writes `parts/40_js_pf_data.js` and fills `@@OUT name@@` (output of a run), `@@V name@@` (a value or table rows) and `@@FILE name@@` (a program, as it was run). The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Runs**: `bash lesson9/run.sh` (container of 2.1 GB on the PC's kernel 6.8), `run.sh guest` (virtual machine, 6.12: the runs for which the kernel must forget its copies of files), `run.sh times` (three starts of 21 repeats in the timing slot; `parts.c` takes a first write apart). Each writes `lesson9/out/<name>.txt`.
- **Traced once by the expert** (`lesson9/trace_block_reads.sh`, guest, two starts): of the 131 MB of a cold `import torch`, page faults brought about 100 MB, read calls about 26 MB.
- **Not steady**: the fault counts with huge pages (290 or 801: how many aligned pieces fit, `huge_pieces.py`), and the faults of `all_rows.py` (157 to 159: 16 neighbours are aligned by address). The text says so.
- **Checks**: `python3 lesson9/check_numbers.py` (numbers written by hand), `node lesson9/check_lesson.mjs` (figures and the two animations), `node check_stages.mjs`, `node check_controls.mjs ../index.html` from the repository root (the three older stages in Advanced).
- **Advanced**: sections A1, A2 and A3 are sections 4, 5 and 7 of the former Virtual memory page, taken from lesson 8's Advanced tab with their ids; data in `parts/22_js_data.js` are the runs of October 2026 (Linux 5.10, ARM laptop), whose scripts and raw files are in `../../virtual_memory/src/exp` and `raw`. Added: the names on x86-64, the lock per mapping, `wp_can_reuse_anon_folio` and `vma_needs_copy` of Linux 6.8. A4 is the case "cow" of the root's Debug lab; its table is read from `../../src/debug/raw/cow_*.txt`.
- **Ledger**: 159 units: 112 of the old page, 4 of the Debug lab case, 43 of the lesson.
- **Reviewed** on 2026-12-31 (newcomer, checker, expert), round 1 applied: the two neighbour effects by name, why a tenth of the names copies the whole list, tensors as a second cure, six cases with two endings, the cause of the huge-page counts.
