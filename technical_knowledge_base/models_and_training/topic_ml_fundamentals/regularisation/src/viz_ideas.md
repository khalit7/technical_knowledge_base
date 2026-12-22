# Visualisation ideas: Regularisation (2026-10-03)

Central question: **what does each regulariser trade, where does it act, and how much does it buy on held-out data?**

Already on the parent root (linked by tab name, not rebuilt): Reading step 6 (four kinds of regulariser in the training step), thread 4 "Adam with L2 vs AdamW" animation; Training lab presets "Dropout closes the generalisation gap", "Early stopping keeps the best validation loss", "Adam with L2 against AdamW", "Label smoothing caps overconfidence"; When training goes wrong, "Train falls, validation rises" with recorded overfitting runs and fixes. Siblings: Optimisers (AdamW mechanics), Loss functions (label smoothing). No paper page covers dropout, AdamW, mixup or the lasso; facts reused from the Transformer, BERT, T5, Switch, QLoRA, DDPM, GPT-3 and ViT paper pages.

Scores: quantity the reader moves (0-2), reproduces a published figure (x2), computable from public data (x2), shows what a sentence cannot, corrects a misconception, measures the central question, absent elsewhere, animation against the method it replaced; minus build cost.

| # | Idea | Score | Data and formulas | Placement | Status |
|---|---|---|---|---|---|
| RG1 | **L1 vs L2 vs elastic net vs early stopping geometry, animated**: two real diabetes coefficients, steps are levels of training error so every method sits on the same ellipse; constraint region, touching ellipse, path so far, the other method as a grey dot; pairs bmi/bp (r 0.40) and s1/s2 (r 0.90); early stopping shows gradient-descent iterates against the ridge path with 1/(ηt) against ridge's λ | 15 | Efron et al. 2004 data (scikit-learn), exact LARS / closed form / coordinate descent, bisection on λ; Goodfellow eq. 7.45 | Reading, section 2 | built |
| RG2 | **Coefficient paths tab**: all ten coefficients under lasso, ridge, elastic net (ρ slider), x as log λ or Efron's t; table, events along the path (s3 leaves and re-enters); held-out error vs λ over 40 seeded splits with a training-size slider; input dropout's ridge equivalent | 14 | reproduces Efron et al. section 1 independently: t = 3,459.98 at OLS (printed 3,460.00), at t = 1,000 only variables 3, 4, 7, 9; checked against scikit-learn `lars_path`, `Lasso`, `ElasticNet`, `Ridge` | Own tab | built |
| RG3 | **Dropout train against inference, animated**: one real 96-unit layer, mask, drop, scale, 1,000 masks, inference; modes inverted / original / scaling forgotten; counters show the 2x mismatch | 12 | real activations of the page's trained net; Srivastava et al. section 10 equivalence | Reading, section 4 | built |
| RG4 | **Dropout as an ensemble tab**: thinned networks one by one on ambiguous and clear digits (input mask, hidden masks, prediction, running average against weight scaling, votes); Monte Carlo averaging against weight scaling over k with a live in-browser re-run; with/without dropout curves | 13 | MLP 64-96-96-10 trained in PyTorch with the paper's retention 0.8 / 0.5; JS forward pass checked against PyTorch on 360 digits. Does NOT reproduce Srivastava et al.'s k = 50 crossing (weight scaling 1.39% stays below the MC mean, 1.90% at k = 200); said on the page | Own tab | built |
| RG5 | **What each buys**: change in test error against the study's own baseline for five published comparisons (Srivastava Table 9, Zhang 2017 Table 1, CutMix Tables 3 and 5, mixup Table 2 best vs last epoch) | 11 | transcribed table values; caveats on single runs and author re-runs | Reading, section 7 | built |
| RG6 | **Double descent with random ReLU features**, ridge removing the peak | 10 | Nakkiran et al. 2020 section 5.2 protocol on digits (d = 64, n = 200, 10 seeds); peak at 210 features (MSE 41.5), best-λ curve monotone; toy label | Reading, section 8 | built |
| RG7 | Augmentation, mixup and CutMix on real 8 x 8 digits, flip shown as not label-preserving | 8 | scikit-learn digits; transforms computed in page | Reading, section 5 | built |
| RG8 | Early stopping on a recorded run | | | none | rejected: the parent's When training goes wrong tab and Training lab already have recorded runs and a live preset; linked by name; RG1's early-stopping mode adds the L2 equivalence instead |
| RG9 | Grokking reproduction | 5 | Power et al. 2022 | none | rejected: needs thousands of full-batch steps on modular arithmetic to show the delayed jump; text with the source instead |
| RG10 | Label smoothing visual | | | none | rejected: owned by Loss functions and the parent's loss explorer; its published effect sits in RG5 |
| RG11 | Train a toy with/without augmentation | 5 | | none | rejected: a toy would not complete a published result; RG5 carries published effects |

