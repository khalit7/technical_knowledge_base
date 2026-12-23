# Designing an eval: choosing methods, read last: how the page is built

Kind: **a reference** (teaching contract, "Two kinds of page"): the synthesis page of the evaluation course (`page-kinds/topic-root.md`, "The synthesis page"), lesson 13 of the course plan. It opens with the answer, assumes lessons 0 to 12, re-teaches nothing (each method gets a one-clause reminder and an `Ln` badge linking to the lesson that teaches it) and owns the comparisons across lessons, the field-level overview and the Judge atlas moved from the root. Built 2026-12-23.

## Build and checks
```
bash src/build.sh                                   # writes ../index.html ([[Ln]] badges and {{text|url}} links expanded; warns on em-dashes)
python3 src/mk_numbers.py                           # writes src/out/numbers.json and parts/22_js_de_data.js (the figures' data)
python3 src/mk_numbers.py --check                   # every course number on the Reading tab traced to a lesson's src/out file, its page text or a formula (169)
cd src/judges && python3 recompute.py               # the Judge atlas's readings recomputed (223 checks)
node src/judges/check_judges.mjs                    # the atlas's controls (450 actions)
sh html_utils/checkpage.sh <this page>; node html_utils/verify_layout.mjs <this page> <shots>; python3 html_utils/ledger.py check <this page>
```
Browser checks report the AI buddy's `kb_index.json` fetch, which `file://` refuses: environmental. `verify_layout` flags the atlas's chart (`ja-ch-s`) as a visual outside a split: a data tab, inherited unchanged from the root.

## Parts
- `01_head.html`, `02_split.html`, `05z_errbox.js.html`, `21_js_rd_common.js`, `25_js_s3.js`: copied from the root (`../../src/parts`), `<title>` changed. `99_js_tabs.js`: storage key `de-tab`. `build.sh`: the root's, without the world include, with a `[[Ln]]` badge pass (lesson ids in the perl `%L`) and `reading_time.json` for the header.
- `10_header.html`: title, subtitle (reading times), tab bar.
- Reading (`20_read_a` to `_h`, `_z`): the one screen (ladder figure, the eight-decision table); 1 robin side by side (seven small multiples, the table); 2 what moves a score (bar chart, table); 3 the graders (J dot chart, J table, the twelve kinds); 4 which method when (quick table, nine cards; published evidence and limits closed in each); 5 misreadings (table); 6 three designs (plan A open, B and C closed); 7 the course's answer (claims table, the answer, limits); 8 the lessons in order (closed).
- `22_js_de_data.js` (written by `mk_numbers.py`) and `23_js_de_figs.js`: the four Reading figures; the movers' and graders' values are the tables' (checked by `mk_numbers.py`).
- Advanced (`30_tab_adv_0`, `_a` to `_e`, `_z`, `30_js_adv_*`): the root's old overview, unchanged except: a new lead; every "Extends section n" line re-pointed to this page's sections and the lessons; the stale child cards of its section 7 replaced by a pointer to Reading section 8; links to lessons 11 and 12 renamed to their new titles.
- Judge atlas (`33_tab_judges.html`, `33_js_judges_*`), with its generator and checks in `src/judges/` (paths one level deeper; `mk_judges.py` reproduces `33_js_judges_a.js` byte for byte): moved from the root, one line added linking it to Reading section 3 and lessons 6, 7 and 9.
- `39_tab_more.html`: new (the course and its world, the sources the comparisons lean on, neighbouring topics).

