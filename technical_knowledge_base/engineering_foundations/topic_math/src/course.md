# The Math course: plan (approved by Khalid, 2026-12-21)

Taught from zero, as a course of lessons, the way the RL, LLM training and hardware courses were rebuilt (rules in `.claude/skills/explainer-page/teaching/teaching-contract.md`, review in `build/review.md`). Khalid's answers (2026-12-21): from zero; he learns maths as an AI/ML engineer, so what ML uses comes first, but he wants a comprehensive understanding; goals: build, internals, judge and debug, interviews; CPU plus a rare small GPU job; same freedom with the old pages; each lesson publishes after up to six review rounds and a final polish.

Inputs: inventories of the nine old pages (`~/kb_data/math/review_work/inv/inv_{a,b,c}.md`, with the scripts that recomputed their numbers). In short: the arithmetic is sound, the pages are references that open with their conclusions, and three foundations are missing or misplaced (functions and logs, derivatives before backprop, integrals before continuous probability).

## The spine
**One tiny next-word model, taken apart until every number in it is understood: how it predicts, how it learns, how sure it is, and whether an improvement is real.** Each lesson asks one question about the same model and brings the piece of maths that answers it. The unifying pictures (cross-entropy met four ways, curvature met three ways) are conclusions, kept for the synthesis page.

