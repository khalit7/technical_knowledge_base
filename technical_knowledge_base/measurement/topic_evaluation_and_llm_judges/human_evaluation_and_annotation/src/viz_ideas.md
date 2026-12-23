# Visualisation ideas: Human evaluation and annotation (2026-10-04)

Central question: how much can you trust a human label, and what do you do when you cannot?

| # | Idea | Placement | Score (reproduces / computable / shows what text cannot / animation) | Data and formulas | Status |
|---|---|---|---|---|---|
| H1 | **One set of votes, scored three ways** (before/after): 370 MT-Bench turn-1 items as columns of squares; raw pair agreement, pooled chance, Fleiss kappa, coincidence matrix and alpha, ordinal alpha; modes: ties counted, ties dropped, HelpSteer2 coherence (prevalence) | Reading, Agreement | 3+3+3+3 = 12 | lmsys/mt_bench_human_judgments (expert votes), nvidia/HelpSteer2 disagreements; Krippendorff 2011 formulas; reproduces Zheng Table 5 exactly | built |
| H2 | **One test set before and after its audit** (before/after): 18 open models on MMLU-Redux Virology and College Chemistry re-ranked as flagged items are removed and wrong keys corrected, with intervals; ImageNet mode from Northcutt Table S1 (34 models) | Reading, Auditing | 3+3+3+3 = 12 | Open LLM Leaderboard v1 per-question log-likelihoods, MMLU-Redux 2.0 verdicts, Northcutt Tables 2 and S1 | built |
| H3 | **Agreement lab**: every statistic on 7 datasets, toggles for ties and the HelpSteer2 retention rule, coincidence matrix, Krippendorff bands | Own tab | 3+3+2+0 = 8 | same as H1 | built |
| H4 | **Audit lab**: three suspect rankings (self-confidence, normalized margin, consensus votes), review budget, found/precision/recall against random and perfect queues, the queue with question text, accuracy table original/sound/corrected | Own tab | 2+3+3+0 = 8 | same as H2 | built |
| H5 | HelpSteer2 Table 1 bars (kappa by guideline stage) | Reading, Rubrics | 3+3+1+0 = 7 | Table 1 | built |
| H6 | Prevalence paradox widget: 2x2 table at fixed 90% agreement, prevalence slider, kappa and AC1 | Reading, Agreement | 0+3+2+0 = 5 (illustrative, labelled) | Cohen, Gwet formulas | built |
| H7 | Annotation budget calculator with sourced presets (Prolific rate, Arena minutes, GPQA minutes) | Reading, Who and cost | 1+2+1+0 = 4 | rates illustrative except Prolific | built |
| H8 | ChaosNLI "how many raters do you need" resampler (majority of 5 vs 100) | none | 3+2+3+1 = 9 | data hosted outside HF; time budget | rejected for now (good follow-up) |
| H9 | Noise-prevalence crossing (Northcutt Fig. 4) | none | needs per-model benign-set accuracies the paper does not tabulate; would be fitted | rejected |
| H10 | MMLU-Redux published Table 2 ranks as a third mode | none | ranks are among different denominators (HELM list against top 10) | rejected; quoted in text |
| H11 | Dawid-Skene simulator | none | MT-Bench raters too sparse per expert to fit well; mechanism adequately described | rejected |

What the methodology lacked: guidance for data whose "truth" is itself a human label (the audit lab scores model-proposed suspects against another human audit, which is also fallible; said on the page).

## 2026-10-24 rebuild to the teaching contract
| # | Idea | Placement | Status |
|---|---|---|---|
| H3, H4 | Agreement lab and Audit lab | moved from their own tabs into Reading (each explains one mechanism): the agreement calculator is a closed block under Agreement; the review-queue lab sits inline in Finding errors, its item list and per-model table in closed blocks | moved |
| H12 | Hero: the life of a label, six stages, each tagged with the failure it controls (noisy, biased, wrong thing) and one sourced number; 3 by 2 snake at 560 px and up, one column below | Reading, top | built (`25_js_figs.js`) |
| H13 | Rater pairings dot plot (Arena, InstructGPT, earlier work, Anthropic HH), compare within a row only | Reading, Who and cost | built |
| H14 | Annotated rubric (one criterion, six labelled parts, illustrative) | Reading, Rubrics | built (HTML) |
| H15 | Prevalence curve: kappa and AC1 against the pass share at fixed 90% raw agreement, marker on the slider value, prediction prompt | Reading, Agreement (extends H6) | built |
| H16 | ChaosNLI bars (5-vote majority lost the 100-vote majority: 20%, 31%, 10%) | Reading, Disagreement | built |
| H17 | Gold-label record (illustrative JSON with every field) | Reading, Gold slice | built (HTML) |
| H18 | Gold-error-aware routine flow (consensus battery branch, adjudication, verified-subset gate, loop) | Reading, Finding errors | built |
| H19 | Preference forms side by side (Llama 2 forced choice and margin; MT-Bench and Arena with tie) | Reading, Preference data | built (HTML) |
| H20 | Bar chart of every audit's error rate | none | rejected: the audits count different things (wrong key, any flaw, removed tasks), so one axis would mix figure kinds; the table stays |
| H21 | Photo or paper figure | none | rejected: nothing physical to show; MMLU-Redux's taxonomy figure is already carried by the format table and the decision order |