## Numbers
No run was made. `mk_numbers.py` maps each number to a JSON path in a lesson's `src/out` (rounded half-up and compared), a lesson page's own text, or a formula (the J values from their counts, 3.2 = 1.96 x 1.64, the slot and parser differences, 370 = (2.8 x 0.2062 / 0.03)^2). Lessons 11 and 12 were in review: their numbers come from their current built pages and `src/out` files (23 December 2026): wren 49 of 63, nDCG@10 +0.043, +1.7 points on 300 claims, RAGTruth 68/70 and 32/70 flagged, 19 faithful and wrong and 20 unfaithful and right; the gate log (0.0075 against 0.800, 92.8%, 66.0%, the judge's 59, 44, 12 and 0 of 100, −15 and −32 points), shadow 1,462, A/B 3,822, monitor 1,004, the 24-point mix drop, week 3's draws.

## Ledger
`src/ledger.json`: 244 units. The root's 214 units of its Advanced tab, Judge atlas and page header, copied with `root_id` and a note (four whose key lived in the root's Further reading now satisfied here or owned by lesson 12). Plus 30 core units for the new Reading. `ledger.py check`: problems 0.

## Length
Reading 29 min core (28.8) plus 25 in closed details; Advanced 18 min plus 1; Judge atlas about 13 (html_utils/audit_pages, 230 words a minute).

## Review round 1 (2026-12-23)
Reference read (refread_v1) and expert read (expert_v1), all 16 items of fix_r1 applied after checking each against the lessons:
- robin-dpo's week-2 result: inconclusive on the judge, sent to a person who shipped it (gate.json log[0]); the gate's tally is 4 fail, 2 to a person (first screen, section 1, card 9, section 7, ladder).
- Section 2: slot rows (robin-grpo first 0.400 and 0.719), Claude's slot not established (about −1.8 to 13.0, computed from lesson 6's 10 flips), the machine within noise, the error-bar rows relabelled (the 3.2 bar covers requests and answers; the 9.5 is a range of one-answer draws, half-width 5.4), lead and figure title.
- Reward model no better than chance (SE about 0.115); arena 445 and 218 battles, the top two met in 20 of 320; card 2 160 of 192; RAGTruth rates "probably" do not carry over; misreadings row 2 and a First met column; the 80 easy MT-Bench comparisons; atlas footer 223.
- Gold slice named as a share with ties as no (0.35), 0.425 with a tie as half; section 7's verdicts no stronger than the lessons (seed and memory bounded, the loss not a grade, DPO leans worse not settled, the Opus judge is the gold slice's procedure, 13.9 not 15).
- Advanced and Judge atlas: "human agreement is the ceiling" and "kappa measures validity" brought in line with lessons 5 to 7 (`mk_judges.py` regenerated; recompute 223 checks).
- New: the open Formulas and rules of thumb table with a "before you believe a difference" checklist; J intervals on the figure (computed from the counts); thresholds, an offline gate and the unanswerable grader in the designs; terms defined at first use (`src/terms.json`, term_order 0 problems).
- Paid for with closed blocks: plan A, the twelve grader kinds, the sources lines of sections 1 and 2. Reading 30 min plus 14 closed. mk_numbers 210 numbers; ledger 251 units (six corrected keys, seven new core units).

## Review round 2 (2026-12-23)

From refread_v2.md and expert_v2.md (fix_r2). All items applied, none rejected.
- Section 1's table has DPO − SFT and GRPO − DPO columns (gap, interval, verdict); the reading paragraph is two sentences; the two word-rule gaps, Bonferroni (defined), the seed twin and the opposite-leaning judges are in a closed aside; a note under the table names the two judges' bars and defines the gate's terms. ROUGE-L stays flat for no-brake.
- Section 2: the noise column is judged against each row's own interval; the answer-draw half-width is 4.9 (about 2.5 per draw on shared requests, lesson 1), not 5.4.
- Section 7: base-to-SFT loss drop "may partly be memory of near-copies"; lesson 12's "reads well" bar (level 3 or 4) named; its judge shares model and rubric with the gold slice, not its procedure, and its only check is lesson 9's 62 of 80 (J 0.692); robin-grpo's gate verdict is fail. Advanced section 3 no longer says "human-labelled".
- Cards: lesson 2's capitalised 0.008 credited; 66% against experts vs lesson 6's leave-one-out 71.2% explained; 2,600 (s 0.546) vs the A/B's 1,911 per arm (s 0.468); Miller's 969 (variance 1/9, unrounded) vs 949; gate s_d 0.211 (about 388) beside lesson 1's 0.206; SciFact defined.
- Formulas table: MDE for a fixed n, sizing a gold slice; the table is now closed (a lookup) to keep the main line at 30 min.
- Designs: each summary line states its gate; design C's margin sized (5.6 points on 400 questions at s_d 0.4); recall@k, multi-passage and reranker depth defined.
- mk_numbers: 234 numbers (round 2 block); ledger 254 units (3 new core, 3 corrected).