## The running world
- **By hand: the three-word model** (kept from the old pages; all its numbers were recomputed). Input x = (2, 1), a 3 by 2 weight matrix, scores (2, 1, 0) for cat, dog and sat, probabilities (0.665, 0.245, 0.090), the true word sat, loss 2.408. Every idea is first met here, with numbers a reader can check on paper.
- **It grows** by one part at a time: a hidden layer (lesson 5), many examples (10), a data distribution (12), a second model to compare with (17), a hidden cause (20).
- **At real size: the grown model**, the same kind of model with a larger vocabulary, trained on a small public text on the CPU. The setup agent builds it. The code written by hand in a lesson runs unchanged on it, so each idea is also seen on real weights, gradients and losses.
- **Guests**, each for one point: a quadratic bowl (step size), GPT-2's weight matrices (low rank), SmolLM2's gradients (underflow), breast-cancer logistic regression (optimisers), a small Gaussian model solved exactly (ELBO; the old page's "Model A").
- **Notation**: up to lesson 19, p is the truth being matched and q is the model's prediction, so the famous gradient reads q - y; lesson 4 says once that many papers and our Loss functions page write p - y. Lessons 20 and 21 keep the letters of the VAE and diffusion papers, where p is the model and q the approximation or the fixed noising process, and open by saying so.

## The lessons, in order
"Core" is what an ML engineer uses constantly; "wider" completes the picture and can be read later without breaking the core path.

| # | Page (folder) | The question it answers | What it teaches | Slogan | |
|---|---|---|---|---|---|
| | **Part 1: the language** | | | | |
| 0 | Topic: math (root) | What maths happens when a model guesses a word and learns from it? | One prediction and one update of the three-word model, in plain words and real numbers; where each lesson enters | "A model is arithmetic you can follow." | core |
| 1 | Functions, exponentials and logs (new) | How do you read a formula, and why is log everywhere in ML? | Functions and graphs, sums and products as loops, exponent and log rules, softmax and sigmoid as functions, reading an equation in five steps | "Log turns products into sums." | core |
| 2 | Vectors: length, angle and similarity (new) | What does it mean for two words to be close? | Vectors, dot product, norms, cosine, projection onto a line; why random high-dimensional vectors are nearly orthogonal | "A dot product is a score." | core |
| 3 | Matrices: shapes, products and maps (new) | What does a weight matrix do to its input? | Matrix-vector and matrix-matrix products, shapes, transpose, batching, broadcasting and einsum, solving a system, the inverse, the determinant as area | "A matrix is a function you can store." | core |
| | **Part 2: learning** | | | | |
| 4 | Derivatives and gradients (new) | Which way should each weight move? | Slope, derivative rules, chain rule, partial derivatives, the gradient, the loss's gradient q - y derived once, finite-difference checks, kinks (ReLU) | "The gradient is one slope per weight." | core |
| 5 | Backprop: build your own autograd (reuses Matrix calculus and backprop) | How does one backward pass find every slope? | The computational graph, reverse mode on a two-layer network by hand, a small autograd written from scratch and checked against PyTorch, the eight gradient bugs | "Local slopes, multiplied backwards." | core |
| 6 | Matrix gradients: Jacobians and vector-Jacobian products (new) | How do you derive a layer's gradient without writing every index? | Jacobians, shape rules, VJPs and JVPs, gradients of linear, softmax, layer norm and broadcast, the trace trick | "The gradient has the weight's shape." | core |
| | **Part 3: what is inside a matrix** | | | | |
| 7 | Rank, projections and least squares (new) | What can a matrix reach, and what is the best answer when it cannot? | Span, independence, rank, orthogonality, projection, least squares two ways, ridge | "The error is perpendicular." | core |
| 8 | Eigenvectors and symmetric matrices (new) | What happens when a matrix is applied again and again? | Eigenvectors, diagonalisation, the spectral theorem, positive definite matrices, the covariance of a data table (defined here as an average of products), PCA | "Along an eigenvector, a matrix is a number." | core |
| 9 | The SVD: low rank and conditioning (reuses Linear algebra) | How much of a big matrix do you need to keep? | SVD, best low-rank approximation, LoRA's shape, effective rank, singular values and vanishing gradients, condition number | "Every matrix is rotate, stretch, rotate." | core |
| | **Part 4: going downhill** | | | | |
| 10 | Gradient descent: curvature and step size (reuses Calculus and optimisation) | How big a step can you take before training blows up? | Taylor's line and bowl, the Hessian, the step limit, ravines and momentum, sharpness in a real network | "Curvature sets the speed limit." | core |
| 11 | Convexity, constraints and second-order methods (new) | When is the bottom guaranteed, and what if some answers are not allowed? | Convexity, Lagrange multipliers and KKT, Newton and its cheap relatives (quasi-Newton, natural gradient) | "A multiplier is the price of a constraint." | wider |
| | **Part 5: uncertainty** | | | | |
| 12 | Probability from zero (reuses Probability) | What do the model's numbers between 0 and 1 mean? | Events, random variables, expectation, variance, joint and conditional, Bayes, area under a density (integrals from zero), the common distributions | "Expectation is a weighted average." | core |
| 13 | Maximum likelihood: where losses come from (new) | Why is the training loss this formula and not another? | Likelihood, MLE, cross-entropy and squared error as likelihoods, why that loss gives the simple gradient q - y, priors as weight decay, temperature, calibration | "A loss is a belief about noise." | core |
| 14 | Entropy, cross-entropy and KL (reuses Information theory) | How wrong is the model, in bits, and how low can the loss go? | Surprise, entropy, codes, cross-entropy, KL and why it is never negative (Jensen), its two directions, its curvature (Fisher information), perplexity and bits per byte, the loss floor | "Loss = the floor + your mistake." | core |
| 15 | Mutual information and contrastive bounds (new) | How much does one thing tell you about another? | Conditional entropy, mutual information, the data processing inequality, InfoNCE and its ln N ceiling, why estimating it is hard | "You cannot certify more than ln N." | wider |
| 16 | Averages and error bars (reuses Statistics) | How far can you trust an average loss? | Describing data, sample against truth, the law of large numbers, the central limit theorem, standard error, confidence intervals, bootstrap, 3 to 5 seeds, minibatch noise as the error of an average | "Four times the data, half the error." | core |
| 17 | Is the improvement real? Tests and power (new) | A rival model scored higher: is it better? | p-values, paired tests, power and sample size, many comparisons, peeking, reading an ablation table | "Decide the sample size before you look." | core |
| | **Part 6: on a real computer** | | | | |
| 18 | Floating point and stable code (reuses Numerical computing) | Why did correct maths give NaN? | Floats and their gaps, rounding, cancellation, long sums, log-sum-exp, stable losses, hunting a NaN | "Right formula, wrong order." | core |
| | **Part 7: models that sample** | | | | |
| 19 | Sampling, and gradients through randomness (new) | How do you train through a dice roll? | Drawing samples, Monte Carlo, importance sampling, score function against reparameterisation, baselines, Gumbel, Markov chains | "Move the dice outside the function." | core |
| 20 | Latent variables and the ELBO (new) | How do you fit a model whose key variable you never see? | The multivariate Gaussian, mixtures and EM, the posterior, the ELBO on an exact example, the VAE's loss | "The bound is the evidence minus the gap." | core |
| 21 | The maths of diffusion and flows (reuses Variational inference) | Why does learning to remove noise give a generator? | Adding Gaussian noise, the diffusion ELBO, scores and Tweedie, DDIM, guidance, change of variables, flow matching with its proof | "Predicting the noise is predicting the score." | wider |
| 22 | Math for ML: the map, and how to read a paper (read last, new) | Now that you know the pieces, which one does this paper or bug need? | The map of ML and its maths, cross-entropy four ways, curvature three ways, symptom to tool, the Notation decoder (15 paper equations), the Gradient lab, interview questions | (reference page) | core |

Twenty-three pages: nine keep an old page's folder, Notion page and your notes; fourteen are new. Twenty are core and three are wider.

## The parts, visible to the reader
Khalid likes the split into parts, so it is part of the teaching, not only of this plan.
- **Lesson 0** carries the course map, grouped by part: each part with the one question it answers about the model and what the reader can do after it, then its lessons with their question, reading time, and "wider" marked where it applies. The parts are also marked on the lesson's own trace of one prediction and one update, so each part is tied to a place in the model.
- **Every lesson** names its part and place in its header ("Part 2, Learning: lesson 5 of 22") and shows a one-line strip of the seven parts with its own lit.
- **The first lesson of a part** opens with two or three sentences on what the part is for; **the last** closes with a short recap of the whole part: what the reader can now do, and one skippable problem that uses all its lessons together.
- **Lesson 22** returns to the same seven parts as the skeleton of its map.
- The part names are the seven headings in the table above, used word for word everywhere. The folders stay flat, so page addresses do not change.

## What every lesson does (on top of the contract)
- **Opening**: last lesson and this lesson in two lines, then the question as a failure or puzzle on the model.
- **Build it**: a short NumPy exercise on the three-word model, checked against PyTorch, then run on the grown model.
- **In ML box** after each core idea: where it appears in a real model or paper, with a link to the page that owns it.
- **Derivations** in closed "Why ...?" asides, every step shown.
- **Interview questions** closed at the end, each answered from the lesson.
- **Advanced tab**: everything true and useful on the old page that is off the core path (ledger check, nothing lost).

## The line with neighbouring pages
Maths owns the idea and its derivation; the other page owns the practice, and each links to the other.
- **Loss functions** owns which loss to use; lesson 13 owns the derivation, done once (it is on three Math pages today).
- **Optimisers** owns Adam, Muon and schedules; **Regularisation** double descent; **Classical ML** PCA as a tool and XGBoost's leaf weights.
- **PEFT** owns every claim about real fine-tuning updates; **the transformer** owns attention.
- **Precision and memory** owns loss scaling and master weights; **Number formats in silicon** the hardware; **Quantization** FP8.
- **Eval statistics** owns tests on benchmarks; lesson 17 teaches the idea on a coin and the tiny model.
- **RL** owns policy gradients and TRPO; **Diffusion from zero**, **Flow matching** and **Autoencoders** own the models. Lesson 21 keeps the derivations they cite by name (D1 to D8) with stable anchors.
- **The inference and SWE courses** belong to another session: never edited from here; anything they need goes in a note to Khalid.

## Errors in the old pages, fixed on the way
- **Root**: "a step past the limit grows the loss" is false on its own example (taught on a bowl instead); "about 100 sentences" detects the gain only 52% of the time, 80% needs 197.
- **Linear algebra**: vanishing gradients need singular values, not eigenvalues (the pre-transformer sequence models page has the same error); "fine-tuning updates are genuinely low rank" was measured only on LoRA adapters.
- **Calculus**: the 203x, SGD floor and step-825 figures. **Probability**: ECE 0.011. **Statistics**: five values, not six; coverage about 87%.
- **Information theory**: valley mass 18.9%; one example cannot certify an InfoNCE bound (also on the root).
- **Numerical computing**: 0.1 + 0.2 = 0.3 does hold in fp32 and bf16; the sigmoid underflow point; the gradient of a zero vector's norm.
- **Variational inference**: any beta of at least 1 gives a bound; the guidance derivation's missing condition; the noisy IWAE point; the flow-matching theorem gets its proof.

## Old pages: where their content goes
What a lesson does not need on its main line goes to its Advanced tab.
| Old page | Goes to |
|---|---|
| Root | the training step to 0; reading an equation to 1; the map, symptom table, Notation decoder and glossary to 22; the Gradient lab to 22 as a whole (lessons 4, 5, 10, 13 and 18 link to its panels). Done 2026-12-22: the root keeps lesson 0 and Further reading |
| Linear algebra | vectors to 2; products and shapes to 3; rank, projection and least squares to 7; eigenvectors and symmetric matrices to 8; norms, SVD, low rank and conditioning to 9, which keeps the folder |
| Matrix calculus and backprop | the two-layer example, cost and gradient checks to 5, which keeps the folder; Jacobians, layouts, matrix rules and forward mode to 6 |
| Calculus and optimisation | derivatives and loss gradients to 4; Taylor, Hessian, descent, momentum and sharpness to 10, which keeps the folder and the Optimisation lab; convexity, constraints, Newton and quasi-Newton to 11; stochastic gradients to 16 |
| Probability | foundations to 12, which keeps the folder; likelihood, priors, temperature and calibration to 13; sampling and Gumbel to 19; the multivariate Gaussian to 20 |
| Statistics | estimates and intervals to 16, which keeps the folder; tests, power and many comparisons to 17; bias and variance of models links to Regularisation |
| Information theory | sections 1 to 7 and both labs to 14, which keeps the folder; mutual information, InfoNCE and estimating mutual information to 15 (estimating entropy stays in 14's Advanced); maximum entropy, f-divergences and KL penalties to 14's Advanced |
| Numerical computing | all of it to 18, which keeps the folder and the Float explorer; loss scaling links to Precision and memory |
| Variational inference | latent variables, the ELBO, families and D1 to 20; gradients through samples to 19; D2 to D8 to 21, which keeps the folder because most outside links cite D3 to D8 |

Links from other pages to moved sections are updated when each lesson publishes (for example, cosine and dot-product links move from Linear algebra to lesson 2).

## Prerequisites (pages.json)
The numbers give the reading order; no lesson uses an idea before the lesson that teaches it, and no core lesson needs a wider one. `prereqs` lists only what a lesson strictly needs: 1 needs 0; 2 needs 1; 3 needs 2; 4 needs 3; 5 needs 4; 6 needs 5; 7 needs 4; 8 needs 7; 9 needs 5 and 8; 10 needs 8; 11 needs 10; 12 needs 4; 13 needs 12; 14 needs 13; 15 needs 14; 16 needs 12; 17 needs 16; 18 needs 5; 19 needs 13; 20 needs 8, 14 and 19; 21 needs 20; 22 needs the core lessons. School algebra and Python are assumed, nothing else. Outside pages that need Math point at the lesson they use instead of the root (Optimisers at 10, Loss functions at 13, Eval statistics at 17).

## Order of work
1. Approved by Khalid on 2026-12-21, to be run start to finish without waiting for him; he asked for the parts to be visible in the course.
2. A setup agent builds the running world (the three-word model's numbers, the grown model, the shared drawing code); the lead checks numbers by hand.
3. Pilot: lessons 0 and 1, reviewed round by round and published; Khalid can read them in order while the rest continue.
4. The other lessons, about four agents at once, published as they pass.
5. The synthesis page, then the wiring pass: reading times, prerequisites, OWNERS.md, and the links from other pages that quote old section numbers (Numerical computing alone has 26 pages outside the topic linking to it).
