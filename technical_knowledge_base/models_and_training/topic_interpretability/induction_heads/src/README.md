# Source of "Induction heads: how does a model copy what followed last time, and when does it learn to?"

Lesson 7 of the interpretability course (page prefix `it7`). Build with `bash src/build.sh` (needs `l7/out/*.json`; the runs themselves are not needed to build).

## Rebuilt as lesson 7 (2026-12-16 course)

New page, built 2027-01-02. Six core ideas: the previous-token head, the induction head, prefix-matching and copying scores, K-composition, the phase change, the in-context learning score. Reading: 30 min main line, plus 13 min in closed asides; Advanced: 8 min. The length is what the six ideas with their controls need; proofs, code and the verdict bookkeeping sit in closed asides. Ledger: 365 units, core 319, depth 40 (Advanced), fat 6 (title, header lines, tab list, section menu). Term order: 33 terms, 0 problems.

What the runs showed (all numbers on the page come from `l7/out/` through `l7/make_l7_data.py`):
- magpie-attn2 (2 blocks, attention only, seeds 0 to 4): one previous-token head in block 1 and one induction head in block 2 per seed; removing both takes the second copy of a code from 0.42 to 0.55 nats to 10.27 to 12.41, no random pair past 1.36; untrained control unchanged.
- K-composition: removing the previous-token head from the induction head's key drops its prefix-matching score from 0.77 to 0.82 to 0.08 to 0.35 (counts, paired); query path smaller; value path nothing. Wired model: key path only, by construction and by test.
- magpie (6 blocks, seeds 0 to 2): 3 to 5 induction heads share the job (an OR); single-head and single-path tests show little.
- Window (10% to 90% of the induction head's final prefix score): magpie-attn2 starts at steps 970 to 2,240 and ends at 2,269 to 3,850; magpie 610 to 613 and 1,111 to 1,228. Copying score rises first. No bump in the whole training loss; a bump in the code documents' loss (counts in magpie).
- In-context learning score (200th minus 20th token, TinyStories validation): mostly present before the window in magpie-attn2 (82 to 94% at its start), partly carried by the induction head doing natural-text induction early. Pythia 70M/160M/410M: heads and the score both change between steps 512 and 1,000.
- Pythia-70M's dip in the world's smoke test is mostly the missing <|endoftext|> separator (2.95 without, 9.19 with, step 33,000), but copying does weaken late in 70M and 160M (Advanced A6).

### After the expert review (2027-01-02, ~/kb_data/interp/review_work/l7/expert_v1.md)
Six errors fixed (A6; magpie's order in section 5; the largest random set; "the highest" previous-token head with its margins; the ICL aside's token 0; 16 to 32%) and every doubtful point: the held-out recheck is quoted (now the page's own `l7/l7_heldout.py` (the held-out check) and `l7/l7_pythia_sep.py` (the Pythia separator check), outputs `l7/out/heldout.json`, `l7/out/pythia_sep.json`); magpie's window rests on two checkpoints; "short" against Olsson's share; the wren link; the untested explanation dropped; Olsson's "K-composition (and to a lesser extent Q-composition)"; "cannot tell" for the key-path loss in the main line; the wired model's copying score (first of 20, no LayerNorm) and its path test on both block-2 heads. `l7_condense.py` now keeps 6 decimals. The world README's Pythia smoke-test and magpie ICL lines were corrected.

## Files
- `build.sh`: data, then parts, then numbers (`@@key@@` from `l7/out/prose.json`) and the reading line. Fails on a key with no number.
- `parts/`: `01_head`, `02_split`, `10_header`, `20_read_a` (styles, section menu) to `20_read_i` (verdict table and Summary for later), `20_read_z`, `30_tab_adv_a` (Advanced), `39_tab_more` (Further reading), `21_js_rd_common.js`, `22_js_it7_data.js` (written), `24_js_it7_figs.js` (figures), `99_js_tabs.js`.
- `l7/l7lib.py`: loading checkpoints, prompts, scores, ablations, path tests, the in-context learning score. Blocks and heads are counted from 0 in code, from 1 on the page (`hname`).
- Runs (world venv, raw outputs in `~/kb_data/interp/l7/`): `l7_ckpts.py`, `l7_final.py`, `l7_time.py`, `l7_natural.py`, `l7_wired.py`, `l7_pythia.py`, `l7_pythia_check.py`; `l7_condense.py` and `l7_example.py` write `l7/out/`.
- `lesson_plan.md`, `terms.json` (term order), `ledger.json`, `viz_ideas.md`.

### After the first cold read (2027-01-02, fixlist_v2.md)
Sections 5 and 6 rebuilt around one table per section (one column per model: magpie-attn2, magpie, Pythia), with the window's length as a share of training and how 10% and 90% are counted; the natural-text induction measure defined; a paragraph on which model each section uses and a closing answer for magpie itself; previous-token head defined by its share; 8 runs spelled out; section 4's test and accuracy reworded; the opening's copying head and three scores; the whole-loss slope verdict split by model. "What we can claim" moved into a closed aside to keep the main line at 30 min.

### After the second cold read (2027-01-02, fixlist_v3.md)
Section 5 leads with a three-row window table (start, end, length as share and tokens); the other rows, with units, moved to a closed aside. Section 6: whether the induction head carries the in-context learning score is now "cannot tell" (new verdict row against the median random pair). Section 4 says why the key-path loss is cannot tell and why the prefix score decides. Section 3: removing the runner-up previous-token head (from the existing single-head ablations) is reported. Minor: token indexing, quoting, the QK clause.

### Final polish (2027-01-02, fixlist_v4.md)
Section 6 opens with its plain answer; the step-500 numbers moved to a closed aside without a verdict (a step-500 control removing every other head did not finish within the 25-minute CPU budget and was dropped). Section 3 names the prompt set of every number. Wording fixes in sections 2, 4, 5 and the summary; the verdict aside says "spread".

## 2027-01-02, expert review v3

Five sentence fixes: magpie's block-1 previous-token heads are called strong (the feeding is shown for magpie-attn2 only); section 5's seed 0 parenthesis gives the start and the end (key a2s0_prev_end added); section 6's change across the window is "cannot tell"; summary row 5 says code loss falls faster clearly in magpie, cannot tell in magpie-attn2; removing every magpie induction head is "cannot tell". Two verdict rows added in make_l7_data.py: magpie-attn2 copying against prefix matching at step 500 (differences 0.146 / 0.090 / 0.112 / 0.207 / 0.199, spread 0.117: cannot tell, so "copying comes first" became "seems to", in section 5, its recap and the summary table), and magpie's ICL with every head over 0.3 removed against nothing removed (0.190 / 0.146 / 0.080, spread 0.110: cannot tell). Trimmed section 6 to stay at 30 min; ledger unit 249 marked fat, keys of 216, 234, 261, 301 updated. Checks: term_order 0, ledger 0, checkpage fail=0, verify_layout 0, cut_tables ok.