## Review round 3 (2026-12-23)

From refread_v3.md and expert_v3.md (fix_r3). One item rejected: "about 388" stays (2.80² × 0.2109² / 0.03² = 387.5, rounded up 388; 387.9 with z unrounded; 389 is not reproduced).
- Lesson 12 moved the reordered margin to 6 points (its MDE 5.4 rounded up): section 1's note and section 2's week 3 draws (now pass, inconclusive, pass, fail) read gate.json through mk_numbers (marg_at, marg_re, mde_at, mde_re, and w3draws, a new S() entry that reads verdict words).
- Section 2: each row is judged against its own interval (chat template 1.8 to 11.0, parser 10.5 to 16.0, Qwen's slot a win rate on 80 pairs, 0.379 to 0.509); robin-dpo's reversed 0.605 named beside robin-grpo's 0.805; l7-robin-both renamed in plain words.
- Dense cells capped: section 7's cells keep their verdict and one or two numbers, with the rest in a new closed aside (#de-cl-more); every card's "On robin" paragraph is capped the same way, with the rest moved to "More on robin" in its closed aside.
- "Before you believe a difference" is an open box at the top level, with a worked line for 500 items (2.6 paired with four answers, 5.1 paired with one, 6.8 unpaired).
- Lesson 0's grader row names its six groups (no-brake at steps 100 and 400; robin-base not graded). Card 9 explains the 0.765. "One number answers the question" is first met in L0. Card 1 now attributes LLaMA-65B's spread to three harnesses. MMLU-Redux and GSM1k are defined.
- Card 2's aside gives the order of work with no labels (dev slice, then gold slice) and says the course sets no minimum J for a gate judge. The formulas table adds label sizing for a target J width (about 276 pairs for ±0.1). pass^4's DPO − SFT cell says lesson 3 tested GRPO − DPO only. Design C's s_d is marked as borrowed.
- mk_numbers: 251 numbers; ledger: 256 units (2 new core).

## Review round 4 (2026-12-23)

From refread_v4.md and expert_v4.md (fix_r4). One item not applied: lesson 8's older pointer to lesson 9 is not on this page (every link here uses the current titles of lessons 9 and 11); it lives in lesson 8 or its summary.
- Section 4: card 2's open answer gives the day-one procedure (20-pair dev slice, a separate gold slice sized by the formulas row, J, correct only above the break-even); the card asides are renamed "Evidence and limits"; the 2.4x too-narrow intervals are attributed to lesson 8's word-rule board.
- Section 1: the reading note says the judge and the arena both have intervals for DPO − SFT and disagree; the 17-point judge margin is sourced as its MDE on the seed twin (SE 5.95 × 2.80), as lesson 12 has it.
- Section 7: GRPO vs DPO names the readers that agree and says lesson 0's pointwise judge does not separate them; the memory row says the 3.8 (−2.0 to 9.5) is lesson 4's leaked robin, a bound, and the answer compares 9.5 with the gain's lower end, 11.0.
- Section 2: Qwen's slot row gives its own paired interval, 41.7 to 67.1, computed from the flips (qslot_lo, qslot_hi).
- Definitions and sources: s 0.546, q_1 and q_0, pass^4's interval, RAGTruth, the 0.765 / 0.800 / 0.818 clause, and lesson sources for the published figures. Section 8's lessons are numbered with badges.
- Designs: agent B's comparator is the current system's rate (the champion agent, or the human team graded on a logged ticket sample); RAG C's gate says it decides "no worse than, within a margin", and that "more right" needs the interval above zero.
- mk_numbers: 257 numbers; ledger: 257 units.

## Review round 5 (2026-12-23)

From refread_v5.md and expert_v5.md (fix_r5). One item changed on checking: the canonical DPO − SFT word-rule gap is +45.6 (654 and 289 of 800, unrounded, as lessons 1 and 3 have it), not +45.7, which comes from the rounded rates; the aside says so.
- Lesson 11 (published): card 8's review caveat deleted; "mostly did not reach the answers" with the +4.3 (+0.5 to +8.0) lead on 188 answerable claims and 1 of 11 fixes, in the misreadings row and design C.
- Draft caveats: one marked sentence each (`data-draft-caveat="l12"`, with an HTML comment), at the end of section 1's "Sources and setups" aside (20_read_b) and after section 7's limits paragraph (20_read_h). Delete both when lesson 12 publishes.
- One number per quantity: 0.818, +45.6, 13.9, 370 on the main line; 0.800, 0.790, 0.765, 0.0075 / 0.008, +45.7, +46.4, 13.8, 371, 388 explained in one aside, "Why some numbers differ" (#de-why, section 1).
- Memory: 10.0 is how much more the leaked robin's ending-test score falls from read to fresh items than its clean twin's (12.5 against 2.5). The gold slice's GRPO − DPO difference is −15 (about −35 to +5, computed here), so it leans the same way without settling it.
- Decision 8 lists the six candidates by week; "week 3's twin" is named as robin-dpo's seed twin; "1 in 20" and the lesson list's "plus" minutes are explained; the small matcher is drawn as a model grader.
- Design C's question is now no worse than, within a margin, with superiority needing the interval above zero. Design B compares against the current agent on the same suite (paired), and against the humans only on the same ticket types graded by the same state diff, unpaired. Card 2 starts with the labellers' own agreement. robin-grpo's fail stands on the judge alone (the ending bar adds about 7.5% false fails).
- mk_numbers: 270 numbers; ledger: 258 units.

## Final polish (2026-12-23, after round 6)

From refread_v6.md and expert_v6.md (fix_final). All items applied; the main line went from 6,665 to 6,617 words (net −48).
- One verdict scale, defined in section 1's "How to read the table" and used for every gap in sections 1 and 7: established at 95%; established after correcting for several tests; leans: interval includes 0; no interval measured. Lesson 12's judge DPO − SFT −15 is "established at 95%, not after correcting for several tests (−32.1 to +2.1)" in the table, section 1's note and section 7. The +45.6 cell names its interval (lesson 12's paired +46.4, 42.0 to 50.7, CPU). The corrected intervals behind "after correcting" (word rule +46.4: lower end 41.1; judge GRPO − DPO −32: upper end −17.2) come from gate.json's SEs × 2.394; they are not printed.
- Design A gates on a pairwise win rate (two close systems, card 3), with the margin below 0.5 and no Rogan-Gladen (it corrects rates, not win rates); card 3 says pairwise covers a candidate against the serving model.
- The memory row is worded as a bound for a robin this size (lesson 4's leaked robin), against robin-grpo's 11.0.
- Card 2's day-one steps and the 500-item worked line are short lists; section 4's table points to card 2.
- Opening map includes section 8; decision 2 pairs 0.008 with 0.800 (CPU); design C names its correctness grader; terms sourced (list grading, pooled +15, 7.5%, lesson 4's MDE, the reward model's 63.7%, the two −15s, no-brake's +21.9, s_d, RAGAS).
- To pay for the additions, "One comparison is only between two" moved into section 1's closed aside.
