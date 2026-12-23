# Build notes: LLM-as-judge

Page prefix `lj`, storage key `lj-tab`. Rebuilt 2026-10-24 to the teaching contract (editing only, no new runs).

## Build and checks
- `sh src/build.sh` writes `../index.html` from `parts/` (the explainer-page template build plus one line that embeds `inputs/mtbench_votes.json` as `window.MTB`).
- `mk_data.py RAW` builds `inputs/mtbench_votes.json` (about 100 KB) from the released MT-Bench files (URLs in its docstring; raw files about 70 MB, kept outside the repo).
- `extract_calm.py` extracts CALM Table 4 from the arXiv HTML into `inputs/calm_table4.tsv`; `22_js_calm.js` was generated from that file.
- `recompute.py` recomputes, independently of the page, every derived number (Table 5 reproduction, protocol readings, win rates and Spearman, every calibration slice and the 200-draw coverage with the same mulberry32 draw) into `recompute.json`.
- `check_stages.mjs` (run from the repo root; 2026-11-09): the four 3D stages play once scrolled into view, stop redrawing off screen, never move under reduced motion, reach their last step with one step-list item per step in every mode, and every number in the step lists equals what the scenes compute (`window.LJS`); the Judge bias lab's one-pair animation plays in view, has one list item per step and stops for good on a list click; splits are two columns at 1400 px only.
- `check_page.mjs` (run from the repo root) clicks every control at 390 dark and 920 light (reduced motion), checks for errors, NaN, undefined, sideways scroll and SVG text under 11 px, checks every Reading figure is drawn, and compares the page's numbers (stepper, hero, kappa figure, order figure, list figure, protocol lab, Table 5, 200 draws) with `recompute.json`: `problems 0`.
- `inputs/source_excerpts.md`: verbatim excerpts of the 2026 papers the page leans on (Lee et al., RoPoLL, Norman et al.) and others.
- `ledger.json`: the knowledge ledger (`python3 html_utils/ledger.py check`: problems 0).

