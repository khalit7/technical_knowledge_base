# Processes: fork, exec, wait: sources and how to rebuild

`bash build.sh` writes `../index.html` from `parts/` and the recorded runs.

## The rebuild of 2026-12-31: lesson 2 of the operating systems course
The page "Processes and the system-call API" became lesson 2. **Reading** is new, taught from zero (plan: `lesson_plan.md`; 31 min plus 5 in closed asides after the first review; it was 50 plus 19). The old Reading tab is kept whole in **Advanced** (all ids kept; its sections 1 to 10 became A1 to A10, one part file each).
- Reading: `10_header.html`, `20_read_a.html` (opening, 1 to 4), `_b` (5 to 7), `_c` (8, 9, summary, interview), `03_pr_css.html`, `51_js_pr_figs.js`; prefix `pr-`.
- Advanced: `30_tab_adv_0.html` (new: start methods timed and counted, from the root page's table, tracer and our runs; two debug cases from the root's Debug lab), `31_tab_adv_a.html` (the whole picture), `_b` (A1 the record), `_d` (A2 fork), `_e` (A3 exec), `_f` (A4 wait and orphans, the tree simulator, the pointer to what moved), `_i` (A5 limits and identity), `_j` (A6 start methods, DataLoader), `_k` (A7 interview, OSTEP map), `_z` closes the tab.
- `lesson2/`: the programs shown on the page, `run.sh` and `in_box.sh` (all runs, about 2 minutes, in the course's container; kernel 6.8, x86-64), `out/` (what they printed), `fill.py` (puts files, outputs and values into the page and writes `40_js_pr_data.js`), `check_numbers.py`, `check_lesson.mjs`.
- Corrected in the old text: state D and SIGKILL; the torchrun trap is a race (8 of 10); subprocess uses posix_spawn by default in Python 3.13; a parent that ignores SIGCHLD leaves no zombies; the DataLoader's SIGTERM handler; costs that belong to the old machine are named as such.
- `ledger.json`: units 442 and up come from the root page.
- Old checks (`check_stages.mjs`, `check_ui.mjs`, `check_embed.py`, `check_sim.mjs`) still pass; the first two open the Advanced tab.

## Moved out on 2026-12-31 (one owner per subject)
| What | Now in |
|---|---|
| old A2, system calls (with the 3D stage of one `os.read`, the disassembly, the cost ladder) | `../system_calls`, Advanced; the stage was not carried over, a table there holds its steps |
| old A7, descriptors, pipes, close-on-exec, descriptors passed between processes (with its 3D stage and the descriptor tool) | `../file_descriptors_and_pipes`, Advanced |
| old A6 signals; PID 1 (from A5); process groups and sessions (from A8); torchrun, the ten start-up variants, preemption (from A9) | `../signals_and_clean_stops`, Advanced |

What stayed was renumbered A1 to A7 and Fig. 1 to 3 (job, fork, exec). Six interview questions went with their subjects. Records used only by these parts were deleted here; the same files are in the new owners' `src/old_runs/`. Kept here: `runs/out/strace_meta.txt` with its two scripts (the record behind strace's "4 wait4, 4 ptrace, 2 write" on lesson 1) and `runs/out/c_runs.txt` whole (its blocks E2, E3, E5 and gdb belong to the moved parts; `in_container_c.sh` no longer makes E2, E3, E5). In `ledger.json` the moved units are `owned:<new page>`; unit 487 is new.
`check_embed.py`, `check_sim.mjs`, `check_stages.mjs` and `check_ui.mjs` test what is left: 12 numbers, the tree simulator, three stages, one widget.

Everything below describes the page before the rebuild, with the parts that have moved since: a history, not the present state.

## The old page: sources and how to rebuild

`sh build.sh` writes `../index.html` from `parts/`. `sh run_all.sh` re-records every measurement (Docker, image `kb-os-lab:1`, about 15 minutes), rebuilds the data and the page, and runs the checks.

## Shape (rebuilt 2026-10-24 to the teaching contract)
A child page of Topic: operating-systems (method: `.claude/skills/explainer-page/page-kinds/topic-child.md`; `teaching/teaching-contract.md` governs). Two tabs: **Reading** and **Further reading**. Reading opens with the core idea in one sentence, a hero figure (the job's process tree above the system-call boundary, one trainer's kernel record below it, each part tagged with what fork, exec and a thread do to it), "You need" and new terms; the calls-in-one-table summary is a closed block. Then the subject's own order: the process, system calls, fork and threads, exec, wait and PID 1, signals, descriptors, groups and limits, the training job, and a closed depth section (interview rehearsal, OSTEP map). It links the root's Syscall tracer, OS simulators and Debug lab rather than repeating them, and uses the root's numbers where they exist (syscall ladder, start-method timings).

