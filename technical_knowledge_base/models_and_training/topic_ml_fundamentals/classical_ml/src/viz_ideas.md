# Visualisation ideas

## Lesson 5, Trees, forests and boosting (2026-12-22)
| Section | Figure | Why this form |
|---|---|---|
| 1 | the tree on eight messages, and the same tree as boxes on the plane | static pair: "nested questions" and "cuts parallel to an axis" are the same thing seen twice |
| 2 | ten questions as bars; the tree grown on the inbox | the winner is the shortest bar; the real tree shows marks asked in one branch only |
| 3 | right answers against depth; two inboxes, two trees as boxes | the peak; the jumpiness is visible without a number |
| 4 | running average of 300 trees for one message; right answers against trees | shows both "settles" and "levels off" |
| 5 | stepper, six steps: guess, errors, tree, sum | the change is the point, so it is the page's one animation |
| 6 | held-out loss for five step sizes; training against held out | the dials go together |
| 7 | grid and random as points under the measured curve | Bergstra and Bengio's figure 1, with our own curve |
| 8 | the cliff at 30 days, four curves; share of wins on real tables | the reason, then the evidence |
| 9 | two importance measures side by side | the trap is the difference |

Rejected: a 3D tree in Reading (depth carries nothing here; the old stage stays in Advanced); an animation of bagging (the running average says it in one picture).

## The page before the lesson

Question the page keeps returning to: how does each classical method decide, what does it assume, and when does it still win?

Scored with the Methodology (.claude/skills/explainer-page/visuals/choosing.md section 2): Param, Repro x2, Computable x2, Beyond a sentence, Misconception, Central, Absent elsewhere, Anim; cost subtracted.

