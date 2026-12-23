# Arenas: from pairwise votes to ratings (lesson 8 of the evaluation course): source

`bash build.sh` writes `../index.html` from `parts/` (HTML parts in byte order, then every `*.js` in its own `<script>`, `99_js_tabs.js` last; `{{text|url}}` link shorthand as in the sibling pages; reading times from `reading_time.json`).

## Parts
- `01_head.html`, `02_split.html`, `05z_errbox.js.html`, `21_js_rd_common.js`, `99_js_tabs.js` (storage key `arenas-tab`): copied from lesson 1 (`eval_statistics/src/parts`), title changed.
- `10_header.html`: title, subtitle with the reading times, tabs Reading, Advanced, Further reading.
- `20_read_a.html` to `20_read_j.html`, `20_read_z.html`: the Reading tab (opening, sections 1 to 8, closing and summary).
- `22_js_l8_data.js` (`window.ARL`, written by `lesson8/make_data.py`), `23_js_l8.js` (the nine figures, three of them steppers), `24_js_l8_adv.js` (the Advanced tab's two tables).
- `30_tab_adv_a.html`, `30_tab_adv_b.html`: the Advanced tab. `39_tab_more.html`: Further reading.

## Data (src/lesson8/)
- `prepare.py`: the eight players' 800 answers (robin-base, robin-sft, robin-dpo, robin-grpo, their seed twins and no-brake) from the LLM training course's saved samples, graded by the world's word rule; written outside the repository.
- `claude_judge.py`: the 320-battle schedule (seeded, uneven on purpose) and Claude's verdicts through `claude -p` with lesson 6's prompt imported unchanged; `judge_cache.jsonl` holds the 220 new verdicts keyed by a hash of model and prompt (100 more read from lesson 6's cache).
- `bt.py` (Bradley-Terry by Newton's method, Zermelo's iteration, online Elo), `analyse.py` (every number, `out/lesson8.json`), `bt_torch.py` (the page's PyTorch block, `out/bt_torch.json`), `make_data.py`, `check_numbers.py` (88 numbers on the page against the JSON).
- MT-Bench's human judgments (`lmsys/mt_bench_human_judgments`, CC BY 4.0) are read by `analyse.py` from the download folder.

## Checks
- `check_page.mjs <shots dir>`: every figure drawn, the three steppers autoplay once in view, step to the end with one list item per step, stay still under reduced motion; no errors, NaN or sideways scroll at 1400 light, 920 light, 390 dark; splits two columns at 1400.
- `terms.json` with `html_utils/term_order.py` (34 terms, 0 problems); `ledger.json` with `html_utils/ledger.py check`; `sh html_utils/checkpage.sh <folder>`.

## Rebuilt as lesson 8 (2026-12-16 course)
New page, built 2026-12-23. What was built: a lesson in eight sections on one running world (robin's checkpoints as players, Claude and the word rule as voters): the win rate and its dependence on the schedule; Bradley-Terry by hand on three players; the same model as a logistic regression with a PyTorch fit (and one clause on the reward-model loss); online Elo and order dependence; bootstrap intervals on ratings and ranks, with redrawing requests against votes; ties (half, dropped, Davidson in Advanced); style control with a length covariate; best-of-N private testing as a selection effect, measured on robin-dpo's votes, with the Leaderboard Illusion dispute and the arena's reply; then a closing on two voters giving two leaderboards, a summary and "Reading a leaderboard rating".

Reading time 32 min, plus 7 in closed asides (after the final polish); Advanced 9 min. The length follows from eight core ideas each worked by hand before the general fit; the arena page (Benchmarks) keeps the public leaderboard history, so nothing here repeats it.

Ledger: 424 units, 337 core, 82 depth (bookkeeping sentences naming scripts, and the Advanced and Further reading tabs), 5 fat (round 1, each said elsewhere), check 0 problems.

Advanced: the likelihood, Zermelo's iteration as minorise-maximise, separation and the anchor; the sandwich; Elo as stochastic gradient ascent with K = 4, 16, 32, 64; the word rule's full board with both bootstraps; MT-Bench's people against GPT-4 as voters; Davidson's tie model; style control and best-of-N in detail (with the arena-scale simulation); reproduction.

## Round 1 of reviews (2026-12-23)
Cold read, checker and expert check (text_v1). Applied, each verified against `lesson8/out/lesson8.json` first:
- Errors: Claude's refits are over the 165 requests its battles used (spread over requests stated); robin-base's lower bound is unbounded (12.0% of refits draw neither of its two ties; the -1,535 is set by bt.py's ridge, now named in sections 3 and 5 and in Advanced); the fit check's largest misses (robin-grpo over no-brake 1.000 against 0.929 first); MT-Bench's GPT-4 ties are 220 own ties and 380 order flips; style control moves dpo-seed1 and grpo-seed1 above their originals, sft-seed1 stays 18.9 below; Zermelo's convergence condition is Ford's (Hunter 2004, Assumption 1).
- Clarity: the predicted-wins formula with robin-dpo's and robin-sft's round 2 worked; the rating formula as 10^((R_j - R_i) / 400) everywhere; the 1500 anchor explained; the rank-range rule; the word rule's arena described in full in the opening (eight players, how a pass/fail rule votes, 22,400 votes); the schedule chosen to show the trap; why one random order is defensible (157 against 161); Elo's anchor (mean 1500) and non-convergence; the code block's imports and idx line, LBFGS against Adam; notation flags for z, K and sigma ("sd" in the summary); "trained to win the word rule"; request 0's two battles labelled; lesson 4's contamination and AlpacaEval's length-controlled win rate in a clause; 0.066 = 0.566 - 0.5; section 8's verdict in numbers (+14.2 at the reply's setting against its +11; robin's +36.7 is larger because of 280 votes a copy), what the dispute covers beyond size, +36.7 against +36.8, and the response's 8.8% labelled; lesson 7 linked (relative link until it has a Notion id).
- Not applied: the checker's "differ by up to 35 points" (the page already says those ten ratings are the first random split).
- To hold the main line at 32 min, figure captions no longer repeat numbers the text gives, and a few repeated sentences were cut (ledger: 5 units marked fat, each said elsewhere). `analyse.py` gained `base_no_tie_share` and the requests' spread; `check_numbers.py` now checks 99 numbers.

## Round 2 of reviews (2026-12-23)
Cold read, checker and expert check (text_v2; the expert found no errors). Applied, each verified first:
- Closing: the battles the top two need, led with lesson 1's 80% power rule (2.80 standard errors): about 442 with the printed numbers (445 unrounded); 217 stated as the count where the interval only just excludes one half, an even chance. `analyse.py` gained `claude_top2_votes_power80`.
- Section 5: why two ratings move together (both measured from the anchor), robin-grpo's own interval in the text, the overlap-versus-gap rule kept in the main line.
- Section 7: "only two pairs swap places"; which ratings barely move (robin-base, on two ties, drops 459.2 to 365.9); the word rule's gamma as 51.4% against 50% and 9.6 rating points.
- Section 8: the uneven-sampling row says what each figure is; the aside derives 6.3 points at 3,000 votes, says why scaling robin's 24.1 gives 7.4 (clustered, tie-heavy votes), and why the fresh-vote spread 5.6 is below 7.6 (the truth shares half its votes with the fresh ones: 7.6 / sqrt 2 = 5.4).
- Section 4: Elo's gaps (most smaller than the fit's, robin-grpo's larger), in a new aside. Opener: answer k against answer k. Position bias, both orders, the judge prompt and AlpacaEval glossed at first use with links. Section 3: the fit table is static HTML; "category" and the Interviews and design box glossed. Section 1: equal meetings rank fairly, stated as its own sentence.
- Not applied as worded: "40.9% of battles" (the reply gives no denominator; the row says "in Arena's official stats (published 2025/4/27)", as the expert advised).
- Length: the main line holds at 32 min (7,461 words), asides now 4 min; the one-order defence, LBFGS and Elo's gaps moved to closed asides, and a few repeated clauses were cut. The fit-check table JS was removed (static rows). check_numbers.py: 106 checks.

## Round 3 of reviews (2026-12-23)
Cold read, checker and expert check (text_v3; the expert found no errors). Applied, each verified first:
- Section 5 opens with the two boards named: Claude's board (section 3) and the word rule's board, all eight point ratings with the anchor; later word-rule numbers name their board. Every player's interval is a gap from robin-sft, and a gap between two others gets its own interval; the 2.4-times figure is on the word rule's board (robin-dpo minus robin-sft, 193.7).
- Section 3: the 46-point gap measured rather than asserted. `analyse.py` (`claude_bt_without`) refits without one pair's battles: without robin-sft's 60 wins over robin-base robin-dpo moves 1.3 points; without robin-sft's 40 battles against no-brake the three return to section 2's 1503.9 and 1425.4, which also explains robin-grpo's rise. The reward-model box (with a clause on DPO's loss) and the MT-Bench box moved to closed asides.
- Section 8: the uneven-sampling row says what 29.7%, 8.8% and 40.9% are and that the two sides do not measure the same thing (the reply's wording checked again on arena.ai, 2026-12-23); the aside adds the expert's third reason (uneven opponents, p(1 - p) below 0.25).
- Smaller: "unrounded share and z" (445); the 84% is Claude's battles; Story A is robin-sft's; why totals match while pairs do not; K as the learning rate and why 32; section 7's three free ratings, the + 1 in z, one standard deviation of z in words (ratios 2.3 and 1.85, `z_sd_ratio`), the rule's positive gamma as the rule working as designed; ties "here"; the released-model question tied to section 8.
- Rejected: none.
- Length: seed twins, the length-by-third pass rates, the reward-model and MT-Bench boxes moved to closed asides; the main line holds at 32 min (7,467 words), asides 5 min. check_numbers.py: 112 checks.

## Round 4 of reviews (2026-12-23)
Cold read, checker and expert check (text_v4). Applied, each verified first:
- Error: the garbled DPO sentence in section 3's "In an LLM" aside (a sed replacement had expanded "&" into the matched text) is replaced by the expert's sentence with beta log(pi(y|x) / pi_ref(y|x)); the built page was grepped clean.
- Section 3: the two causes separated (robin-base wins move robin-dpo 1.3 points; no-brake's battles widen the gap from 4 to 46), the anchor mechanism stated (robin-sft pinned, so its losses to no-brake lift everyone else relative to it, robin-grpo included), "only the top two swap", and no-brake and robin-base dropping off the scale in the second refit.
- Section 2: maximum likelihood named in the definition; why only ratios matter; robin-grpo's round-2 predicted wins (40.13).
- Section 5: the shared-anchor reason kept explicit, the gap's interval from the within-refit difference, robin-base's sentence split. Section 7: the step from z's standard deviation to the 2.3-to-1 ratio, odds as e^gamma. Section 8: the one-player fit in the main line, Fisher information named in the aside, the paragraph after the table titled as the dispute's takeaway. Opening: the k-th answer introduced. Closing: n = 2.80^2 p(1 - p) / delta^2 shown before the 442. Section 6: [[C]] glossed.
- Not changed: "Interviews and design" already carries its gloss (round 2).
- Length: the two "In your work" boxes of sections 5 and 7 and the z-in-words detail moved to closed asides to hold the main line. check_numbers.py: 116 checks.
- Checks after round 4: main line 7,470 core words (32 min), asides 6 min, Advanced 9 min; checkpage fail=0, clipped 0; check_page 0; verify_layout 3 (the buddy's kb_index fetch under file://); ledger 0; term order 0; check_numbers 116/0.

## Round 5 of reviews (2026-12-23)
Cold read, checker and expert check (text_v5; no errors). Applied, each verified first:
- The anchor once, at the end of section 2: the fit knows only gaps, the pin is bookkeeping, robin-sft's noise sits inside every other interval (so the anchor's interval is zero by construction). Section 3 reworded in those terms; section 5 refers back.
- Section 3's second refit: no-brake and robin-base, with no win or tie against the three, run off to minus infinity (lowering them always makes the votes more probable), as robin-base's lower bound does in section 5.
- Summary row for section 5: the 2.4 times is the word rule's board (section 5's text already said so).
- Section 8: robin's +36.7 and the arena-scale simulation's +14.2 separated, with why (280 against 3,000 votes); "close to +11" replaced by "the same size", the reply's setup not being given. The uneven-sampling cell now says the reply's figures count other things; what each percentage counts is in a new closed aside.
- Opening "balanced" and why k-th against k-th; section 1's 80 and 100 reconciled (80 plus robin-dpo's 20 against no-brake from lesson 6); section 2's "two free numbers" points just below; section 6's 58.9 against 58.8 from rounded ratings; section 7 names robin-base as the fourth rating and why z is a difference over a sum; closing 2.80 = 1.96 + 0.84.
- Coordinator: lesson 7 linked by Notion id with its title, and listed in Further reading (33 min, plus 13); lesson 5's time there is now plus 10.
- Length: robin-base's unbounded lower bound moved to a closed aside; the closing recap, the section 8 takeaway and a few clauses trimmed.
- Checks: main line 7,473 core words (32 min), asides 6 min, Advanced 9 min; checkpage fail=0, clipped 0; check_page 0; verify_layout 3 (buddy fetch under file://); ledger 0; term order 0; check_numbers 116/0.

## Final polish (2026-12-23, after round 6)
- Section 8: the uneven-sampling cell and aside no longer say the reply's 40.9% is not a share of data (the reply gives no denominator); both now say neither figure can be checked against the paper's shares, and give the reply's point (open-weight models left out).
- Section 2 keeps only "the fit knows only gaps; the pin is bookkeeping"; the interval part moved to section 5 in the right order (zero because pinned; the pin moves its noise into the others).
- Section 3's "All 320 votes" is a three-step refit list from analyse.py's new claude_steps: the three alone (1503.9, 1425.4), plus no-brake's 80 battles (1546.4, 1470.1), plus robin-base's 120 (robin-dpo moves 0.3 points). The coordinator's "1.3 points" belonged to a different refit (all but robin-sft against robin-base), so the step list uses 0.3. The minus-infinity remark is a closed aside.
- Section 8: the reply's "50 tests and 3000 votes" does not say per variant or in total (checked on the reply, 2026-12-23); the page says we read it as per variant; the +11's other assumptions are not given. A pointer to the expected-maximum aside with its reason.
- Section 7 names the three ratings plainly; the closing says 217 battles give a 50% chance of detecting the gap (power).
- Further reading: lesson 6 is plus 8 in closed asides; every quoted time checked against its target's header.
- Checks: main line 7,473 audited core words before and 7,472 after (32 min); asides 7 min (the new aside and the moved anchor-interval detail), Advanced 9 min; checkpage fail=0, clipped 0; check_page 0; verify_layout 3 (buddy fetch under file://); ledger 0; term order 0; check_numbers 118/0.
