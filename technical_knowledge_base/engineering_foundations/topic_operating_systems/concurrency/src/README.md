# Threads, races and locks: sources and how it is built

## Rebuilt as lesson 12 of the operating systems course (2026-12-31)
Title before: "Concurrency: threads, locks, futexes, deadlock, and event-driven I/O". `bash build.sh` runs `lesson12/fill.py` (recorded runs into the text and into `parts/40_js_sl_data.js`) and assembles `../index.html` with the course's `world_draw.js`.

| Tab | Parts |
|---|---|
| Reading `t-read` (the lesson) | `20_read_a` to `20_read_e`, figures `51_js_sl_figs.js` |
| Race simulator `t-sim` | `32_tab_sim`, `42_js_sim_*`: the race half of the root's old simulator (its runs: the root's `src/sim/real/`); the deadlock half stays there |
| Advanced `t-adv` | `30_tab_adv_a` to `_c`, `_e`, `_h`: the old Reading tab as far as its subjects belong here, ids kept; JS 22, 23, 25_js_s3, 26, 28a to 28c |
| Further reading `t-more` | `39_tab_more` |

Runs: `lesson12/run.sh` (container), `run.sh times` (with the lab's timelock), `cpus`, `free` (other Pythons on the PC), `starts` (300 fresh starts of the race, sorted by overlap and CPU; the single add instruction), `futex` (futex calls without strace: counters in a copy of the lock, `count_futex.c`, and `perf stat` in the lab's virtual machine; strace slows the threads and hides the contention), `tsan`; what they printed is in `lesson12/out/`. Checks: `python3 lesson12/check_numbers.py`, `node lesson12/check_lesson.mjs [shots]`, `terms.json` with `html_utils/term_order.py`, and for the Advanced tab `check_embed.py`, `check_stages.mjs`, `check_controls.mjs`. Plan: `lesson_plan.md`.

Corrected in the Advanced tab: "every wait ends in one of two kernel queues"; the GIL checked "between bytecodes"; three instructions only for a volatile counter; kernel memory of a thread; multiprocessing's Queue; the pause in glibc's adaptive mutex (since 2.36; 2.35 has none); the guard page on x86-64; clone3 under Docker; FD_SETSIZE is glibc's limit; epoll refuses ordinary files; "never spin". It opens with the machine it was measured on.

## Clean-up of the Advanced tab (2026-12-31, after lessons 13 and 14)
Moved out, ids kept on the new pages: to `../waiting_and_deadlock` `rd-s4b`, `rd-s4c`, `rd-s4d`, `rd-s5`, `rd-s6`, `rd-s6b`, `rd-s10` with their scripts, runs, `recompute.py` and `lab_programs.json`; to `../event_driven_io` `rd-s8`, `rd-s8b`, `rd-s8c`, `rd-s9` with theirs. What stays: `rd-one` (Fig. 1), `rd-s1` threads, `rd-s2` races, atomic instructions, memory order, `rd-s3` locks measured, `rd-s4` the futex, `rd-s7` the GIL (now headed 5), `rd-s11` questions and the book. Interview answers and OSTEP rows went with their subjects. `parts/30_tab_adv_d`, `_f`, `_g` and the scripts 24, 25_js_il, 27, 28d, 28e are gone. `inputs/kept_values.json` holds four numbers that are still quoted here and whose runs are lesson 14's (`check_embed.py` compares them with those runs); `runs/out/pingpong.txt` stays, because the wake-up times are quoted in Fig. 1 to 3. `inputs/source_lines.txt` stays whole: it also holds the excerpts that lessons 13 and 14 cite. Ledger: 158 units are now `owned:` by lesson 13 (104) or 14 (54). Advanced: 19 min, plus 7 closed (before: 39 plus 15); `index.html` 432 KB before, 313 KB after.

# The page before the course (now the Advanced tab; the record of October and November 2026, before the clean-up above)

`sh build.sh` writes `../index.html` from `parts/` (same assembler as the sibling pages: `01_head`, `10_header`, `20_read_*.html`, `3x_tab_*.html`, every `*.js` in its own script, `99_js_tabs.js` last; `{{text|url}}` links).

## Data flow
1. `run_all.sh [name ...]` runs every experiment in its own capped container (`os-conc-*`, image `kb-os-conc:1` built from `runs/Dockerfile`) and writes `runs/out/*.txt`; `redact.py` strips host paths and container hostnames.
   - `runs/c/`: `threads.c` (clone recipe, TLS, create cost), `locks.c` (seven locks, four scenarios), `pingpong.c` (wake-up cost), `peterson.c`, `condvar.c` (if / while / one condition variable), `evloop.c` (select, poll, epoll cost against N), `edge_level.c`, `uring.c` (io_uring against pread).
   - `runs/py/`: `deadlock.py` + `deadlock.sh` (py-spy and /proc on a deadlock), `mp_futex.py` (shared futex), `gil_latency.py`, `conns.py` (2,000 connections: threads against asyncio), `job_threads.sh` + `classify_threads.py` (the root's training job: /proc, py-spy, gdb, strace counts; mounts the root's `src/trace/job/`).
