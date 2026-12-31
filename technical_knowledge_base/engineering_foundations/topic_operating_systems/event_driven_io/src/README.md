# One thread, thousands of waits: sources and how it is built

New page, lesson 14 of the operating systems course (2026-12-31). `bash build.sh` runs `lesson14/fill.py` (recorded runs into the text and into `parts/40_js_ow_data.js`) and assembles `../index.html` with the course's `world_draw.js`.

| Tab | Parts |
|---|---|
| Reading `t-read` | `20_read_a` to `20_read_d`, figures `51_js_ow_figs.js` (two animations: epoll step by step, loop.py step by step) |
| Advanced `t-adv` | `30_tab_adv_a`, `_b`: sections rd-s8, rd-s8b, rd-s8c, rd-s9, two interview answers and the OSTEP row of the page `concurrency` (lesson 12), ids kept, corrected; JS 22, 23, 25 to 28; its runs of October 2026 in `runs/` |
| Further reading `t-more` | `39_tab_more` |

Runs (`lesson14/run.sh`, output in `lesson14/out/`): without argument the small programs in the lab's container (Linux 6.8, Python 3.13.5; network programs over the loopback inside it); `guest` the collector with 100 and 10,000 connections (three starts each), the kernel's looks counted with bpftrace, a file read from the disk, io_uring, in the lab's virtual machine (Linux 6.12.123); `more` the runs added after the expert review (`lesson14/more/`: the GIL behind the helper-thread row by switch interval, where the threads sleep, the free memory a waiting thread takes, a poll that sleeps, eight cold reads of a file, io_uring's time; `out/gil_first.txt` is the expert's own round of the same program); `cost` one question with 10 to 10,000 pipes (three starts, the lab's timelock).
Checks: `python3 lesson14/check_numbers.py`, `node lesson14/check_lesson.mjs [shots]`, `terms.json` with `html_utils/term_order.py`, `ledger.json` (73 units: core 56, depth 11, fat 6; problems 0). Plan: `lesson_plan.md`.

Corrected in the Advanced tab: a waiting thread also costs kernel memory; a large address space is not only stacks; FD_SETSIZE is glibc's; epoll refuses ordinary files and poll calls them always ready; Docker 29 refuses io_uring; `kernel.io_uring_disabled`; memlock and SQPOLL rules named as rules of 5.10; cross-references.

Shortened in the shown output: strace's `data=` values (only the lower 4 bytes, which Python sets), addresses in accept4, the asyncio debug line. Not measured: edge-triggered against level-triggered in time, io_uring with reads that wait for the disk. That a waiting thread costs 52 to 54 KB was measured in one run: the fall of the machine's free memory with 10,000 collector threads, three starts in the virtual machine (`lesson14/more/collector_free.py`, `out/memory_collector.txt`). The runs of the last check are in `more/in_box.sh` (`bash lesson14/run.sh last`); that the helper process needs the main guard with Python 3.14 was seen with 3.14.3.
