# Source of System calls

Lesson 1 of the operating systems course (new page, 2026-12-30). The plan is `lesson_plan.md`; the course's drawings and small machine are `../../src/world/`.

- **Runs**: `bash lesson1/run.sh` runs `lesson1/in_box.sh` in the lab's container (the PC's kernel 6.8.0; Python 3.13.5, glibc 2.41, gcc 14.2, strace 6.13) and keeps each output in `lesson1/out/`. `run.sh times` measures (pinned to one CPU, medians of 21 repeats, three starts; only when the computer is calm: an ordinary function call must come out near 0.8 ns, otherwise the run was disturbed). `run.sh pc` measures the same prices directly on the PC (`out/times_pc.txt`) and the buffer of Python 3.14 (`out/python314.txt`). `run.sh guest` reads the kernel's own line about `halt` in a virtual machine (Linux 6.12).
- **How the prices are measured**: `cost.c` writes 1 byte with `pwrite` at changing places of a file; `times.py` holds the loops of the three programs; opening and closing the file is included in its times.
- **Build**: `bash build.sh` writes `../index.html`. `lesson1/fill.py` writes `parts/40_js_sy_data.js` and fills `@@OUT name@@`, `@@V name@@` and `@@FILE name@@`. The reading time in `parts/10_header.html` is written by hand after `audit_pages` (33 min, 5 in asides).
- **Outputs that are cut** (the page says so): the table of `strace -c` to two columns; the kernel's log line; the traces filtered by `-e`.
- **Figures**: `parts/51_js_sy_figs.js` (two animations, six still figures, two live boxes). In the buffer animation the bar is not to scale, and its caption says so.
- **Call tracer**: `parts/32_*` are copied from the root page's `src/parts/32_*` (recorded 5 October 2026 on an ARM laptop, data and scripts in the root's `src/trace/`). Left out: start methods (lesson 2), the SIGTERM path (4), the checkpoint (16). Changed: the introduction names the other machine and the x86-64 names of the calls; the 1 GiB reservation is marked as this ARM build's.
- **Checks**: `python3 lesson1/check_numbers.py` (text against the runs), `node lesson1/check_lesson.mjs [folder]` (animations, figures, live boxes, reduced motion), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Ledger**: 113 units: 40 to 79, 309, 310 and 422 to 424 of `processes_and_syscalls`; 32 to 57, 629 to 660, 666 to 670 and 679 to 682 of the root; the debug case "High system time". Seven are fat (headings and links).
- **Corrected here**: "a system call costs hundreds of function calls" holds on the ARM laptop only (about 60 here); under strace a call costs several µs more here, 124 µs there; the wrapper of glibc 2.41 has no `syscall` of its own (a helper has it).
- **Where a price holds**: the main line uses the container's (layered file system, Docker's filter): getppid 46 ns, 1-byte write 270 ns; the PC's own, 40 and 160, stand in one closed box. "Between 370 and 590 times" are the quotients of the three starts in `out/times.txt`.
- **The estimate for a network disk** (section 9): `lesson1/torch_calls.py` counts the calls of the whole command that concern the Python folder and may need the disk (stat, open, read, list).
- **Not measured here**: the 1 ms of a network disk (an assumption, said so), state D of a program that hangs on a network disk, `perf trace`, the ARM laptop's numbers (older runs).

## 2026-12-31: details taken over from lesson 2
When lesson 2 gave up its section on system calls, small facts came into the Advanced tab: the `t` state of a traced thread, how strace fetches the bytes, names in the sources of CPython and Linux, three more error numbers with their Python exceptions, two names in the source of glibc, and the LWN articles (ledger units 114 to 118).