## Parts
- `01_head.html` (shared CSS, copied from the root), `10_header.html` (subtitle with the measured reading time), `20_read_a.html` .. `20_read_k.html` (Reading; `_a` carries the Reading styles, the nav and the top), `20_read_z.html` (closes the tab), `39_tab_more.html`.
- `02_split.html`, `21_js_rd_common.js`, `25_js_s3.js` (renderer v2) and `99_js_tabs.js`: the explainer-page skill templates, copied unchanged (storage key `os-proc-tab`); `build.sh` is the template's.
- `22_js_data.js` (generated by `build_data.py`), `23_js_rd_misc.js` (drills, disassembly), `24_js_rd_syscall.js` (the cost chart), `25_js_rd_proc.js` (the /proc snapshot and raw outputs), `26_js_rd_fork.js` (fork-cost chart, Python table), `27_js_rd_signals.js` (latency table, mask decoder, Fig. 6 three endings), `30_js_fdsim.js` (descriptor model and scripts), `31_js_rd_fd.js` (the descriptor tool, a widget, with every preset and your own script), `32_js_rd_figs.js` (the DataLoader figure), `36a` to `36f` (the six 3D scenes, below), `33_js_lab.js` (`TREESIM` and the tree simulator in section 5), `34_js_stop.js` (the ten start-up variants in section 9).

