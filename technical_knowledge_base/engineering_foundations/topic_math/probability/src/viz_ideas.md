# Visualisation ideas: Probability for ML (2026-10-05)

Central question: how does a distribution become a loss, and when are the probabilities a model trains honest? Scored 0 to 2 on: parameter to move, reproduces a stated figure (x2), computable from public data (x2), shows what a sentence cannot, corrects a misconception, measures the central question, absent elsewhere; plus 1 for a before/after animation; minus build cost.

| # | Idea | Placement | Score | Status | Data and checks |
|---|---|---|---|---|---|
| PR1 | **The coin, flip by flip, before/after**: MLE alone (a spike at 1 after three heads, infinite log loss at the first tails) against the Beta(2, 2) posterior with MLE, MAP, mean and 95% credible interval, running sequential log loss for both | Reading, section 12 | 13 | built; moved to lesson 13, 2026-12-22 | recompute.py coin_steps (Simpson quantiles); total 8.518 = -ln evidence, reproduced independently |
| PR2 | **Calibration on real models**: reliability diagram, ECE, NLL for GPT-2, Qwen2.5-0.5B, Qwen2.5-0.5B-Instruct on 20,480 WikiText-2 tokens, temperature slider over precomputed T, ECE and NLL against T | Own tab | 13 | built; moved to lesson 13, 2026-12-22 | inputs/calib.py; Guo et al. 2017 eq. 3, M = 15; direction agrees with GPT-4 report Fig. 8 qualitatively (pretrained calibrated, post-trained less), at much smaller scale |
| PR3 | **Distribution explorer**: nine distributions, PMF/PDF/CDF, seeded samples checked against moment formulas, each read as a loss with analytic against numerical gradient | Own tab | 12 | built | Bishop PRML app. B; defaults reproduce the Reading's 0.223, 2.408, 1.712, 1.044, 1.193 by construction |
| PR4 | Inverse CDF against Gumbel-max on the tiny model, animated 1 to 10,000 draws | Reading, section 13 | 10 | built; moved to lesson 19, 2026-12-22 | same seeded stream; frequencies within 0.012 of p at 10,000 |
| PR5 | Base-rate dot grid (1,000 dots of 10 messages) with base rate, TPR, FPR | Reading, section 2 | 10 | built | 0.161 by construction; Gigerenzer and Hoffrage natural frequencies |
| PR6 | Covariance as a shape: one fixed cloud of 400 epsilon draws stretched by L, with eigen-ellipses | Reading, section 6 | 9 | built | Cholesky of [[1,.8],[.8,1]] = [[1,0],[.8,.6]], eigenvalues 1.8, 0.2 |
| PR7 | Score-function against pathwise gradient histograms | none | 7 | rejected: the exact variances (30, 18, 4) with the simulation check say it in one line; a histogram adds little |
| PR8 | Proper-score curves (log, Brier, absolute) against reported r for a chosen q | none | 8 | rejected for now: three numbers at q = 0.7 make the point; the explorer's Bernoulli loss panel shows the log-loss curve; candidate if Khalid wants more |
| PR9 | Sampler lab (temperature, top-p, min-p on a real model) | link | n/a | exists on Sampling and Decoding (Sampler lab); linked, not rebuilt |
| PR10 | Gradient checks of BCE/CE/MSE | link | n/a | exists in the root's Gradient lab; linked |

What the methodology lacked: guidance for a foundations page where "reproduce a published figure" rarely applies; here the stand-ins were reproducing a library's own formula (torch source) and an exact identity (sequential log loss = minus log evidence).

## 2026-10-24 rebuild to the teaching contract
Placement changed and five visuals were added; the rule was "every core idea has a picture beside the claim, chosen by the kind of concept".

