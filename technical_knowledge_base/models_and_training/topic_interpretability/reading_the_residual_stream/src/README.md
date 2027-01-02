# Lesson 4: Reading the residual stream: what is the model's guess after each block?

Kind: a lesson (interpretability course, lesson 4; teaching-contract.md). Page prefix `it4`, storage key `it4-tab`.
Built 2027-01-01 to 2027-01-02 by agent it-l4 (new page, no older page to migrate).

## Build
`bash src/build.sh`: runs `l4/make_l4_data.py` (every number in the text, `@@key@@`, from `l4/out/prose.json`; the figures' data
`parts/22_js_it4_data.js`; the verdict table), assembles the parts, fills the reading time. The build fails on a number with no
recorded value, and `make_l4_data.py` stops if a verdict the page states in words changes on a rerun.

## Runs (world venv; CPU at nice 15, at most 8 threads, unless marked GPU; large files in the data folder `interp/l4/`)
| Script | What | Output |
|---|---|---|
| `l4/extract.py` | the 7 readings at the last token of 600 town prompts, 600 two-hop questions and 500 TinyStories passages, from the world's saved activations | `read_s<k>_<step>.npz` (data folder) |
| `l4/train_tuned.py <seed> <step>` (GPU, card 0) | tuned lens: 6 translators, Adam 1e-3 cosine, wd 1e-3, clip 1, 1,500 steps x 32 x 256 tokens; seeds 0 to 2, steps 7,539 and 0 | `tuned_s*.pt`, `l4/out/train_tuned_s*.json` |
| `l4/lens_eval.py logit|tuned <seed> <step>` | KL, agreement, loss, bias, over-rated tokens on text; ranks per reading on world prompts (countries among 8; towns among the 8 unique-first-piece towns; control town) | `l4/out/eval_*.json` |
| `l4/town_output.py <seed> <step>` | whole names, teacher-forced, at the output: 48 towns and 8 countries after the two-hop question and the town prompt | `l4/out/town_output_*.json` (about 10 min each) |
| `l4/const_lens.py`, `l4/example.py`, `l4/topslot.py`, `l4/stream_size.py`, `l4/answer_mix.py`, `l4/slot_and_hop2.py` | constant lens; answers unrelated to the person (the two-hop control); the opening person and the KL worked position (chosen by fixed rules); top token at the answer slot; stream sizes | `l4/out/*.json` |
| `l4/probe_town.py <seed> <step> [town|country]` | logistic probes, person-split folds, control task (Advanced A5) | `l4/out/probe_*.json` |
| `l4/lens_open.py pythia|guest` (GPU) | Pythia-160M and Qwen2.5-0.5B-Instruct, pinned revisions, FineWeb text: both lenses, and the guest's 39 facts | `l4/out/open_*.json` |

## Reading time and why
Reading 30 min (main line), plus 6 min in closed asides; Advanced 8 min (after round 2). Five core ideas (logit lens, KL to the final output, lens bias,
tuned lens, a blank reading) plus the unnumbered "Two hops, block by block" section that answers the opening puzzle. At the top of the
range because each of the five needs its measurement and control on magpie, and the two-hop section needs its two scoring methods.

## What moved to Advanced
Per-seed tables (A1); training settings and the paper's, Pythia and guest tables (A2); published results (A3); the lens's origin (A4);
the probes (A5); rerun order (A6). The verdict arithmetic is in the closed aside "The numbers behind each verdict" in the summary.

## Ledger
349 units: core 296, depth 43, fat 10 (duplicate title, reading-time line, tab list; after the expert review, a step-through instruction and two filler sentences of the recaps; round 2: two connective sentences, one recap question, and the two-group wording of the rule, replaced by the paired form). `ledger.py check`: 0 problems.

## Checks (2027-01-02)
checkpage fail=0 (clipped 0, emdash 0, errbox 1, buddy 1); cut_tables at 1280 and 1400 ok; verify_layout problems 0; term_order 0
problems (26 terms); figure cards screenshotted light 1400 and dark 390 (stepper last step, lens toggle), no script errors, no NaN.
Privacy grep clean.