| # | Idea | Param | Repro x2 | Computable x2 | Beyond | Misconception | Central | Absent | Anim | Cost | Score | Decision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CM1 | **One tree, bagging and boosting on the same real curve, animated** (mcycle, every 4th reading held out): one tree by depth, a forest tree by tree (individual trees faint, average bold), boosting stage by stage (residual bars from the previous fit, the new tree in a strip); counters for training and held-out MSE, best held-out | 1 | 2 (x2) (sklearn GradientBoostingRegressor and DecisionTreeRegressor identical, 1e-13) | 2 (x2) | 2 | 2 (more trees never hurt a forest; boosting needs early stopping) | 2 | 2 | 1 | -1 | 17 | built, Reading 3 |
| CM2 | **Boundary lab**: 7 classifiers, 5 datasets (one real), two panes side by side, train/test accuracy, OOB, SVs, leaves | 2 | 2 (x2) (checked against sklearn on 41 x 41 grids) | 2 (x2) | 2 | 1 | 2 | 1 (TensorFlow Playground and sklearn's classifier comparison exist, but not exact, checked and side by side) | 0 | -2 | 14 | built, own tab |
| CM3 | **Tree grown depth by depth on real tumours**, train/test accuracy against depth | 1 | 2 (x2) (identical to DecisionTreeClassifier) | 2 (x2) | 2 | 1 (memorisation) | 2 | 1 | 1 | -1 | 14 | built, Reading 2 |
| CM4 | **Leaderboard by table size**: TabArena and BeyondArena (2 Oct 2026, v0.1.9.4) Elo with intervals, families coloured, default-only toggle, train time, hardware, licence | 1 | 1 (x2) (transcribed CSVs, no recompute) | 2 (x2) | 2 | 2 (corrects "boosted trees win on tables") | 2 | 2 | 0 | -1 | 15 | built, Reading 4 |
| CM5 | **SVM margin as C grows, linear against RBF kernel** (before/after on the same points), SVs ringed, margin width | 1 | 2 (x2) (SVC C sweep in recompute.py; decision values within 0.013) | 2 (x2) | 2 | 1 (the kernel, not C, fixes a wrong boundary shape) | 2 | 1 | 1 | -1 | 15 | built, Reading 5 |
| CM6 (in lesson 6 since 2026-12-22) | **Four clusterers step by step** (k-means random start, k-means++, GMM by EM with ellipses, DBSCAN core then growth), four datasets incl. Old Faithful, 100 live restarts per start rule | 2 | 2 (x2) (KMeans, GaussianMixture, DBSCAN identical) | 2 (x2) | 2 | 1 (init sensitivity; one eps for all densities) | 2 | 1 | 1 | -2 | 15 | built, Reading 7 |
| CM7 (in lesson 6 since 2026-12-22) | **PCA raw against standardised on UCI Wine**, tweened projection and scree | 1 | 2 (x2) (99.8% proline; 36.2% / 19.2%) | 2 (x2) | 2 | 2 (standardise first) | 1 | 1 | 1 | 0 | 15 | built, Reading 9 |
| CM8 | **Grid, random and Bayesian search on a real response surface** (SVC on digits, 1,517 CV cells), budgets with idle hyperparameters, live random distribution, BO distribution from recompute | 1 | 1 (x2) (Bergstra's 1 - 0.95^n by construction; BO paths equal to NumPy) | 2 (x2) | 2 | 2 (grid is not reliably worse in 2-D with both parameters important; it collapses with idle ones; all end within CV noise) | 2 | 2 | 1 | -2 | 15 | built, Reading 10 |
| CM9 | **Distance concentration** (nearest / farthest against dimension, seeded simulation) | 1 | 0 | 2 (x2) | 1 | 1 | 1 | 0 | 0 | 0 | 8 | built small, Reading 6 (illustrative) |
| CM10 | Isolation forest path-length toy | 1 | 1 | 2 | 1 | 0 | 0 | 1 | 1 | -1 | 7 | built 2026-10-24 as a stepper, Reading 8: the teaching contract asks for a visual for every mechanism; real Old Faithful data, illustrative seeds |
| CM11 | Live t-SNE / UMAP | 1 | 0 | 1 | 1 | 2 | 0 | 0 (Distill's misread-tsne is the canonical live version) | 1 | -3 | n/a | rejected: linked to Distill; Kobak and Linderman correction in text |
| CM12 | Hinge / logistic / exponential loss shapes | | | | | | | 0 | | | n/a | rejected: on Loss functions (margin section), linked |
| CM13 | Ridge / lasso geometry | | | | | | | 0 | | | n/a | rejected: owned by Regularisation |
| CM14 | Hierarchical clustering dendrogram | 1 | 1 | 2 | 1 | 0 | 0 | 0 | 1 | -2 | 4 | rejected: common elsewhere, the comparison of linkages is a table row |
| CM15 | XGBoost leaf weight / gain worked example | 0 | 1 | 2 | 0 | 0 | 1 | 0 | 0 | 0 | n/a | rejected: worked by hand on Calculus and optimisation for ML; formulas shown and linked |
| CM16 | Shipping sklearn's own random forest RNG | | | | | | | | | | | rejected: would need MT19937 in JS; the forest is checked tree by tree on the same bootstrap samples and in distribution instead |

| CM17 | **Hero: three model shapes on the same points** (logistic regression, depth-3 tree, 100 depth-2 boosted trees), dataset selectable | 1 | 2 (x2) (engine checked against sklearn) | 2 (x2) | 2 | 1 | 2 | 1 | 0 | -1 | 14 | built 2026-10-24, top of Reading |
| CM18 | Naive Bayes double counting, static bars | 0 | 1 (x2) (derived) | 2 (x2) | 1 | 2 | 1 | 1 | 0 | 0 | 11 | built 2026-10-24, Reading 1 |
| CM19 | Level-wise against leaf-wise growth, static SVG before/after | 0 | 1 (x2) (library defaults) | 2 (x2) | 2 | 1 | 1 | 1 | 1 | 0 | 12 | built 2026-10-24, Reading 3 |

Inspiration: scikit-learn's "classifier comparison" and "cluster comparison" galleries (made exact and interactive here), TensorFlow Playground, the DeepSeek MLA explainer's step controller (reused via RD.anim), Bergstra and Bengio's Figure 1.

What the methodology lacked for this page: a rule for live leaderboards that change weekly (here: read the CSVs on a date, store them, show version and date beside every number, and flag licence and conflict-of-interest metadata), and a rule for when exactness against a reference library is worth reproducing its random number generator (done for trees, where tie-breaking changes the picture; not for the forest, checked in distribution).

## 2026-11-10: the layout rollout (split layout, 3D stages v2)
| # | Visual | Decision |
|---|---|---|
| CM20 | **Fig. 1, a tree grown depth by depth in 3D**: the feature plane cut into axis-aligned boxes, each leaf a column as tall as its share of malignant tumours, the tumours riding on their leaves | built, replaces the 2D depth animation (CM2); the accuracy-against-depth chart stays 2D beside the next paragraph |
| CM21 | **Fig. 2, one tree, a forest and boosting with the trees in depth**: the forest's trees on plates behind the front one, streaming into the average; boosting's newest stage on its plate, streaming into the sum | built, replaces the 2D ensemble animation; the 2D version drew up to 12 trees on top of each other |
| CM22 | **Fig. 3, the SVM score as a height**: the decision value as a surface, the plates f = +1 and f = -1 (the margin), support vectors lit, linear against RBF as C grows | built, replaces the 2D C sweep; the slope of the linear plane is the margin |
| CM23 (in lesson 6 since 2026-12-22) | **Fig. 4, PCA on three wine measurements**: the principal axes found one by one, the cloud turned onto them, PC3 dropped | built; the 13-feature raw against standardised card (CM9) stays 2D (a scree is a bar chart) |
| CM24 | Kernel lift of circles into x1² + x2² so a plane separates them | rejected for now: Fig. 3's score surface already shows a kernel bending the boundary, with the page's real fits; a second SVM stage would repeat the section |
| CM25 | Search surface (C, gamma) as a 3D height field | rejected: a heatmap reads better flat, and the figure is a widget the reader drives |
| CM26 | Clustering, isolation forest and distance concentration in 3D | rejected: flat point sets and a curve on a log axis; kept 2D, with step lists for the two animations |
- 2026-11-19, Fig. 2 (forest mode): the trees a step adds are drawn at full strength and the ones already shown recede (curve alpha .16, plate .06), with flows only from the newest trees, so the blue average reads in front instead of a pile of overlapping orange curves (audit 2026-11-19 kind 5, "forest plates busy").