## Parts
| Tab | Parts |
|---|---|
| Reading `t-read` | `02_split.html` (skill template, the split layout), `20_read_a` (styles, nav, core sentence, hero, you need, new terms, in one screen, modes, prompt), `20_read_b` (biases, CALM grid, exploits), `20_read_c` (calibration: gold slice, kappa, the gold-slice stage's controls and step lists, formula, slice-size lab, reliability against validity), `20_read_d` (juries, judge models, meta-evaluations, list vs item), `20_read_e` (checklist, depth); JS `21_js_rd_common.js` (skill template), `21_js_rd_lj.js` (`RD.onTab`, `RD.onResizeTab`, `window.LJ` computations), `22_js_calm.js`, `23_js_rd_cal.js` (slice-size lab), `24_js_rd_figs.js` (seven static figures), `25_js_s3.js` (skill template, renderer v2), scenes `26_js_sc_modes.js`, `27_js_sc_order.js`, `28_js_sc_gold.js`, `29_js_sc_jury.js` |
| Protocol lab `t-proto` | `31_tab_proto.html`, `31_js_proto.js` |
| Judge bias lab `t-bias` | `32_tab_bias.html`, `32_js_bias_a.js`, `32_js_bias_b.js`, `32_js_bias_data.js` (written by `bias/mk_data.py`; `bias/recompute.py` and `bias/check.mjs` check it). Moved here from the topic root on 2026-10-24 at the topic close, intact except that it no longer starts playing on scroll |
| Further reading `t-more` | `39_tab_more.html` |

## The 2026-10-24 rebuild: what changed and why
- **Top**: the core idea in one sentence, a hero figure (the judge as an instrument: biases leak in, a gold slice corrects what comes out, on GPT-3.5-turbo's real numbers), "You need", new terms; the old lead paragraph and reading-time note were fat.
- **Every core idea has its visual inline** (audit: visuals inline 0 before, 11 after): four-mode diagram, prompt anatomy, one order against both (kappa and tie rate, the price of the position fix), CALM grid (kept), null model against the best real model, kappa worked on the real 3x3 matrix, the gold-slice stepper (kept), reliability against validity, jury mean against median (illustrative, labelled), JudgeBench by judge family, win-rate dumbbell for list against instance level.
- **Calibration lab tab moved into Reading** beside the stepper it extends (it explains one mechanism); the Protocol lab stays a tab because the modes, biases, kappa and list sections all use it.
- **Depth into closed blocks**: corrections to the old page, Critique Shadowing step by step (human_evaluation_and_annotation links here for it and does not carry it), the six CALM-measured bias rows, null-model table and the Cohere claim, RoPoLL's experiments, the fine-tuned-judge and meta-evaluation tables, GenRM and agent-as-judge evidence, the answer to the slice-size prediction.
- **Common mistakes** removed: each restated a core section (fat in the ledger); the one that taught something new (non-tie agreement across protocols, 89.2% against 86.9%) moved into Modes.
- **Correction**: the one-order kappas are 0.284 and 0.256 (exact: 0.28445, 0.25650); the old page's 0.285 and 0.257 were rounded twice. Said on the page.
- **No autoplay**: `21_js_rd_common.js` is the skill template; the stepper no longer starts on a mode switch (checked: slider stays at step 0 after 3.5 s on screen and after a mode switch).
- `build.sh` replaced by the template (the old one held a literal em-dash in its check line).

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 wpm, `audit_pages.mjs`) | 29.3 min (6,742 words) | 24.5 min (5,641 words) |
| Reading, closed details | 1.2 min | 7.0 min |
| Protocol lab | 3.4 min | 3.4 min |
| Calibration lab | 1.8 min | (moved into Reading) |
| Further reading | 3.4 min | 3.4 min |
| Visuals drawn in Reading | 0 | 11 |

Why about 25 minutes is right: the page owns the whole judge lifecycle (design, prompt, eleven biases with measured sizes, exploits, kappa, the pass-rate correction and when it saves labels, reliability against validity, juries, four judge families, meta-evaluations, list against instance level); 261 of 311 non-fat units are core, and about a fifth of the core words are figure captions and the moved slice-size lab's controls. Per-item tables, the CALM row detail, provenance and corrections are closed (7 minutes).

## Knowledge ledger
345 units: core 261, depth 50, fat 34 (each fat unit carries a `note`). 335 were drafted from the old page by `ledger.py init` (344 sentences, 9 sentence fragments merged into their units); 10 were added by hand for the new figures and the Table 5 reproduction box (`note` says so). No unit is `owned:` elsewhere: kappa for judges, Critique Shadowing and the correction live here.

## Topic close (2026-10-24)
- Received the root's Judge bias lab as tab `t-bias` (with `src/bias/`); links that pointed at the root's lab now point at this tab.
- Added a closed block under "The bias catalogue": Zheng et al. Table 2 per judge (GPT-4 65.0%, GPT-3.5 46.2%, Claude-v1 23.8% consistent) and the pointwise 60% against pairwise 66% from Table 5, carried from the root's retired grading-mode animation. Closed details stay at 7 minutes (1,723 words).
- Further reading: root card (15 min, Judge atlas only), sibling times, Guardrails moved to related pages.

## 2026-11-09: split layout and four 3D stages (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html` (added to `build.sh` after `01_head.html`), `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` (key `lj-tab`). `build.sh` already wrote the em-dash check from octal escapes.
- **Splits** (text left, visual right, sticky): the idea with the hero; judge design (Fig. 1); prompt anatomy; the bias catalogue's position bias (Fig. 2); exploits with the null-model chart; kappa; correcting the pass rate (Fig. 3); the slice-size lab beside Lee et al.'s three results; reliability against validity; juries (Fig. 4); judge models with JudgeBench; list against instance level. Full width: in one screen, the modes table, the bias table and CALM grid, the Critique Shadowing block, meta-evaluations, checklist, depth. Protocol lab tab: notes left, controls and charts right. Judge bias lab: the one-pair animation is a split with an 8-item step list (written from its old captions, which are gone from under the card); padding, measured rates and mitigations stay full width (widgets without prose).
- **Fig. 1 `stg-modes`** (5 steps) replaces the 2D four-mode diagram: one released comparison (question 81, turn 1, GPT-3.5-turbo against Alpaca-13B) through four lanes, inputs flowing through a glass judge plate into each mode's verdict (GPT-4's real score 7 of 10 and pairwise verdict); step 3 draws both modes' agreement with the 2,249 votes on the 10 pairs without Vicuna (`LJ.agree`) against the 68.7% human-human level; the reference lane draws Zheng et al. Table 4 (14, 6, 3 of 20); the checklist answers are labelled illustrative. The five mode paragraphs became the step list.
- **Fig. 2 `stg-order`** (4 steps) replaces the 2D one-order-against-both chart: question 97, turn 1 judged with GPT-4 in slot A, then swapped (the verdict follows slot A both times, fields 8 and 9 of the leaderboard run), then all 532 comparisons with both orders as tiles, the 73 that changed raised and coloured (14 first-shown, 24 second-shown, 35 a tie in one order; newly computed, said on the page), then kappa and tie bars (`LJ.agree` F, B, FB).
- **Fig. 3 `stg-gold`** (8 steps corrected, 4 naive; model and slice selectors kept) replaces the 2D dot stepper `23_js_anim.js` (removed): one tile per human non-tie vote, the judge's sweep, the raw rate bar, the seeded slice rising out of the field, its TP/FN/FP/TN colours, the four counts as a bar field on a glass plate, the corrected estimate with its interval, the truth. The step lists are written by the scene for the chosen model and slice; the static HTML holds the default (GPT-3.5-turbo, 100) and a mismatch is a console error.
- **Fig. 4 `stg-jury`** (4 steps) replaces the 2D jury dots: PoLL's published kappas, then the illustrative five-juror pooling (mean against median as one and two jurors collapse), flows from each juror to both pillars.
- **Kept 2D:** the hero (a map of the whole page; depth separates nothing), prompt anatomy (a document), null-model bars, the kappa matrix with its arithmetic (a 3 by 3 table with sums; Human evaluation owns the agreement-against-chance stage), reliability against validity (a schematic target), JudgeBench bars, the win-rate dumbbell, the CALM heatmap, the slice-size lab and the Protocol lab (reader-driven widgets), the bias-lab panels.
- **Checks:** `check_page.mjs` now drives Fig. 3 through `stg-gold`'s controls and reads Fig. 2's numbers from its step list.
- **Ledger:** 354 units: core 270, depth 50, fat 34 (three added by hand for the stages); keys re-pointed for the reworded pointwise and pairwise sentences, and three Further reading keys that held minutes now key on the entry's description. Problems 0.
- **Length** (`audit_pages.mjs`, 230 wpm): Reading core 26.1 to 29.2 min (6,001 to 6,723 words), closed 7.5 unchanged; Judge bias lab core 7.4 to 9.2 min (its captions, script text before, are now a counted step list). The Reading growth is the step lists: the gold-slice captions that were script text, counted for both modes although a reader sees one (about 0.7 min is the hidden naive list), plus short introductions to each figure.