What the methodology lacked here: a rule for comparing methods whose knobs are on different scales. A ridge λ and a lasso λ are not comparable, so RG1 compares at equal training error (the same ellipse) instead of equal λ. Proposed rule: when two methods trade the same quantity, put them side by side at equal cost of that quantity, not at equal knob value.

## 2026-10-24 rebuild to the teaching contract
| # | Idea | Placement now | Status |
|---|---|---|---|
| RG12 | **Hero: train against test loss of one MLP, no regulariser against dropout** (before/after toggle on the same seed; gap bar at epoch 300; the unregularised run's lowest test loss marked as the early-stopping point) | Reading, top | built from the recorded curves of `train_digits.py` (was the "With and without dropout" chart of the Dropout tab) |
| RG13 | **Adam with L2 against AdamW on the same noise** (six weights, pure-noise gradients, stepper) | Reading, section 3 | absorbed from the parent root's thread 4 (this page owns why AdamW decouples); checked against torch by `check_wd.py` |
| RG2b | Held-out error against λ with a training-size slider | Reading, section 1 (the bias-variance visual) | moved from the Coefficient paths tab, with a predict prompt |
| RG4 | Thinned networks on a digit | Reading, section 4 | moved from the Dropout tab |
| RG4b | Monte Carlo averaging against weight scaling | Reading, section 4, closed block (does-not-reproduce box visible) | moved from the Dropout tab |
| RG2 | Coefficient paths explorer | own tab (an explorer across all ten coefficients) | kept; held-out part moved out |

Removed: the Dropout as an ensemble tab (its three visuals now sit beside the claims they prove). No real image: this is a mechanism page and no object or canonical figure with a clear reuse licence teaches more than the diagrams (the dropout paper's Figure 1 is drawn by the thinned-network stepper).

## 2026-11-10: split layout and 3D stages (renderer v2)
Built: **Fig. 2** `33_js_sc_ge.js` (the training-error bowl over the bmi and bp coefficients, one level of error as a ring, the L2 disc and L1 diamond as glass walls, the fits where the ring touches them, the textbook view from above, both regularisation paths; all from the diabetes data in the browser); **Fig. 3** `34_js_sc_wd.js` (Adam with L2 and AdamW as two rows of six columns on the same noise, decay alone as a glass sheet, four stretches of the 3,000-step run; replaces the 2D bars `27_js_wd.js`); **Fig. 4** `35_js_sc_dr.js` (the page's dropout network on test digit 242 as columns in four layers, three thinned networks and the average of 30 against the weight-scaled pass).
Kept 2D, deliberately: the hero (train and test loss curves), held-out error against λ (curves on a log axis), the geometry explorer (now a widget: four methods, two pairs, ten levels), the thinned-network explorer (a widget: any digit, 30 masks), train against inference (96 bars, a step animation with a step list), augmentation (real digit images), the effects chart (horizontal bars), both double-descent cards (curves on log axes), Monte Carlo against weight scaling, the coefficient paths tab. Rejected: double descent as a 3D surface over size and epochs (the page has no epoch-wise run; inventing one is not allowed, and the curves read best flat).

2026-11-19: Fig. 3 (stg-wd) step 2: the front row (Adam with L2), not yet running, now fades to .04 instead of .1, so its pale columns no longer tint the AdamW columns behind them.

## 2026-12-22: the lesson's figures (Reading tab)
Two loss curves with three messages; validation against held-out loss in three shops; one weight between two pulls (slider); diamond and circle; tuning curve of the decay; four units under masks (stepper); one dot per shop for augmentation (three rows) and for the comparison (nine rows, with the scores divided at the end). Moved to lesson 2 with their data: random-features double descent and the weak-features card.
Not built: the two weights a and b settling under AdamW (a small table in a closed aside says it); a decay-by-dropout heat map (nine settings, a flat valley: the numbers say it in one sentence); photos of a parcel mirrored and rotated (lesson 12's photos are 6 x 6 and too coarse for it).
