# Signals and a clean stop: sources and how to rebuild

`bash build.sh` writes `../index.html` from `parts/` and the recorded runs.

New page of 2026-12-31: lesson 4 of the operating systems course. **Reading** is new, taught from zero (plan: `lesson_plan.md`); **Advanced** is taken over from three older pages.
- Reading: `10_header.html`, `20_read_a.html` (opening, 1 to 3), `_b` (4 to 6), `_c` (7 to 9, summary, part 1, interview), `03_sg_css.html`, `51_js_sg_figs.js`; prefix `sg-`.
- `lesson4/`: the programs shown on the page, `run.sh` (all runs, about 16 minutes, in the course's container; kernel 6.8, x86-64; KILL against a slow disk in its virtual machine, 6.12) with `in_box.sh`, `in_box_ctrl_c.sh`, `in_guest.sh`, `in_box_torchrun.sh`, `stop_from_outside.sh`; `out/` (what they printed), `fill.py` (puts files, outputs and values into the page and writes `40_js_sg_data.js`), `check_numbers.py`, `check_lesson.mjs`.
- Advanced: `31_tab_adv_a.html` (S1, a signal's life: section A6 of the processes page), `_b` (S2 number 1, from A5; S3 groups and sessions, from A8), `_c` (S4 torchrun, S5 ten starts, from A9; S6 seven starts, from the containers page), `_d` (S7 clusters, from A9), `_e` (S8 five cases of the root's Debug lab, S9 the root's tracer, S10 interview). The ids of the old sections are kept (`rd-s6`, `rd-s5-pid1`, `rd-s9-torchrun`, `rd-s9-sd`, `rd-s9-pre`).
- `old_runs/`: the recordings behind Advanced (October 2026, Linux 5.10 in a virtual machine on an ARM laptop); `build_adv_data.py` writes `parts/22_js_data.js` from them.
- Corrected in the old text: what a DataLoader worker does with SIGTERM (quiet if the parent sent it, killed otherwise; it prints nothing); `--init` does not cure a shell in between; the exit code after a stop depends on the scheduler; an EC2 spot notice is not a signal; Slurm signals the steps of a job, not "number 1".

## 2026-12-31: signals in an event loop
Added to Advanced S1 (id `sga-loop`): `loop.add_signal_handler` against `signal.signal`; program `lesson4/loop_signal.py`, output `lesson4/out/loop_signal.txt` (`sh lesson4/run.sh loop`), checked in `lesson4/check_numbers.py`, ledger unit 140. Links of the Advanced tab to lessons 2, 16 and 18 corrected.