## Review
Expert review v1 (2027-01-02): every number and verdict reproduced from fresh runs; all 5 errors and every doubtful point applied
(0.6% generated tokens; seed 2's answer-slot tokens; "too close to call" kept as such, never "none"; the untrained control named as a lens
trained the same way; probe and magpie compared on the same people by rung; town also against untrained magpie; lesson 2's erasure
quoted as it now stands, the probe-lens gap fitting both reasons; section 1 prints the code that ran). Checks rerun: checkpage fail=0,
cut_tables ok, verify_layout 0, term_order 0, ledger 0, privacy clean, figure shots clean.
Round 2 (2027-01-02, fix list v2): trained against untrained magpie recomputed in the paired form (by seed). Changed verdicts: the two-hop
country at the output (first piece, whole name, and magpie's answer over 300) now clearly above untrained; the town's first piece at the
output now clearly above untrained; the logit lens after block 1 clearly below untrained for the two-hop country. New control
(`answer_mix.py`): answers unrelated to the person, too close to call. A measures table opens "Two hops"; the TinyStories clause;
the control-town test explained (now a closed aside); 63,500 explained; 4-decimal worked table; bits beside nats; batch positions;
lesson 2's probe row in the verdict table. All checks rerun and pass.
Round 3 (2027-01-02, fix list v3): "Two hops" restructured (answer first, verdict grid built from the verdicts by `make_l4_data.py`,
each measure introduced where used, the measures table in a closed aside); new run `l4/slot_and_hop2.py` (CPU): the second fact alone
(town to country, whole names: 1.00 in every seed, untrained 0.10 to 0.13) and the lens's lean at the answer slot (bias 2.37 to 4.11 nats
after block 1). The verdict rule stated in plain words where first used; lens-text share reconciled; section 5's two reasons with their
tests; code and glossary moved to closed asides to keep the main line at 30 min. Fixed-number and paired tests now round before comparing
(one tie at the chance line, the logit lens's town piece after block 4, became "too close to call").

Round 4 (2027-01-02, cold read v4a, fix list v4): "Two hops" split into "The town (the first hop)" then "The country (the second hop)",
the grid moved to the end as the recap; the shuffled-answers control explained by seed agreement, not size; section 5's reasons
rewritten by what each predicts. New runs: `l4/reason1.py` (section 5's reason-1 test: the tuned lens fitted further at the answer
slot, five folds held out by person, trained and untrained magpie, 3 seeds; run on card 0 under lock bench, then again with
FOLD_SEED=1 as the edge check) and `l4/rerun_edge.py` (the narrow two-hop verdicts on a fresh draw: the same people in three other
training templates of the country fact, CPU). Results: the slot-fitted lens reads the known country after block 4 (0.36 to 0.47
against 0.12 to 0.13 untrained, clear; clearly above the general tuned lens), not after block 3; on the two-hop half nothing before
the output (after block 4 at the edge). The fresh draw puts four narrow passes under, so they are "at the edge", cannot tell: the
two-hop country at the output against untrained magpie (first piece, whole name, and all 300 people) and the logit lens after block 1.
Lesson 2's erasure quoted as it now stands (blocks 1 to 5 cannot tell for every eraser; after block 6 all count, nearly by
construction). make_l4_data.py marks edge verdicts and stops the build if a stated verdict changes.
Reading 30 min (7,010 words), closed asides 15, Advanced 9. Checks: term_order 0, ledger 356 units (core 301, depth 44, fat 11)
0 problems, privacy clean, checkpage fail=0, verify_layout 0, cut_tables ok at 1280 and 1400, figure shots: 7 cards, no errors.
Expert v3 fixes (2027-01-02): two-hop untrained range over readings 0 to 5 (0.09 to 0.16); block 5 of the slot-fitted lens on the
two-hop half marked at the edge (fails the first split, passes the fresh one); "only just"/"narrowly" replaced by "passes, but fails
on a fresh draw" (other training wordings, not a resample; one exact tie fails); lesson 2 quoted as "no eraser clearly lowers the
answer before block 6". Reading 30, closed 15, Advanced 9; all checks rerun clean.
Round 5 polish (2027-01-02, fix list v5): `l4/reason1.py` now also scores the two-hop TOWN (own town's piece first among the 8
unique-piece towns, 40 people, held out, trained against untrained, 3 seeds, both fold splits; card 0 under bench): too close to
call at every reading (after block 5: 0.28 to 0.53 against 0.08 to 0.20, gains spread). `l4/slot_bias_tuned.py`: the tuned lens's
bias at the answer slot (1.31 to 2.50 nats after block 1, 0.09 to 0.37 after block 5). Two hops leads with what was learned; the
edge mechanics moved to the numbers aside; a first-split failure is labelled "fails on the first draw". Reading 30 (6,975 words),
closed 15, Advanced 9; term_order 0, ledger 361 units 0 problems, privacy clean, checkpage fail=0, verify_layout 0, cut_tables ok,
figure shots clean.