## The 2026-10-24 rebuild: what changed and why
- **Top**: core sentence, a new static hero, "You need" (the root's section 1 and the four pages this one links instead of re-teaching), eight new terms. The old "What this page adds to the root" box and the table of contents were cut as fat; the one-screen table became a closed summary.
- **Both lab tabs moved into Reading** (the teaching contract: a tab whose content explains one mechanism moves beside the claim). The process-tree simulator (Linux rules against OSTEP's fork.py, checked against 36 recorded trees) now sits in section 5 beside the reparenting run; the descriptor stepper merged with the old Reading leak/fix animation into one stepper in section 7 with every preset (measured leak and fix, the shell pipeline, both orders of `2>&1`, the shared offset, your own script); the Shutdown lab's ten variants (chart, table, per-run tree and log) now sit in section 9 beside the torchrun trap and the preemption checklist.
- **New visuals for mechanisms that had none**: clone flags as shared-or-copied rows for fork, a thread and vfork (section 3: threads against processes, which this page owns); a signal's life from generation to delivery (section 6); the three descriptor tables after open, fork and a second open (section 7, drawn by the same model as the stepper); the DataLoader's processes, queues, SIGCHLD and watchdog (section 9).
- **No autoplay**: the template `21_js_rd_common.js` replaced the old one, which played each animation the first time it scrolled into view; mode switches no longer start playback either. `check_ui.mjs` now fails if any animation leaves step 0 before the reader acts.
- **Depth in closed blocks**: the task_struct field table, the two ABIs, the annotated glibc disassembly, kernel entry and exec function by function, the flag-by-flag copy functions and refused combinations, raw outputs of the C runs, the strace-of-strace bill, the dash trap in the first exec experiment, PR_SET_PDEATHSIG, the job's descriptor tables line by line, the limits table, identity and capabilities, the DataLoader's five stages with line numbers, how the shutdown runs were made, the interview rehearsal and the OSTEP map.
- **Deleted as fat**: the old common-mistakes block (every mistake restated a core section; each one's unique point is kept where it belongs, for example the order of `2>&1` in section 7 and "bash execs a single simple command" in section 9), tab introductions and pointers to the removed tabs, wind-ups.
- **Corrections**: the latency prose said the handler runs "within a fraction of a millisecond" for interruptible waits; the recorded `time.sleep` runs give 0.3 to 2.8 ms, now stated. Further reading's "Topic: protocols" link pointed at Networking foundations' id; the label now says Networking foundations.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 51 min | 44 min |
| Reading, closed details | 3 min | 19 min |
| Other tabs, core | Process lab 1.8 + Shutdown lab 3.8 + Further reading 2.8 min | Further reading 2.6 min |
| Core total, excluding Further reading | 56.8 min | 44.4 min |
| Visuals drawn in Reading (svg at least 120 x 80 px) | 3 | 9 |

Why 44 minutes is right: the page owns ten sub-areas of the process API (the record, the system-call boundary and its cost, fork and threads, exec, reaping and PID 1, signals, descriptors and pipes, groups and limits, the DataLoader and torchrun, preemption), and now also carries the two labs' content inline, each with its measured evidence. About a fifth of the core words are figure captions, stepper captions, the predict-then-reveal answers and script-rendered tables of real runs. What made the old page long (kernel line-by-line walks, provenance, raw outputs, reference tables, the mistakes list and interview answers) is closed or cut.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
435 units: core 299, depth 126, fat 9, owned 1 (the root's 0.021 s fork start-method timing). 411 were drafted from the old page (all four tabs) by `ledger.py init`, keyed against the new page with the longest shared word sequence and reviewed by hand where the match was short; 24 were added by hand for script-rendered tables, charts and steppers (latency table, Python spawn table, fork-cost and syscall-cost charts, the os.read stepper, the mask decoder, the three endings, the shutdown table, the tree simulator's check), each keyed to a static caption. Fat units carry a `note`.

## Measurements (`runs/`)
All in containers named `os-proc-*`, capped with `--cpus` and `--memory`, `--rm` (the shutdown runs remove their own named containers), on Docker Desktop's linuxkit VM (Linux 5.10.104, arm64, 5 CPUs), 2026-10-05. No privileged containers, no added capabilities.
- `run_c.sh` → `out/c_runs.txt`: E1 `spawn_cost.c`, E2 `sigqueue.c`, E3 `pipes.c`, E4 `fdshare.c`, E5 `cloexec.c`, E6 `lifecycle.c`, E9 `sysc.c` (plain and under strace), Python `os.getppid`, gdb disassembly of glibc `read`. The `== E14` block in `c_runs.txt` is a superseded first version (it exec'd `/bin/sh`, whose startup clears the mask and installs handlers); the page uses `run_exec.sh` → `out/c_exec.txt` (`exec_keep.c` + `showself.c`). `in_container_c.sh` no longer runs E14.
- `run_reparent.sh` → `out/c_reparent.txt`; `run_clones.sh` → `out/clone_flags.txt`; `run_meta.sh` → `out/strace_meta.txt` (strace traced by strace; per-call costs are differences between N = 1000 and 2000).
- `run_py.sh` → `out/py_handler_latency.txt` (`py/handler_latency.py`), `out/py_spawn.txt` (`py/py_spawn.py`).
- `run_proc.sh` → `out/proc_snapshot.txt` (the job's `/proc` while training).
- `run_shutdown.sh` → `out/shutdown/<variant>_<rep>.txt`: the root's `src/trace/job/train.py` (mounted read-only, unchanged) under ten start-up variants, 3 runs each; `py/ignore_term_in_workers.py` is the fix wrapper for variant 10. A first full series (before full logs were kept) was overwritten by this one; its results agreed except that one `--init` group-signal run logged "got signal".
- `inputs/ostep_fork_cases.json`: OSTEP `fork.py` final trees for seeds 1 to 12 (default, -R, -L), made by `inputs/ostep_fork_gen.py` from the homework repository (fork.py itself not copied).
- Kernel source cited at tag v6.12 (the root page's pin); glibc 2.36 and CPython 3.11.2 sources at their tags; torch 2.14.1 read inside the image.

## Checks
- `python3 check_embed.py`: `22_js_data.js` equals what `build_data.py` builds from `runs/out/`; 23 numbers in the prose recomputed from the data; the ten shutdown variants (Reading section 9) match what the page says; no private paths or tokens.
- `node check_sim.mjs`: the tree simulator reproduces all 36 recorded fork.py trees and Linux's reparenting run; every descriptor script runs and ends as described.
- `node .../src/check_ui.mjs <outdir>` (from the repo root): the two widgets never play by themselves; every control at 390 dark and 920 light, no errors, NaN, undefined or sideways scroll; screenshots.
- `node src/check_stages.mjs [shots dir]` (from the page folder or the repo root): the six stages and Fig. 6 play once in view, stop off screen, step to their last step in every mode with one list item per step, never move under reduced motion; the step lists' numbers equal the page's data and descriptor model; the splits are two columns at 1400 px.
- `sh html_utils/checkpage.sh <folder>`.

## Topic close (2026-10-24)
Further reading times and titles were brought in line with each page's header and the rebuilt root (Reading: 24 min, plus 7 in closed details); references to the root's retired sections and simulators were reworded.

## 2026-11-07: split layout and six 3D stages (the 2026-11-06 rollout)
- **Templates**: `02_split.html`, `21_js_rd_common.js`, `25_js_s3.js` (renderer v2), `99_js_tabs.js` (key `os-proc-tab`) and `build.sh` copied unchanged from the skill; the eased-step CSS (`rd-fwd`) added to `01_head.html`.
- **Six 3D stages**, one scene file each (`36a` to `36f`), each with an `ol.sx` step list on the left, all driven by the page's own data or model. Colours on every scene: orange a system-call crossing, purple a signal, teal data moving, blue user space (a glass plate), gold the kernel's records (the floor).
  Fig. 1 hero (`36a_js_sc_hero.js`): the recorded job from the `/proc` snapshot (sh as PID 1, python 13 with 8 threads, workers 27 and 29 with 4) on the user plate; each record under it (one task per thread, shared mm, files, sighand); a crossing (`PD.sysc`); fork's copied records pointing at the same pipe inodes; SIGTERM and SIGCHLD arriving. Replaces the static hero.
  Fig. 2 (`36b_js_sc_sc.js`): one `os.read` from Python to `sys_read` and back in three modes (open fd, EBADF, strace), registers as plinths, counters from `PD.strace_meta`; the old 12, 12 and 17-frame stepper grouped into 8 explained steps per mode. Replaces the 2D stepper.
  Fig. 3 (`36c_js_sc_fork.js`): fork copies the page tables (VmPTE from `PD.spawn`) and not the pages; a write copies one page; a thread copies nothing; vfork and posix_spawn borrow. No times on the stage, so the 1 GiB drill after it stays a prediction. Replaces the clone-flags figure.
  Fig. 4 (`36d_js_sc_exec.js`, new): the recorded exec run (`PD.execkeep`): memory image replaced, fd 6 closed, handler reset, ignored and blocked kept, PID 17 kept.
  Fig. 5 (`36e_js_sc_sig.js`): a signal's life, with the run's 1,000 SIGUSR1 into one pending bit and 1,000 SIGRTMIN into a queue (`PD.sigq`). Replaces the static figure; the three-item kernel list became its seven steps.
  Fig. 7 (`36f_js_sc_fd.js`): the three tables drawn from any `FDSIM` state (processes on the plate, fd tables, descriptions with offset and refs, objects), in three modes: a new script `tables` (open, fork, write, a second open, dup2), the measured leak and the measured fix, their frames grouped into 6 or 7 steps. Replaces the three-tables figure.
- **Fig. 6, one SIGTERM, three endings** stays 2D (lanes in time) and plays once in view; its JS captions moved into three step lists (`sx-term-*`) and the caption box was removed.
- **Widgets** (long-replay rule, case b): the tree simulator and the descriptor tool (`RD.anim({auto:false})`) never play by themselves; the tool opens on the last frame of the shell pipeline. Fig. 7 is the explained replay of the leak and the fix.
- **Kept 2D, moved into splits** (text left, figure, chart or table right): the cost ladder (log axis), the fork-cost chart and the Python spawn table, the handler-latency table, the mask decoder, the tree simulator, the descriptor tool, the DataLoader figure (labels raised to 11.5 to 12 px), the ten start-up variants. They stay 2D because their message is numbers on an axis, a table, or a flat structure.
- **Full width**: section 1 (the `/proc` text and the state table), pipes, async-signal safety, the multi-threaded fork paragraph, section 8, start methods, torchrun, preemption, section 10.
- **Cut as restatement** (now carried by a step list): the old hero caption, the static figures' captions, the errno sentence of section 2's contract paragraph (Fig. 2's EBADF mode and the disassembly block keep it), the copy-on-write sentence and the strace flags sentence of section 3, the "everything that confuses people" wind-up and the "leak, measured" paragraph of section 7. A broken duplicate heading (`<h3>Generated` left unclosed) was removed.
- **Checks**: `check_stages.mjs` (new, from Memory allocators): problems 0 at 1400 light, 920 light, 390 dark and under reduced motion; it also checks the numbers in the step lists against `PD` and the descriptor model. `check_ui.mjs`: the never-autoplay block now covers only the two widgets. `check_embed.py`: the privacy scan looks the login name up with `getpass` (case-sensitive, never spelled) and skips `__pycache__`. `check_sim.mjs` runs the new `tables` script too.
- **Ledger**: 441 units (core 304, depth 126, fat 10, owned 1), problems 0. Six units added for facts the step lists state; one wind-up made fat; six keys changed.
- **Length**: Reading core 44.4 to 55.3 min (10,215 to 12,709 words), closed 18.9 min unchanged, Further reading 2.6. The audit counts every step list, including the alternative modes' lists that are hidden until their mode is chosen (Fig. 2's EBADF and strace lists, Fig. 6's two other endings, Fig. 7's leak and fix: about 1,100 words, 4.8 min); the default lists add about 1,800 words that were script-written captions (uncounted before) or are new explanations of the stages. Without the hidden lists the reading is about 50 min. Nothing knowledge-bearing was cut.

- **Section 9, server threads and last lines** (last expert check, 2026-12-31, on the PC directly): with torch preloaded the server had 32 threads before its first copy with pip's NumPy (Python 3.12.12) and 1 in the container; 1 after the first copy (OpenBLAS registers a fork handler). A script without the guard ended with EOFError on 3.13.12 (3 of 3) and ConnectionResetError on 3.14.3.
