# Visualisation ideas: Eval statistics

Central question: **how much can this number move without anything having changed, and how many items does a decision need?** A visual earns its place when it makes an interval or a sample size measurable on real per-item data, or reproduces a published interval, power or coverage figure.

Scores 0 to 2 per question (quantity the reader moves; reproduces a published figure (x2); computable from public data (x2); shows what a sentence cannot; corrects a misconception; measures the central question; absent elsewhere), minus build cost.

## Built

| # | Idea | Placement | Data and formulas | Reproduces | Score |
|---|---|---|---|---|---|
| ES1 | **One comparison, three intervals, same items** (before/after animation): every item a square; model B added; unpaired interval; pairing fades the concordant items and shrinks it; clusters regroup the squares and widen it; verdict. Toggle RACE-H (pass/fail) or MT-Bench (judge grades) | Reading, Pairing | RACE-H run here (2 models, 1,311 questions, 400 passages); MT-Bench GPT-4 grades (claude-v1 vs claude-instant-v1, 159 turns, 80 questions). Miller Eq. 5, 7, 8 | Parent topic's ±9.0 / ±4.4 shape on real data; production handoff's paired interval for the claude pair | 15 |
| ES2 | **Interval lab**: dataset, scoring rule (greedy, one sample, K samples, probability), any of 561 MT-Bench pairs, slice, subset of clusters; six intervals and seven tests | Own tab | same data; bootstrap and sign-flip permutation seeded | recompute.py checks every default row | 14 |
| ES3 | **Sample-size calculator**: pass/fail mode with exact McNemar power and Type-M; general mode (Miller Eq. 9/10) with K, clusters (design effect), slices (Bonferroni); presets with residuals | Own tab | Miller §5; Card et al. App. C; parent topic; old Production example | Miller 969 (residual 0), 13.2 and 7.5 (13.3, 7.6 with exact z; residual shown); Card power 0.25 and Type-M 1.9, n = 2,000 nearly 80% (exact, independent); parent topic 8,242 / 1,955 (by construction); old "3,500" and "high power at 300" shown failing | 15 |
| ES4 | **Small-n intervals**: exact coverage curves of CLT, Wilson, Clopper-Pearson, Bayes against the true rate, any n; average coverage, width, intervals outside [0, 1] | Reading, Error bars (moved from its own tab 2026-10-24: it explains one mechanism) | binomial sums, no simulation | Bowyer et al.: CLT 92.5% at N = 100 (simulated) against 92.2% exact here | 12 |
| ES5 | **Variance split on real logits**: SE against K (Miller's curve from the measured Var(x) and E[sigma^2], dots from seeded sampling), probability and greedy lines; greedy shifts the mean | Reading, Variance | RACE-H letter probabilities | Miller §3.1 shape on real data | 11 |
| ES6 | **Clustered against naive** table: Miller Table 4 beside this page's RACE-H ratios and MT-Bench ratios | Reading, Clusters | same | RACE-H ratios 0.96 and 1.02 against Miller's 1.10 (independent, different models; does not reproduce, said) | 10 |
| ES7 | **Tests side by side** on the two default comparisons | Reading, Tests | same | | 8 |
| ES8 | **Many slices** calculator: familywise rate, Bonferroni and Sidak levels, item inflation per slice | Reading, Many slices | formulas | parent topic's 64% | 7 |
| ES9 | **MathArena variance split**: per model, item variance against run-to-run variance from 4 runs per problem; SE for 1, 4 and infinitely many runs, and the pooled-answers SE | Reading, Resampling | MathArena released answers (via the Math page's extract) | complements the Math page's 1.7x (not rebuilt) | 9 |
| ES10 | **Judge noise as a variance component**: MT-Bench expert votes, between-judge against between-item variance per model pair | Reading, Judge noise | lmsys/mt_bench_human_judgments | | 9 |

## Added 2026-10-24 (teaching-contract rebuild)

| # | Idea | Placement | Data and formulas | Reproduces | Score |
|---|---|---|---|---|---|
| ES11 | **Hero: one comparison, three intervals** (static) | Reading, top | RACE-H run, Miller Eq. 5, 7, 8 | same numbers as ES1 | core picture |
| ES12 | **Error bar against n** at 70% (static) | Reading, Error bars | CLT formula | ±6.4 at 200 (parent topic) | 8 |
| ES13 | **Clustered/naive ratio bars** | Reading, Clusters | Miller Table 4; Math benchmarks page (±10.75 against ±6.92, median 1.7); this page's data | published rows by construction | 11 |
| ES14 | **Power against n**, paired and unpaired, one slider (discordant share) with a prediction prompt | Reading, Power | normal approximation | parent topic's 1,955 and 8,242 (by construction) | 12 |
| ES15 | **MT-Bench rank ranges** from a question bootstrap | Reading, Rankings | `mk_ranks.py` on the released grades already in the page | (new measurement) | 12 |

## Rejected

- **Re-run simulator at any benchmark size**: exists on Topic: benchmarks (Reading, Sampling); linked.
- **Exact-interval calculator with benchmark presets and Fisher's test**: exists on Topic: benchmarks, "Same model, many numbers"; the coverage tab links it and adds only what it lacks (coverage).
- **MathArena answers-against-problems interval for every row**: the Math page's "Error bars on 30 problems" owns it; linked, and ES9 shows a different quantity (the variance split).
- **Per-slice gate on MT-Bench**: Production eval engineering's Gate designer owns it; linked with its 67-of-626 figure.
- **Bayesian hierarchical clustered interval (Bowyer's importance sampler) live in the page**: possible but slow and adds little over the coverage tab's message; described with a link to bayes_evals.
- **Seed-variance chart redrawn from Madaan Figure 1**: curves only exist as images; Table 1 values used instead.
- **Signal-to-noise scatter from Heineman et al.**: the 900K-result dataset is large and its figures are images; cited with numbers from the text.
- **Live LLM judge re-grading to measure LLM judge noise**: no model can run in the sandboxed page and an offline frontier judge was out of reach; human expert votes measure the same component on released data.

## What the methodology lacked for this page

A statistics page has no single mechanism that replaced another; the before/after is between two analyses of the same data (unpaired against paired against clustered). The animation pattern still fits when the "method" is the analysis rather than the model. Published figures here are mostly worked examples with fictional inputs (Miller) or simulations (Bowyer, Card): reproducing them exactly by summation, and saying which were simulations, worked better than reading figures.

## 2026-11-09 (split layout and 3D stages, the 2026-11-06 rollout)
- **Built, 3D:** Fig. 1 `stg-se` (a score as an estimate: the 1,311 RACE-H questions as tiles in 400 passage cells, one re-draw of 100 lit, then 200 bootstrap re-draws of 100, 400 and 1,311 piling into clouds over the formula's bands) and Fig. 2 `stg-pair` (the same questions as dominoes, A left and B right; the 412 discordant questions lifted into two piles, then bootstrap clouds of B minus A unpaired, paired and passage-clustered over the bands of the hero). They replace the 2D before/after animation (`41_js_rd_anim.js`, removed) and its MT-Bench toggle; the MT-Bench pair stays in the prose and the Interval lab.
- **Kept 2D, now beside their text:** the hero (three intervals on one axis), error bar against n, exact coverage, the variance split against K, clustered/naive ratios, the many-slice calculator, power against n, MathArena run-to-run luck, judge variance, MT-Bench rank ranges. Each is a number on an axis, a curve or a reader-driven parameter; depth would add nothing.
- **Rejected:** a 3D cluster stage of its own (the Math benchmarks page owns MathArena answers against problems in 3D, and Fig. 2 step 5 shows the passages as clusters); a 3D rank-spread stage (Human preference and arenas Fig. 4 does it, linked from section 10); two stacked layers for the pairing (the upper layer hid the lower one from above, so dominoes instead).
- 2026-11-19, Fig. 2: in steps 3 and 4 (camera on the intervals) the domino field fades out fully instead of sitting faint and cut at the card's lower edge; it returns at step 5 as the passage clusters (audit 2026-11-19 kind 5).

## Lesson 1 figures (2026-12-22)
Reading tab, one per core idea, all static diagrams drawn from `window.ESL`: es-draws (eleven evals, one checkpoint), es-seband (one eval's interval against ten others), es-hist (requests by passes, against equal difficulty), es-kbars (standard error against answers per request, greedy beside it), es-clubars (naive against clustered), es-grid (requests by passes for both checkpoints), es-boothist (2,000 resampled scores against the bell), es-seedf (seed twins with intervals), es-mde (MDE against requests, paired and unpaired). Not built: an animation of resampling (the static histogram carries the point).