## Rebuilt as lesson 6 (2026-12-16 course), 2026-12-23

The page is now lesson 6 of the Evaluation and LLM judges course, "LLM judges and their biases". The Reading tab is the lesson (parts `20_read_a` to `20_read_f`, figures `41_js_l6.js`, data `40_js_l6_data.js` written by `src/lesson6/make_data.py`); the old Reading tab moved whole to the Advanced tab (`30_tab_adv_a` to `30_tab_adv_e`, every id kept, a one-line "In the lesson" opening under each section naming the lesson section it extends). The tab script now opens the tab of any id named in the URL, so old links to `#rd-...` land on the Advanced tab.

- Reading time: before, Reading 29 min plus 7.5 in closed details; after the first draft, Reading 32 min plus 2 in closed asides, Advanced 30 min plus 7 (after round 1: 32 plus 5; after round 2: 32 plus 6, Advanced 31 plus 7) (audit_pages at 230 words a minute; `reading_time.json`).
- Lesson sections: start (the problem on robin), 1 the LLM judge (modes), 2 the judge prompt, 3 position bias (stepper), 4 length and style bias, 5 self-preference (from papers), 6 prompt sensitivity, 7 agreement with people (MT-Bench guest, leave-one-out majority), 8 what a judge cannot see, the closing insight (close comparisons flip twice as often) with the box "Before you trust a judge", summary for later.
- Runs (`src/lesson6/`; the plan is `src/lesson_plan.md`): `prepare.py` (robin items from the LLM training course's world, MT-Bench turn-1 expert votes), `jobs.py` (prompts and job sets), `claude_judge.py` (560 calls of `claude -p`, cached in `judge_cache.jsonl` keyed by a hash of model, system and prompt; at most 600), `qwen_judge.py` with `run_qwen.sh` (Qwen2.5-7B-Instruct at a pinned revision, vLLM 0.35, greedy, 2,588 calls in 97 s; the Triton attention backend, since the PyPI wheel's FlashAttention kernels do not run on this GPU), `analyse.py` (every number, in `out/lesson6.json`), `make_data.py`. Large intermediates live outside the repo.
- MT-Bench labels: A is the model whose name comes first alphabetically; a judge and each expert are scored against the leave-one-out majority of the other experts (the corrected framing from lesson 5's review: agreement between two people is the noise of one label, not a ceiling).
- Ledger: 367 units: 72 core (11 new lesson units), 260 depth (the old Reading tab, now Advanced), 35 fat (navigation, wind-ups, restatements); `ledger.py check` passes.
- Checks: `check_page.mjs` and `check_stages.mjs` now audit the lesson's figures and stepper on the Reading tab and the stages on the Advanced tab; both skip the buddy's `kb_index.json` fetch, which only works over http.
- `terms.json`: 37 terms, `term_order.py` 0 problems.

### Review round 1 (2026-12-23)

Cold read, checker and expert reports applied, each item verified against the cache and the released data first:
- Expert errors fixed: question 134 told by model name (Claude picked GPT-4's answer in both orders; the alphabetical A now only in the aside, for kappa); Appendix D.3's majority includes the scored voter (the paper's "upper bound"), so leave-one-out is this course's design; Zheng Table 2 is two near-identical GPT-3.5 samples per question (98.8% on distinct models, Table 11), and Claude-v1 is told apart from Claude Sonnet 5.6; pointwise grades were equal on 36 of 40, the 29 are both-orders verdicts; the padding instruction (a restating sentence after each sentence) against what Qwen returned (whole paragraphs restated).
- Section 7 rebuilt around one measure, agreement with the leave-one-out majority; new `analyse.py` outputs: `loo80_claude_minus_gpt4` (+3.5 points, -5.1 to +12.4, bootstrap over the 80 comparisons), `loo80_claude_minus_person` (+1.7, -6.5 to +9.3), `easiness` (2.9% of 5,000 random 80-draws as easy as ours; the expert found 3.6% by its own draw), `people_longer` (68.7%, 1,741 of 2,535 non-tie votes by word count; the Advanced tab's older 69.5% was not reproduced and is left as the old page's figure).
- Closing, checklist and so-far lines no longer say Claude's verdict "survived" padding and formatting: those tests measure the judges' biases on copies; the list test is read as a position effect on close pairs.
- Smaller: self-preference as Zheng states it (with its caveats) and 104 of 164 votes; Table 4 as 10 questions in both orders; Qwen's wording agreement 85 of 132 tie against tie; kappa bands; the 200 and the 2,588; what is close; the two 80s kept apart; the robin verdict rests on swap tests, agreement on robin unmeasured.
- Length held at 32 min by moving detail into five new closed asides (single grades as a vote, the interval, padding's making, self-preference's mechanisms, the second wording, kappa by hand).

### Review round 2 (2026-12-23)

- Expert errors fixed, each checked against the paper (arXiv 2306.05685v4) or the released data: 98.8% is GPT-4 judging GPT-3.5 against LLaMA-13B (Table 11); the tie-dropping figures in section 7's aside are labelled as against the others' majority, with the each-vote ones beside them; the Advanced tab's length figures recounted with one method, per human vote over all released votes, both turns, by word count: people 68.7% (1,741 of 2,535), GPT-4 74.2% (1,822 of 2,456) (`analyse.py`: `mtb.people_longer`, `mtb.gpt4_longer_per_vote`; the old 69.5% and 74.7% did not reproduce).
- Section 3's tempting wrong idea rewritten: the both-orders rate is about the orders' average (a flip scores 0.5 either way); what the fix adds is an honest per-pair verdict and the inconsistency rate.
- Closing separates the tests that bear on the robin verdict (order, rewording) from those that only probe biases on copies (padding, list). Section 7 defines a clear majority with the two-voter case and says Claude ran on the 80 only; the checklist's kappa line says why each answer is named by its model; self-preference: "family" defined, the paper's "10% higher win rate" quoted as points read off its Figure 3(b), and the measurement split described (not run: too few Anthropic comparisons for Claude); smaller items (subset counts, "changed verdict" in section 4, +3.5 from unrounded rates, Chatbot Arena in a clause).
- Length held at 32 min (7,474 words) by moving detail into three more closed asides (pinning and repeatability, published position-bias sizes, measuring self-preference); asides now 6 min. Advanced 31 plus 7.

### Review round 3 (2026-12-23)

- Expert error fixed: section 3 says why the both-orders rate differs from the orders' average at all (only a pair that was a tie in one order and a pick in the other; one per judge here, Claude request 30 and Qwen request 97, worth 0.003 each way), and that Qwen's narrower interval reflects its 51 ties, not precision.
- Section 7 opens with question 134 worked by hand, then the rule (two-voter and tie cases), then the data: both-orders verdicts with flips as ties for every judge, and 11 of 184 votes dropped (all on three-voter comparisons whose other two voters disagree).
- Section 5 separates measurement from fix, rewrites the 104-of-164 sentence with its confound and "both turns", and the aside says 20 of Claude's 80 comparisons involve Claude-v1, a 2023 model.
- Section 4 states both-orders results outright (Qwen 19/2/19; the list changes were always between a story pick and a tie); section 1 says how single-answer grades become a vote and what [[A]] is at first use; section 6 says how p_e is computed; lesson 5 linked under "You need"; the tie is "equally good or equally bad" in the text (the prompt card stays verbatim: it is what the judges read).
- Not applied as written: "treat pairs the judge changes between orders as close" for unlabelled items would make the inconsistency rate on close pairs 100% by construction; the checklist uses pairs where two wordings disagree instead. The opening already said lesson 0's judge "could not say which was better" on 35 of 40; no change.
- Length held at 32 min (7,465 words) by shortening the "So far" boxes.

### Review round 4 (2026-12-23)

- Expert error fixed: the checklist's close pairs without labels no longer use wording disagreement (circular: a both-orders verdict is a tie whenever the orders flip, and all 5 of Claude's wording-disagreement pairs had an order flip under one wording). Close pairs without labels are now pairs both given the same pointwise grade, or where a judge from another family disagrees.
- Section 3: the dense averaging sentence became a three-row table (kept winner, flip, tie in one order; order 1, order 2, averaged, both orders) and the plain statement that the fix leaves the rate almost unchanged and adds a per-pair verdict and the inconsistency rate; flip directions in the main line (Claude 7 to A, 2 to B, 1 tie in one order; Qwen 47 of 51 to A).
- Section 4: Qwen's list result stated (the list won 19 times shown first, twice shown second; first-shown on 17 of 20); "never a list pick" is Claude's only; where 16 of 20 comes from and why it counts as position; the figure title no longer generalises.
- Section 7: a table of which agreement figure is which (rule by set); Claude not run on all 370, for cost; Qwen minus a single expert on all 370, -5.6 points (95% interval -11.2 to -0.1), new in `analyse.py` (`mtb.loo370_qwen_minus_person`, with `loo370_gpt4_minus_person`).
- Section 1 says how "agreed" is counted; section 5 gives 10 and 25 as percentage points and says robin-dpo's pairs were labelled by a word-counting rule (the LLM training course's preference lesson), so Claude's preference is not self-preference handed back; section 6 works p_e with one number in the main line; section 8 names the maths study; the close says the rewording test ran on 40 pairs and why kappa needs answers named by model, linking section 7.
- Length held at 32 min (7,468 words): three "In your work" boxes, the 104 of 164 sentence and the cut-off paragraph moved into closed asides, the summary tightened. Asides now 7 min.

### Review round 5 (2026-12-23)

- Expert error fixed: section 7's table no longer puts the paper's 60% (GPT-4 grading one answer at a time) in the "All 370" column; a line under the table says section 1's 60% and 66% are the paper's, on all its first-turn expert votes, not this set.
- Section 3's table shows both kept-winner rows and both tie-in-one-order pairs (Claude request 30: 0.5, 0, 0.25, 0.5; Qwen request 97: 1, 0.5, 0.75, 0.5), "0.003 each way", and says "almost unchanged" is against averaging the two orders (a single order differs a lot).
- Section 4: Qwen's list result in the summary's words (first-shown on 17 of 20; with both orders list 2, story 1, 17 ties); Claude "a small taste for the story, which the slot turns into a win or a tie"; the real pairs' length counts moved to an aside.
- Section 7: "80 of the 370 comparisons (not MT-Bench's 80 questions)"; gaps said to come from unrounded rates; "just below a person" for Qwen; the kappa naming point explained and lesson 5 linked by its title.
- Section 5: robin's preference pairs labelled by a rule counting words and repeats, robin's stories from TinyStories (GPT-3.5 and GPT-4), in the familiarity aside; a baseline for GPT-4's 104 of 164 (it picked the answer people rejected on 10% of votes without GPT-4, 182 of 1,768; 41% when that answer was Claude-v1's, 57 of 140; `analyse.py`, `mtb.self_pref_gpt4`); why the Claude-v1 split is not run (20 comparisons, 47 votes, an old model).
- Checklist: the other-family judge must pick the other answer in both orders; two-level grades noted as coarse (36 of 40); a cut-off check (end token, not the length limit), also in section 8. Section 1's aside pointer, the opening's "on those 35", section 6's different sets, section 2's untested "equally good" clause.
- Further reading: lesson 5 and lesson 2 under their current titles and times (check_stale).
- Length held at 32 min (7,471 words); asides 7 min.