| # | Idea | Kind | Placement | Status |
|---|---|---|---|---|
| PR2 | Calibration on real models | parameter slider (T) over recorded runs | moved from its own tab into Reading section 8, beside the proper-scoring claim it proves | moved |
| PR7 | Score-function against pathwise | before/after | reconsidered: built as a static two-path diagram with the exact variances (30, 18, 4) drawn to scale, Reading section 11; still no histograms | built (static) |
| PR11 | Hero: scores to softmax bars, the loss on the true word, the CDF strip with u = 0.7 | static annotated diagram | top of Reading | built |
| PR12 | A density is not a probability: N(0, 0.1^2), peak 3.989, shaded area 0.6827 | static annotated plot | Reading section 1 | built |
| PR13 | LLN and CLT by simulation on the tiny model's token loss: running mean with its 1.96 band (top), 2,000 averages against the CLT curve (bottom), n = 1 to 1,000 | stepper (change over n is the point), paused until the reader acts | Reading section 4 | built; recompute.py ports mulberry32 and reproduces every counter |
| PR14 | Softmax temperature slider on the tiny model, T = 0.1 to 10, default 1 lands on (0.665, 0.245, 0.090) | one slider, one variable | Reading section 6 | built; moved to lesson 13, 2026-12-22 |
| PR15 | Log-sum-exp before/after on (1000, 999, 998) | before/after (static table) | Reading section 12 | built; the animated version with every intermediate's bits is Numerical computing's, linked |
| PR16 | Proper-score curves | | | still rejected: three numbers at q = 0.7 carry it |

## 2026-11-07: split layout and five 3D stages (renderer v2)
| # | Idea | Kind | Placement | Status |
|---|---|---|---|---|
| PR11b | Hero as a stage: scores on a plinth, softmax as a glass plate with dots carrying each word's share into the bet, the loss column on sat, the CDF strip with u = 0.7 dropping on dog, the bet at T = 2 | 3D stage, 5 steps | top of Reading (replaces the static PR11) | built |
| PR17 | The 2D Gaussian as a density surface; the slider's own seeded draws moved by L; eigen-axes from above; two points at the same distance with Mahalanobis 1 and 3; rho = 0.95 | 3D stage, 5 steps | Reading section 2, above the slider (kept) | built |
| PR18 | The umbrella joint as a bar grid: marginals with flows, conditioning as keeping one column and renormalising, independence as glass lids at P(x) P(y) | 3D stage, 4 steps | Reading section 5 | built |
| PR19 | Bayes as bars: prior times likelihood into the product, normalised by P(flag); then a 20% base rate | 3D stage, 5 steps | Reading section 5, above the base-rate dots (kept) | built |
| PR20 | MLE against MAP on the probability triangle: likelihood q_cat^3 q_dog, prior Dirichlet(2, 2, 2), posterior Dirichlet(5, 3, 2), the cost of "the sat" | 3D stage, 5 steps | Reading section 9 | built; moved to lesson 13, 2026-12-22; the 2D likelihood surface over the Gaussian (mu, sigma) was considered and not built (the triangle carries MLE and MAP together on the page's own counts) |
| PR13b | LLN and CLT, coin, samplers | 2D animations with step lists, autoplay on view | sections 4, 9, 10 | captions moved into step lists; the coin's 13 frames grouped into 5 stretches; the coin moved to lesson 13, the samplers to lesson 19, 2026-12-22 |
| PR21 | 3D for the density, the temperature bars, the CDF, the calibration charts, the reparameterisation paths | | | kept 2D: one variable, curves and bars on an axis read best flat |

## Lesson 12, Probability from zero (2026-12-22)
| # | Idea | Status |
|---|---|---|
| PZ1 | Fraction of cat over 10,000 moments on a tenfold axis, against 0.25 and 0.665 | built, section 1; the same stream drives the average loss in section 3 |
| PZ2 | Truth and model side by side, with the loss of each word | built, section 2 |
| PZ3 | Variance as squares on a line whose sides are the distances | built, section 4 |
| PZ4 | One table for joint, marginal and conditional; keep a row, keep a column | built, sections 5 and 6 |
| PZ5 | Three bars per word: after either phrase and overall, dog unchanged | built, section 7 |
| PZ6 | Bayes on the unit square, with a second prior | built, section 8 |
| PZ7 | 64,000 real starting numbers, their density, five strips | built, section 9 |
| PZ8 | Exact distribution of the average loss of 1, 2, 4, 30 moments | built, section 11 |
| PZ9 | Held-out losses against the normal with the same mean and variance; a round and a leaning cloud | built: the losses in section 11, the clouds in A2 (moved off the main line in review round 1) |
| PZ10 | A slider for the prior in Bayes' rule | not built: the base-rate sliders in A5 do it; two priors make the point here |
| PZ11 | The 2-D normal as a 3-D surface | exists in A2, after the clouds |