2. `recompute.py` explores every interleaving of `inputs/lab_programs.json` (independently of the page's JavaScript) and fits poll's per-descriptor cost; writes `inputs/recompute_out.json`.
3. `make_data.py` turns the outputs into `parts/22_js_data.js` (`window.CD`: raw outputs verbatim, every number the prose shows, chart data, lab programs and counts).
4. `check_embed.py` checks that the built page carries the outputs byte for byte, that every `<b data-k>` number in the prose equals the recorded value, and that the lab counts equal recompute's.

`inputs/source_lines.txt`: the source excerpts cited (Linux v5.10, glibc 2.36, CPython v3.11.2, libuv, mio, PyTorch v2.14.1, NCCL v2.32.3-1) with line numbers.

## Tabs and parts (rebuilt 2026-10-24 to the teaching contract)
| Tab | Parts | What |
|---|---|---|
| Reading `t-read` | `20_read_a` (styles, nav, the idea in one screen: core sentence, hero, you need, new terms, the page in one table closed) to `20_read_h` (closed interview and OSTEP map); JS: `21_js_rd_common.js` (skill template, never autoplays), `22_js_data.js` (CD, generated), `23_js_read.js` (recorded outputs, thread picture, lock, GIL and epoll charts), `24_js_futex.js` (one lock, four designs), `25_js_il.js` (the scheduler lab, formerly the Interleaving lab tab), `26_js_vis.js` (hero, lost-update stepper, deadlock cycle, GIL against free-threaded, choosing tree), `27_js_ev.js` (five designs on one input and the scale sliders, formerly the Event loop lab tab) | sections 1 to 10 core, depth in closed blocks |
| Further reading `t-more` | `39_tab_more.html` | |

## The 2026-10-24 rebuild: what changed and why
- **Top**: the core idea in one sentence and a hero (every wait ends in a futex queue or the epoll ready list, with the measured costs), "You need" with the owners of processes, scheduling, language-level async, database concurrency and GPU streams, and a short list of new terms. The old "In one screen" table and the training job's thread lanes are a closed reference block.
- **Both lab tabs moved into Reading**, each beside the mechanism it explains: the Interleaving lab is now the scheduler lab inside section 4 (the lost wake-up), with a link from section 5 that opens its "if" scenario; the Event loop lab's animation and scale sliders are inside section 8. Tabs left: Reading and Further reading.
- **New visuals** for concepts this page now owns or that had none: the lost update as an interleaving (stepper, plain against atomic fetch-and-add, section 2); the deadlock wait-for cycle (static, section 6); the GIL build against the free-threaded build on the same job (before/after, section 7, totals from the Python page's measurement); a choosing tree with three cost cards (section 9, new section); the hero. The thread picture is now drawn at the measured width (it was a fixed 640 px SVG scaled down).
- **No autoplay**: `21_js_rd_common.js` is the skill template; the futex and event-loop animations no longer start on a mode switch. `check_controls.mjs` (new) clicks every control at 390 px dark and 920 px light and confirms, with normal and reduced motion, that no animation moves before the reader acts.
- **Depth into closed blocks**: TLS addresses, guard pages, clone3 and exit(); LL/SC and lock-free structures; futex hash table, shared futexes and the rest of the futex family; reader-writer locks; Lu et al.'s bug study; each runtime's loop at a pinned tag (kqueue and mio included); io_uring's memlock and capability failures; GPU-node threads; the raw outputs of the Peterson, condition-variable and io_uring runs; interview answers; the OSTEP map.
- **Deleted as fat** (ledger notes say why): drill questions whose answers now sit in the prose, the common-mistakes list (each restated a section; the two that did not, `os.cpu_count()` in a container and blocking in an event loop, moved into sections 10 and 8), headings and pointers to removed tabs.
- **Free-threaded Python** (owned here as the worked case): mechanism quoted from the CPython 3.14 free-threading how-to (internal locks in dict, list and set; biased reference counting; immortal objects; 1% to 8% single-thread overhead on pyperformance), numbers from the Python page (Python 3.14.8, 0.99 s against 0.37 s for four threads), not rerun here.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 42.3 min (9,721 words) | 34.1 min (7,837 words) |
| Reading, closed details | 2.9 min | 14.4 min |
| Other tabs, core | Interleaving lab 1.5 + Event loop lab 1.2 + Further reading 2.9 | Further reading 2.8 |
| Core total, excluding Further reading | 45.0 min | 34.1 min |
| Visuals inline in Reading (audit count) | 5 (+1 in a tab) | 11 |

Why 34 minutes is right: the page teaches ten mechanisms (threads, races and atomics, memory order, locks, the futex, condition variables and semaphores, deadlock, the GIL and its free-threaded replacement, readiness and completion I/O, the choice between them) and absorbed both lab tabs and three newly owned units (races drawn as interleavings, free-threaded Python, choosing threads, processes or async). About 1,100 of the core words are recorded outputs and script-written captions that are the evidence itself (the clone trace, the deadlock inspection, the edge-triggered run, the training job's threads, the lab's program text). What made the old page long (raw outputs, per-item tables, the futex family, runtime source lines, the GPU-node table, interview answers) is now closed and optional.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
344 units: core 209, depth 79, fat 56. 336 were drafted from the old page by `ledger.py init`; 8 were added by hand for script-rendered charts, tables, the lab counts and the event-loop animation (section "script-rendered"). Fat units carry a `note` saying why. No unit is labelled owned: nothing was handed to another page.

## Departures from the page-kind shape, and why
- **No tool tabs**: both labs explain one mechanism each, so they sit beside it in Reading (teaching contract, 2026-10-23).
- **No real images**: the page is about mechanisms (locks, queues, rings); no physical object or canonical figure would teach more than the diagrams.
- **Free-threaded numbers are quoted, not measured here**: the Python page owns the runs; this page shows the mechanism.

## Caveats
- The VM is shared with other agents' experiments: lock, ping-pong, GIL and io_uring timings are medians of 3 to 5 runs and the raw outputs show the spread. Cross-CPU wake-ups are expensive in this VM (an inter-processor interrupt through the hypervisor); the page says so.
- The lost-update stepper's values (41, 42, 43) are illustrative; the root measured the race at full speed.
- The futex animation's 3 µs time slice and 1 µs adaptive spin limit are illustrative; its other costs are measured.
- GPU-side threads (NCCL, ProcessGroupNCCL watchdog) are from source only.

## Topic close (2026-10-24)
Further reading times and titles were brought in line with each page's header and the rebuilt root (Reading: 24 min, plus 7 in closed details); references to the root's retired sections and simulators were reworded.

## 2026-11-07: split layout and 3D stages (the 2026-11-06 rollout)
- **Templates**: `02_split.html`, `21_js_rd_common.js`, `25_js_s3.js` (renderer v2) and `99_js_tabs.js` (storage key `os-conc-tab`) copied unchanged from the skill; `build.sh` cats `02_split.html` after `01_head.html`; the eased-step CSS (`rd-fwd`) added to `01_head.html`. Animations now play once scrolled into view and stop on any reader control; nothing moves under reduced motion.
- **Five 3D stages**, one scene file each (`28a` to `28e`), each with an `ol.sx` step list on the left: Fig. 1 hero (user space as a glass plate over the kernel floor: the futex queue and the epoll ready list, costs from `CD.v`); Fig. 2 the lost update as two thread lanes with the counter between them, three modes (plain, mutex, atomic; values 41 to 43 illustrative, costs measured); Fig. 3 glibc's 0/1/2 word and the kernel's bucket queue, three threads; Fig. 4 `deadlock.py` replayed from its recording (py-spy lines, three futex sleepers and the `--ordered` result parsed from `CD.raw.deadlock`); Fig. 5 eight connections through thread per connection, select / poll (one mode: their frames were identical), epoll and io_uring, with the old event-by-event counters drawn on the figure and the measured numbers (`CD.conns`, `CD.v`) in step 5.
- **Removed 2D visuals** (replaced by the stages): the hero SVG, the lost-update stepper, the static deadlock cycle, the event-loop 2D animation (`26_js_vis.js` and `27_js_ev.js` keep the rest).
- **Kept 2D** and moved into splits: thread picture (s1), lock costs (s3), GIL delay (s7), GIL against free-threaded (s7), poll against epoll with the scale sliders (s8), choosing tree (s9). The four-designs futex timeline (s4) is now a widget (`auto:false`): it opens on the finished run and never plays by itself (one frame per kernel event, a long replay). The scheduler lab, recorded outputs and section 5 stay full width.
- **Checks**: `check_stages.mjs` (new, from Transactions and concurrency): every stage plays when scrolled into view, stops off screen, steps to its last step in every mode with one list item per step, nothing moves under reduced motion, the widget never plays itself, step-list numbers equal `window.CD`. `check_controls.mjs`: its never-autoplay block removed (now covered by `check_stages.mjs`).
- **Ledger**: 344 units (core 209, depth 79, fat 56), problems 0; one key changed (unit 107, "it cannot know whether C is still asleep", now in Fig. 3's step 6, which replaced the prose sentence).
- **Length**: Reading core 34.2 to 40.4 min (7,861 to 9,289 words), closed 14.6 min unchanged, Further reading 3.1. The 1,400 added words are the step lists: they explain the five stages and replace captions that were script-written before (and so uncounted); 529 of them are the step lists of modes hidden behind toggles (the race and I/O stages show one at a time), so one pass through the open lists is about 38 min. Nothing knowledge-bearing was cut.
- **Counts of kernel calls** (section 7, 2026-12-31): the ranges cover our seven starts for each column (`lesson12/out/futex.txt`) and the expert's reruns of the same program: 28 with two threads (24 to 65 sleeps, 52,000 to 198,000 refused, 222,000 to 438,000 wakes for nobody) and 7 with four (up to 29,200 sleeps, 596,000 wakes for nobody). The library's lock: our three starts and three of the expert (209,385 to 484,322), in the guest.
