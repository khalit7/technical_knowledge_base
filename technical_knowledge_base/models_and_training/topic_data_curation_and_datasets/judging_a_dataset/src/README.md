# How do you know one dataset is better?: source

`bash build.sh` writes `../index.html` from `parts/`, the course world's `../../src/world/world_data.js` and `world_draw.js` (read only, included after the page's data parts), and `data/make_page_js.py` (stdlib), which writes `parts/23_js_jd_worked.js` from `data/worked_full.json` and `data/examples.json`, and `parts/24_js_jd_old.js` from `old/ablations.json`. Kind: **lesson** (lesson 2 of the data curation course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`; ledger: `ledger.json` (written by `old/make_ledger.py`).

- **Reading**: `20_read_a` (start, 1), `b` (2, 3), `c` (4, 5), `d` (6, 7), `e` (summary), `z` (closes the tab). Ids and classes `jd-*`; CSS `03_jd_css.html`; figures `30_js_jd_figs.js` (the world's `DCW.draw` for the curve and dot plots, after adding this lesson's recipes to `DCW.data.runs`).
- **Advanced**: `35_tab_adv_a` (A1 to A4, ours), `36_tab_adv_b` (A5 to A8 taken over, A9 reproduce); its tables and viewer `31_js_jd_adv.js`.
- **Further reading**: `39_tab_more.html`.
- **Data** (`data/`): `make_data.py` (world venv: numpy, scipy) reads the world's `runs/*/result.json` and `meta/analysis.json`, recomputes spreads, rules and comparisons, asserts them against `analysis.json`, writes `l2_data.json` and `parts/22_js_jd_data.js`. `worked_example.py [--full]` (world venv, CPU, float32) scores the C4 line, ARC-Easy items 3 and 29, and the whole C4 set from run fineweb_s0's saved model (`worked.json`, `worked_full.json`; the full set gives 1.3797, as the world's GPU evaluation). `find_examples.py` and `examples.py` choose the opening's page (doc 4159 of WARC 0) and count WARC 0 (`examples.json`). Set `DC_WORLD` to the world's data folder.
- **Checks**: `data/check_numbers.py` (73 printed numbers against the data files), `old/make_ledger.py` then `python3 html_utils/ledger.py check <page>`.
- **No new runs.** Every measured number is from the world's runs: fineweb_s0..s2, first_wet_s0..s1, raw_wet_s0..s1 (`meta/jobs_noise.txt`, `jobs_wet.txt`, `jobs_wetsignal.txt`).

## Units taken over from older pages (not edited there)
| Here | Source page, id | What |
|---|---|---|
| A5, `#rd-s1`, table `#rd-worth` | topic root (`topic_data_curation_and_datasets`), section `rd-s1` | why the data decides so much; which stage buys what |
| A6, `#pc-s5`, viewer `#jd-st`, predict `#jd-prd` | `pretraining_corpora`, section `pc-s5` (viewer from its `25_pc_rd_lin.js`, data from its `make_ablations.py`, copied to `old/`) | five checks before believing a comparison, the DCLM appendix G prediction, nine studies (default Nemotron-CC Table 5) |
| A7, `#qc-s11`, bars `#jd-dclm` | `quality_classifiers_and_data_selection`, section `qc-s11` | DCLM's benchmark, design details, Appendix N, testing a filter on a budget |
| A8, `#pip-drop` | topic root, Pipeline lab section 6 and its common mistakes | a drop count is not a quality measure |

The rule explorer with its labels (Pipeline lab) stays for lesson 4; the old pages keep their sections until the lead removes them.

## Things to know about the numbers
- "First pipeline without quality, on WET text" (the WET pipeline, for short) is the world's recipe `first_wet` (stages 1 and 3 to 6 on WET text; extraction has nothing to do; no quality stage). Its gap to the raw pool on C4 is 49 pooled spreads (80 in FineWeb's spread, the first draft's unit); the world README's 72 is `first_wet_q`, not used here.
- Verdicts divide by the POOLED spread of the two recipes, each from its own seeds (`make_data.py`, `sd_pooled`, `gap_sd`); `gap_fw_sd` keeps the first draft's unit for the record.
- The four tests were chosen on accuracy (as FineWeb2 does); SciQ's probability of the right answer fails monotonicity (0.476), said in section 6.
- Older numbers in A5 to A8 are labelled as older; A7's DCLM noise sentence was corrected in review round 1 against the paper (Tables 17 and 19).

## Built as lesson 2 (2026-12-28)
- **Ledger**: 69 units of the four older sections: core 1, depth 66, fat 2 (a pointer to a lab tab, a widget instruction); every key found on this page.
- **Length**: Reading 25 min (5,772 words, after round 3), 7 in closed boxes, other tabs 18 (audit_pages, 230 words a minute), after review round 1.
- **Left for other lessons**: the Pipeline lab's labelled rule explorer (lesson 4); the root's worth table is also wanted by the synthesis page.

## Review

### 2026-12-28, round 1 (cold read, checker, expert; copies in `review/`)
- **Section 5, verdicts** (expert error 1, now a course rule): every row now divides by the pooled spread of the two recipes, each from its own seeds; the table prints difference and pooled spread so each "in spreads" recomputes; the C4 row is walked in the text (1.3923 against 1.4382, pooled 0.0099, 4.6). PIQA (2.3) and SciQ (2.9) are now "cannot tell"; the pipeline's own spreads are 5 and 8 times FineWeb's. Raw against filtered: 49 pooled spreads on C4 (not 80); PIQA becomes cannot tell (2.8), ARC-Easy real (3.8). A second dot plot shows Wikipedia's seeds, and the text gives them (1.527, 1.554, 1.543 against 1.562, 1.571). The borrowed-spread aside is replaced by "Why 3 pooled spreads" (t = 3.3 on 3 degrees of freedom, p about 0.05); A1 now shows per-recipe spreads and what borrowing would have called real; A3 is rewritten on pooled spreads (accuracy and probability disagree near 3 on PIQA and SciQ).
- **How a verdict is given**: one per measure; the main measure is five numbers; when they split, the split is the answer (section 5 and the checklist). "On the main measure" no longer means C4 alone.
- **Confounds**: FineWeb rows against the WET pipeline differ in text and in filters, said in section 5 and in the open question; the raw pool is any language (1,818,214 of 5,453,824 WET pages after the URL filter are English, world README), said beside its gap.
- **Section 1**: the WET recipe named exactly (stages 1 and 3 to 6, why stage 2 has nothing to do, no quality stage); the seed's two roles in a clause; FLOPs use all 60,060,800 weights (10.5M embedding included), attention's about 11% left out (Sources).
- **Section 6**: monotonicity defined on "better" (sign flipped for bits per byte); non-randomness does not apply to bits per byte; LAMBADA's chance is 0 (eval.py); "signal" in signal to noise is the score itself; why tests chosen on accuracy are read on probability (signal to noise higher on all four), in a closed box.
- **Section 2**: C4 introduced (Google, 2019, for T5, rule-filtered Common Crawl); the set is 1,295 pages, 100 domains, 8 to 21 each, about 3.5 MB (counted in `refs/c4_domains.parquet`; the README's 2,573 is the count before the cut); " south" is no place name.
- **Section 3**: the leading space in "5 characters"; why per character then shares is fair; SciQ's exception in bold.
- **Expert 3 to 7**: A7 now quotes DCLM Table 19 ("nearly identical", 45.3 and 45.5 at 7B-2x) and Table 17 (1.0 point at 1B-1x "within the range of variance"), checked in the paper; section 7 carries the extractor paper's own caveat ("likely within the noise of single runs", one model per cell; checked in arXiv 2602.19548v1); A5's 35% to 44% is 7B-2x from DCLM's introduction; A4's quote is DataDecide's; A1's chi-squared wording is 2 s&sup2;/&sigma;&sup2;.
- **Summary for later** heading added after the checklist; the checklist says three seeds when you can, two at least.
- **Length**: 29 min after the fixes, back to 25 by moving digressions into closed boxes (sources, bytes and unseen text, the "What causes sound?" case, why not accuracy, why read the probability) and shortening recaps and At scale boxes.
- **Cold read's questions, answered**: the rule's rightness on other pages is lesson 4; extraction against filters is lesson 3 (said in section 5); recipe size gives no advantage here (every run reads less than one pass, section 1); repetition at large scale is lesson 11 and section 7; single seed-0 runs are not used for verdicts; C4's own rule filters may favour rule-filtered recipes, not measured; near-duplicates of reference pages were not checked (exact and address only, world README); no large model's C4 bits per byte is given (another set, not comparable); per-character shares give chance by symmetry; a stable gap near chance could be a bias rather than knowledge, not tested, which is why the course reads it beside bits per byte; SciQ's paragraph makes it partly reading, said in section 3; how much of the spread is data order against initial weights was not measured (both change with the seed); dropped tests at 1B, not measured; decision accuracy at 60M is not quoted (DataDecide reports it by size; not read here); why fit scaling laws at all: A4.
- **Not changed**: the At scale box on FineWeb's final scores moved out (it named corpora not yet introduced).

### 2026-12-28, round 2 (copies in `review/`, `*_v2.md`)
- **Section 6 rebuilt around HellaSwag worked by hand**: its 8 evaluations for 3 seeds in a table (checked by `check_numbers.py` against the runs); rho per seed 0.905, 0.738, 0.833, mean 0.825; signal to noise at 160M about 180, mean of 8 ratios 313.1; non-randomness (0.2747 - 0.25) / 0.00111 = 22.3. "Best final score" is the highest seed's score at the last evaluation, as in FineWeb2 A.5.1 (max over models of the last step's score; checked in the paper) and the world's `analyse.py`. Why the rules work only as a set (Winogrande: 138.1 on signal to noise, caught by the other two). The seven-test table moved into a closed box; "steady" now means monotonicity only, and the probability aside says where it is and is not better (expert error 1).
- **Section 4**: the "gap of 0.001" claim is gone (false for PIQA under pooling, expert error 2); spreads are in their own units and never compared across measures; HellaSwag's spread is tiny because the probability barely moves at all, between seeds or recipes (0.2511 to 0.2528 against C4's 1.392 to 2.348).
- **Section 7**: DataDecide's decision accuracy first, "150M to 1B" said; DCLM's Pearson correlation named as a different measure; the web's size: DCLM's pool 240T tokens, its filter kept 3.8T (2024, checked in the paper), Llama 3 over 15T tokens (2024), so about four reads.
- **Recipe name**: "first pipeline without quality, on WET text" (WET pipeline for short), with the reason quality is left out: its 53.6M tokens (world README) would be read three times in 160M, and quality is lessons 7 and 8's question.
- **English counts**: 1,818,214 pages with an English score above 0.65 (`pipeline/language.py`), lesson 1's 2,417,482 being top-guess English (its `l1.json`); the rest "not confidently English".
- **Why 3 pooled spreads**: 2 against 2 seeds (raw pool against the WET pipeline) is looser, t = 3 on 2 degrees of freedom, p 0.095; ARC-Easy's 3.8 there p 0.063 (scipy).
- **Section 3**: an ending's log-probability is the sum over its tokens.
- **Cold read questions, answered or deferred**: the 70% of FineWeb rows our rules removed and the 312 the other way are lessons 3 and 4; why a 6% raw sample (enough for 160M tokens at one pass); different shares read do not bias a one-pass comparison; how a document's first token is conditioned was not checked here; whether 1,295 documents add noise of their own was not measured; why characters and not bytes for endings follows OLMES; seven measures at p 0.05 each is loose, which is why the course asks for each verdict per measure and more seeds for close calls; LAMBADA's high rho with low signal to noise is why the rules work as a set; decision accuracy at 60M is not quoted.

### 2026-12-28, round 3 (copies in `review/`, `*_v3.md`)
- **Section 6 changed approach**: the main line teaches only the three questions in plain words (rises with training, large next to its seed wobble, clearly above chance), why each is needed (Winogrande passes rule 2 and fails 1 and 3), the result per test with the rule it failed, and one sentence on choosing on accuracy and reading on probability. All mechanics are in one closed aside, "How the three rules are computed": HellaSwag's 8 x 3 table, rho worked for seed 0 (ranks 1, 4, 2, 3, 5, 6, 8, 7; sum of d&sup2; 8; 0.905), signal to noise, non-randomness, the thresholds as FineWeb2's choices, the seven-test table, accuracy against probability. The checker's error is fixed: the last 5 evaluations are 80M to 160M (sd[-5:] of 8 in `analyse.py`), which gives 0.00111 and 22.3. The last evaluation's dip is named. Note: FineWeb2's signal to noise is a score's level over its seed spread, not a difference between recipes, so rule 2 is described that way rather than as the fix list's "differs between recipes".
- **Section 4**: the rule is stated once, with the pooled spread, where first used; the one-seed check now says the rule cannot be applied with one seed (1.6 against FineWeb's spread alone, as an aside); ranges compared within each measure: about 15 spreads on HellaSwag (0.0018 / 0.00012), 84 on C4 (0.956 / 0.0114).
- **Section 5**: the WET pipeline's spreads shown where quoted (SciQ 0.0044 against 0.00055, PIQA 0.00041 against 0.00008); what to do with a split; English score defined (fastText lid.176's probability of English, threshold 0.65, `pipeline/language.py`), lesson 4 named in plain text; the raw pool samples all WET pages, before the URL filter (`recipes.py`), and the URL filter removes under 1% (5,503,417 to 5,453,824).
- **Section 3**: scoring in three numbered steps; "divided by its characters".
- **Section 1**: 53.6M is what stage 7 would leave.
- **Section 7**: "a ranking made with 150M-weight models picks the 1B winner in about 4 of 5 pairs"; DataDecide gives no 60M figure in its text, only that decision accuracy rises roughly log-linearly with compute (checked); DCLM's task score named; the rank-correlation note moved back to DCLM in Sources (expert error).
- **Section 2**: 8 bits a byte, so sparrow describes the line in about a fifth of the space (1.749 / 8).

### Round 4 (2026-12-28; reports in `review/2026-12-28_*_v4.md`; scores 5, 4, 4, 5, 4, 4, 3, 4, 4; expert: no errors)
The order of sections 4 to 6 set here is final: do not move section 6's thresholds again.
- **Section 4**: the pooled spread defined once, fully (each recipe's squared spread weighted by its seeds minus one, over the total weight), with the C4 walk giving 0.0099; the rule then reads "3 pooled spreads" (about 0.03 on C4 for these two recipes); the "15 spreads / 84 spreads" sentence cut (it borrowed FineWeb's spread and used numbers not shown yet); "So far" names pooled spreads.
- **Section 5**: points back to section 4 for the pooled spread; the raw pool's language sentence split in plain sentences.
- **Section 6**: the main line gives each rule its threshold and a one-line meaning of its measure; the closed box keeps only the computations; "chosen on accuracy, read on probability" said plainly (FineWeb2's rules are defined on accuracy; the probability's spread is smaller next to its level); a SciQ verdict is weaker because its probability does not rise steadily; bits per byte passes rules 1 and 2, rule 3 does not apply.
- **Section 1**: `--evals 8` explained where it appears; the FLOPs count says it counts all weights, embedding included.
- **Section 2**: C4's bias names whom it favours (recipes passing C4-like rules: both the WET pipeline and FineWeb, against the raw pool); long documents are cut into 1,024-token pieces, each scored on its own (the world's `eval.py`).
- **Section 7**: the repetition mechanism made explicit, led by the token budget; Muennighoff et al. cited for repetition's cost.
- **Opening and summary**: the figure caption gives the shown counts (14 of 204 WET lines, 2 of FineWeb's 9), matching the summary's 204; section 3's "seven tests" points forward to section 6.

### Round 5 (2026-12-28; reports in `review/2026-12-28_*_v5.md`; scores 4, 4, 4, 4, 5, 4, 3, 4, 5; expert: one error, accuracy against probability)
Lead decision: the course reads the four kept tests by **accuracy**, chance beside each; the probability of the right answer is a secondary number (section 3's closed box and Advanced A3).
- **Section 3** is now "Accuracy on multiple-choice tests": the kitten scored by the highest per-character score (sparrow answers "long", accuracy 0); the four tests' accuracy on fineweb_s0 (0.2747, 0.3013, 0.5544, 0.574); "Why not accuracy?" deleted; the probability, DataDecide's advice and what sparrow's runs show moved to one closed box.
- **Section 4**: the spread table gives accuracy (0.0015, 0.0041, 0.0033, 0.0053).
- **Section 5**: test verdicts on accuracy, pooled: FineWeb against the WET pipeline HellaSwag 0.2, ARC-Easy 0.8 (cannot tell), PIQA 3.2 (FineWeb better), SciQ 3.3 (pipeline better), so the measures split; raw pool against the WET pipeline 3.4, 4.3, 4.0, 27.9; p about 0.04 for PIQA and SciQ, about 0.08 for HellaSwag's 3.4 at 2 against 2.
- **Section 6**: the rules applied to accuracy, each worked once on HellaSwag in the main line (0.825; 0.2736 / 0.0015 about 180, mean 313.1; (0.2747 - 0.25) / 0.00111 = 22.3, 80M to 160M); rule 2's real example is LAMBADA (8.5); "chosen on accuracy, read on probability" removed.
- **Summary and checklist**: five numbers are C4 bits per byte and four accuracies; what the tests add; 0.03 is for this pair only.
- **Section 2**: two of C4's rules named (JavaScript lines, curly-bracket pages); our rule filters run C4's line rules without the punctuation rule, as FineWeb does. **Opening**: "without quality" says stage 7 is left out.
- **Advanced**: A1 (accuracy spreads by recipe; borrowing FineWeb's spread would give 4.8 and 7.3), A2 (FineWeb2 applies the rules to accuracy-type scores, A.5.2), A3 retitled, A4 bullet; the section 5 figure draws accuracy.

### Round 6, the last (2026-12-28; reports in `review/2026-12-28_*_v6.md`; scores 5, 4, 4, 5, 5, 4, 3, 4, 5; expert: one error, A4's probability-era sentence)
- **Section 6**: one sentence per rule on the failure it catches (rule 1: Winogrande and COPA do not rise; rule 2: LAMBADA's seeds disagree, about a tenth of its 0.13, 8.5; rule 3: Winogrande 2.9 and COPA 1.4 stay at chance); rule 2 divides the level, not the distance from chance, so alone it passes Winogrande (138.1); COPA introduced (100 cause-and-effect questions, `tests/copa.parquet`).
- **Section 3**: the "smoother number" box moved into Advanced A3 (no forward terms left in section 3); a one-line pointer remains.
- **Section 7 and summary**: 80% is DataDecide's 150M figure; sparrow (60M) is smaller, its share likely lower and unmeasured. Nemotron-CC: how it keeps more tokens (facts_b: 6.3T, 4.4T unique real; classifier buckets; rule filters skipped on the best pages; rephrased text).
- **Section 2**: line rules against page rules; by construction C4 favours FineWeb and the WET pipeline over the raw pool. **Section 1**: A8 named as this page's Advanced tab. **Section 4**: "2%" quoted and read as 0.02 accuracy. **Section 5**: fastText in a clause; the raw-pool test numbers labelled as pooled spreads.
- **Advanced**: A4 sentence fixed as the expert proposed; A2 notes FineWeb2 normalises by tokens, sparrow by characters; section 4's box says 3 pooled spreads.

**Reader gaps left for Khalid** (cold read v6, questions the lesson does not answer):
- Does FineWeb have a quality stage of its own, so is "our pipeline without quality" against FineWeb a fair pairing?
- Why sample 6% of the raw pool; does reading a different share of each recipe (34%, 54%, 12%) bias the comparison?
- How much of a filtered-against-raw gap is C4's built-in favour rather than better data; how much of the raw pool's 0.910 is language?
- Noise from the reference set and test questions themselves (1,295 documents; 1,000 SciQ questions), not only from seeds; context-free first tokens of each 1,024-token piece.
- Why characters, not bytes, for test endings.
- Pooling two spreads that differ 3.6 times; seven measures at about p = 0.05 each (multiple comparisons: PIQA 3.2 and SciQ 3.3).
- Rule 3 takes the best seed, not the mean (FineWeb2's definition): does that bias towards passing? Does rising with tokens imply separating recipes?
- Does the no-repetition design favour strict filters in every sparrow verdict? Should "weak verdict" (near 3, 2 seeds) be a checklist item?
