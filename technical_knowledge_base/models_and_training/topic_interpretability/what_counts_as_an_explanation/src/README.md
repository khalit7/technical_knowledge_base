# Lesson 1: What counts as an explanation: when is a story about a model true?

Kind: a lesson (interpretability course, lesson 1; teaching-contract.md). Page prefix `it1`, storage key `it1-tab`.
Built 2027-01-01 by agent it-l1 (new page, no older page to migrate).

## Build
`bash src/build.sh`: runs `l1/make_l1_data.py` (every number in the text, `@@key@@`, from `l1/out/prose.json`; the figures' data
`parts/22_js_it1_data.js`), assembles the parts, fills the reading time. The build fails on a number with no recorded value.

## Runs (all CPU, world venv `$IT_WORLD/venv`, nice 15, at most 8 threads)
| Script | What | Output |
|---|---|---|
| `l1/wired_checks.py` | each method on the wired model (`src/world/wired.py`, read only) against 3 random-weight copies: behaviour off its distribution, probes (previous token, current token in the decoy's numbers), zero and mean ablation of every head and pair, attention against ablation, input-gradient saliency | `l1/out/wired_checks.json` (22 s) |
| `l1/magpie_checks.py` | magpie seeds 0 to 2, last checkpoint (step 7,539) and step 0: indirect-object behaviour on 4 conditions x 1,000 prompts; S-identity probe after each block (2,000 / 1,000 prompts) with untrained and shuffled-label controls; mean ablation of all 36 heads on 600 prompts, candidate head = most attention to the indirect object, 20 random heads; Spearman of attention against drop; input-gradient saliency on 300 prompts, trained against untrained. `--test` runs it on random-initialised models (code check) | `l1/out/magpie_checks.json` (about 4 min) |
| `l1/untrained_attention.py` | how evenly untrained magpie attends from the last word; weight on the repeated name against the indirect object | `l1/out/untrained_attention.json` |
| `l1/open_prompt.py` | the opening prompt on every seed, trained and untrained | `l1/out/open_prompt.json` |
`l1/review_checks.py` (review round 1; one card, DEVICE=cuda, 2 min; CPU gives the same numbers slowly): heads on 4 draws of 600 prompts (seeds 7, 9, 10, 11) with permutation p-values and Pearson; a second behaviour draw; verbatim overlap with the training documents; the frame groups mean ablation averages over. Writes `l1/out/review_checks.json`. `wired_checks.py` also gained: zeroing the token band, the random models' previous-token probe at early and late positions, saliency at every query of the second copy; its one-to-one label control was removed.
Prompts use the world's own frames and names (`src/world/magpie/gen_corpus.py`); the script asserts its name split equals the corpus record.

## Reading time and why
Reading 33 min (main line), plus 4 min in closed asides; Advanced 5 min (after review round 3; the code walk-through moved into a closed aside). Six core ideas, each with its test run on magpie and its control; the wired model's section is the one results table. Length is what six claims-plus-controls need: each section is the claim, the measurement, the control, the verdict.

## Ledger
326 units: core 280, depth 42 (Advanced), fat 4 (duplicate title, reading-time line, parent line, tab list). `ledger.py check`: 0 problems.

## Checks (2027-01-01)
checkpage fail=0 (clipped 0, emdash 0, errbox 1, buddy 1); cut_tables at 1280 and 1400 ok; verify_layout problems 0; term_order 0 problems (31 terms); figure cards screenshotted light 1400 and dark 390, the three seed buttons clicked, no NaN or undefined (`~/kb_data/interp/l1/scripts/figshots.mjs`). Privacy grep clean.

## Review
Round 1 (2027-01-01): two cold reads and an expert review; all 23 fix-list items applied. Seed 0's head ranking is reported as cannot tell (3.2 and 2.2 each first in some draw); attention against drop is cannot tell (p 0.64 to 0.92), with the most-attending head 1st to 3rd by drop in every seed and draw. Checks rerun: checkpage fail=0, cut_tables ok, verify_layout 0, term_order 0, ledger 0 (336 units), privacy clean, figure screenshots clean.
Round 2 (2027-01-01): two cold reads; 12 items applied. Section 6 restructured (one sequence walked through the wired model; distinct first-copy tokens from wired.batch; bands 109 of 130, last 21 spare; two tables, right and misleading). Section 3 per-seed table over 4 draws; ladder levels; probe verdict by the stated rule. Checks rerun, all pass; ledger 344 units.
Round 3: 7 items applied (one 3-spreads rule with gap and spread shown at each verdict; probe verdict reworded; seed 0 per-draw drops; section 6 control wording). untrained_attention.py now records prompt lengths (14 to 20, mean 16). Checks rerun, all pass; ledger 349 units.
Round 7: simplified; the rule once in the opening (two groups, fixed number, paired, at the edge); verdict numbers only in the closed aside. Paired verdicts include the reviewer's 5th draw (`l1/out/reviewer_draw.json`). Blocks and heads now counted from 1 on the page (the scripts and JSON count from 0, TransformerLens style; make_l1_magpie.py relabels on the way out).

## Sources read at source
Jacovi and Goldberg 2004.03685 (section 2, definitions), Wiegreffe and Pinter 1908.04626 (abstract, section 3 on the MLP diagnostic), Jain and Wallace 1902.10186, Adebayo et al. 1810.03292, Wang et al. 2211.00593 (abstract, introduction), Geiger et al. 2303.02536 (introduction), Tracr 2301.05062 and InterpBench 2407.14494 (abstracts), Marr (Wikipedia article, the book not opened).