## 2026-11-09: split layout and 3D stages
| # | Idea | Placement | Status |
|---|---|---|---|
| H22 | Fig. 1 `stg-agr`: agreement against chance in 3D (stacks per item, raw agreement meter, chance as a glass plane, kappa as the gap above it, coincidence matrix as a bar field, order and AC1), three modes | Reading, Agreement | built; replaces H1 |
| H23 | Fig. 4 `stg-find`: suspects proposed by 18 models as raised cubes, review queue of 20, human verdicts, rescoring on the corrected key with intervals; three subjects by base rate | Reading, Finding the wrong labels | built; replaces H2's MMLU modes |
| H24 | ImageNet rank slope chart (Table S1) | Reading, Auditing gold | built; replaces H2's ImageNet mode |
| H25 | Disagreement as stacks of per-item vote distributions | none | rejected: no per-item ChaosNLI distributions in the page's data |
| H26 | Annotator quality control stage (raters as plates, seeded gold items, drift flagged) | none | rejected: HelpSteer2 releases no rater identities; it would be invented data |
| H27 | Hero in 3D | none | rejected: a map of six stages, nothing for depth to separate |

## 2026-11-19 visual pass (3D step fixes)
- Fig. 4 (`34_js_sc_find.js`), step 4 (people decide): the field of 100 columns was busy at 1400 px, flawed and sound hard to tell apart. The camera now looks nearly straight down at that step (phi 1.25, so columns stop hiding each other) and the sound questions recede further (alpha .12), leaving the orange and gold flawed columns and the queue. Step count and list text unchanged.

## Lesson 5 rebuild (2026-12-23): the Reading tab's visuals, one per core idea
| Section | Visual | Kind | Why this form |
|---|---|---|---|
| 1 The human label | the robin pair, shared opening greyed, rule verdicts (`hl-pair`) | real output | the item the lesson wants labelled; a sentence cannot show two stories side by side |
| 2 Pairwise and rubric | the two task forms and a robin rubric with lesson 0's answers as anchors | static HTML | structure, read once |
| 3 Percent agreement | three real vote patterns with pairs drawn as matching or not (`hl-pairs`) | static diagram | the counting rule is the content |
| 4 Cohen's kappa | the fixed pair's 2 by 2 and 3 by 3 tables with margins | table | the by-hand worked example reads off it |
| 5 Fleiss and alpha | Fig. 1, the existing 3D stage (H1), MT-Bench modes only; AC1 bar removed, HelpSteer2 mode moved to text in Advanced (section 6 teaches it) | 3D stage, kept | verified visual; depth stacks votes per comparison |
| 6 Prevalence paradox | new kappa-against-share widget with its 2 by 2 table (`hl-prevw`, replaces H6 without AC1); HelpSteer2 coherence shares (`hl-hsc`) | slider widget, bars | how a result depends on one parameter |
| 7 Interval | bootstrap intervals, pooled against fixed pair (`hl-ci-fig`) | dot and whisker | the width difference is the point |
| 8 Soft labels | MT-Bench splits on comparisons with 3+ votes (`hl-split`); ChaosNLI bars (corrected data) | bars | real distributions |
| 9 Gold items and pilots | HelpSteer2 Table 1 bars (H5, moved) | bars | published effect of a pilot loop |
| Planning box | budget calculator (H7, moved) | widget | the box's arithmetic |
Rejected: a "ceiling" bar chart putting MT-Bench pair agreement beside Thakur et al.'s agreement-with-majority (different measures on one axis); a per-rater dot plot (42 experts; the text's range, median and one interval say it; a plot would invite reading noise as rank).