### Final polish (2026-12-23)

- Expert error fixed: section 5's baseline for GPT-4's 63% is now the next-strongest models (Claude-v1's rejected answers picked on 41%, 57 of 140; GPT-3.5's on 31%, 58 of 185), narrowing the gap from 53 points to 23 without separating self-preference from GPT-4 being better; the pooled 10% is labelled as dominated by LLaMA-13B and Alpaca-13B (1,128 of 1,768 votes).
- Section 7 opens with its one finding; the "Which number is which" table moved into the aside, which separates the paper's 66% (1,343 votes) from our 66.0% (892 votes on the 370); experts can vote tie, and the dropped case is said plainly; "the experts score 3 of 4 between them (the third 0 of 1)"; Claude's figure rests on the easy 80 only; why GPT-4 drops less than an expert is said to be unknown; the alphabetical label is X, not A.
- Section 4: both-orders list results side by side (Claude list 0, story 1, 19 ties; Qwen list 2, story 1, 17 ties), Qwen's per-order padded counts (9, 14) tied to the figure, and the padded copy's restatement named as a fault the criteria punish; the summary row uses the same wording.
- Section 3: a flip to slot B also scores 0.5; the 0.003 arithmetic moved to an aside. Checklist item 1 unnested; item 4 says why in the main line. Section 2's [[C]] sentence split.
- Main line 7,471 words before, 7,467 after (32 min); asides now 8 min.
