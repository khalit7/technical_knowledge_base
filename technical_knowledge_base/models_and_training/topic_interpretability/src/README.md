# Topic: interpretability, root page source

A lesson (teaching contract): lesson 0 of the interpretability course, "Start here: can we read what a model computes?". Title "Topic: interpretability", page prefix `it` (ids `it-...`, storage key `it-tab`). Built with `bash src/build.sh`. The running world (`world/`) belongs to the world agent and is read only here.

## Built as lesson 0 (2026-12-16 course shape), 2027-01-01

New topic, no old page: the ledger (`ledger.json`) was drafted by `html_utils/ledger.py init` after the first full build and labelled (284 units: 234 core, 40 depth, 10 fat; the fat units are the header line, the subtitle and the menus). Plan: `lesson_plan.md`; brief: the lead's `brief_l0.txt`.

**Reading** (five core ideas, split layout, all 2D): Start (the guest recap, magpie's prompt "Wade Vesrow lives in the town of" and the question), 1 Interpretability (magpie drawn as token columns and blocks), 2 Known answers (the fact table, the frequency ladder, accuracy by rung on three seeds), 3 Activations (attention from the last token and the logit lens, one figure with a toggle; the guess as a skippable check), 4 Activation patching (a five-step stepper: clean, corrupted, one piece copied, the whole name copied, the shares by block on three seeds), 5 The control (a same-town donor, untrained magpie, "by construction"), The answer (guess against measurement), The course (sixteen lessons, plain text, "Being built"), How to read the course, Where the course stops, Summary for later.

**Reading time**: 21 min, plus 4 in closed asides; Advanced 8 min (the build's count at 230 words a minute). The brief asked for a light lesson 0 of 20 to 30 minutes; the main line is one measurement, taught once, with its three controls.

**Advanced**: A1 accuracy by rung and by wording (the 10 wordings, 2 never trained), A2 every position and block (the whole name, then each position one at a time, real and control, three seeds; by rung), A3 the lens's first top-1 block and attention over every person, A4 the guest (architecture lesson 12's numbers quoted, not re-run), A5 reproduce.

**Numbers**: every number in the text comes from `lesson0/out/prose.json` (`@@key@@` in the parts), written by `lesson0/make_l0_data.py` from the condensed runs `lesson0/out/l0_s<k>.json` (trained, final checkpoint, step 7,539) and `l0_s<k>_u.json` (untrained, step 0), which `lesson0/l0_condense.py` writes from `lesson0/l0_measure.py`'s outputs (kept outside the repo, `~/kb_data/interp/l0/`). `lesson0/runs.sh` runs them all; `lesson0/l0_choose.py` chose the three people by a rule fixed before any patching run (the top rung, right in all three seeds, fewest name pieces; a partner of the same length from another country; a donor from the partner's town). CPU only, 4 threads, about 23 minutes for three seeds and their untrained controls (2027-01-01).

**What the runs showed** (seeds 0 / 1 / 2): towns right on rungs 1, 10, 100, 300, 1,000: 3/4/3%, 10/3/6%, 78/78/77%, 99/99/98%, 100%. Attention from " of" to the name's pieces 0.23-0.27 in block 1, 0.65-0.92 in blocks 4 to 6. Patching the whole name restores 0.97/0.92/0.88 after block 3, 0.80/0.78/0.71 after 4, 0.35/0.36/0.32 after 5, 0 after 6; " of" 0.03/0.03/0.04 after 4, 0.25/0.16/0.21 after 5, 1 after 6 (by construction); one piece alone at most 0.023 (the last piece). Same-town donor at most 0.008; untrained magpie P = 0.00012 in clean and corrupted runs (uniform over 8,192 tokens).

**Checks**: `html_utils/term_order.py` 0 problems (27 terms, `terms.json`); `ledger.py check` 0 problems; `check_controls.mjs` clean (the toggle and every stepper step at 390 dark, 920 and 1400 light); `checkpage.sh` fail=0, clipped 0; `verify_layout.mjs` 0 problems; no table cut at 1280 or 1400 (2027-01-01).

Not reviewed yet (the lead runs the newcomer review).

## Round 1 fixes (2027-01-02)
The measure is now P of the whole town (every piece, teacher forced); v1 scored only the first piece, which 39 of 48 towns share (v1's raw outputs kept in ~/kb_data/interp/l0/s<k>.json, the one number the page quotes in out/v1_note.json). Reran three seeds, their untrained controls and a second draw of pairs (`--pair-seed 2000`). The best single piece per pair replaces the average over pieces; the story says plainly that patching cannot tell "the town" from "who the person is" and points to lessons 2 and 5. Verdicts use the course rule (paired form) in a closed aside. Ledger re-drafted for the rewritten page (329 units: 279 core, 40 depth, 10 fat; v1's kept at ~/kb_data/interp/l0/ledger_v1.json). Checks: term_order 0, ledger 0, checkpage fail=0, check_controls clean, verify_layout 0, cut_tables ok.
