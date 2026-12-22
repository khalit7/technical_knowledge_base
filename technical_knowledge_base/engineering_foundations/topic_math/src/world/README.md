# The running world of the Math course

Every lesson author reads this first. The plan is [../course.md](../course.md). This folder holds the world's spec, its code, its canonical numbers and the shared drawings. Quote numbers from `numbers.json`, never from memory or from an old page.

## The story
**A toddler knows three words, cat, dog and sat, and says them one after another. A tiny model listens and bets on the next word.** The course takes that model apart until every number in it is understood. Then the same model, grown to 2,000 words and trained on small children's stories, shows each idea on real weights.

- What the model sees is a count: **x = (times "cat" was said, times "dog" was said)**. After "cat dog cat", x = (2, 1).
- Each row of W is one word's way of scoring what was heard. cat's row (1, 0) counts the cats, dog's row (0, 1) counts the dogs, sat's row (1, -2) adds the cats and subtracts twice the dogs. So the scores are (2, 1, 0).
- The word that came was **sat**, the one the model liked least. Loss 2.408.
- Where the meaning of x comes from in a real model: give cat the vector (1, 0), dog (0, 1) and sat (0, 0), and x is the sum of the vectors of the words heard. That is an embedding table. The grown model learns its table and puts the last four words' vectors side by side instead of adding them.

The meaning of x (counts), the eight examples, the habit, the moods and the rival's weight are choices made here; W, x and the scores are the old pages'.

## Names (they must not read as notation)
Standard symbols of the subject, taken: a b c scalars, x input, y target, z scores (hidden cause in lessons 20 and 21), h hidden layer, W E X Y Z Q matrices, p q distributions, n d V sizes, f g functions and gradient, L loss, H entropy and Hessian, I information and identity, J Jacobian, U S V the SVD, T temperature, u v vectors, N the Gaussian, and the Greek letters.

So the world uses only plain words:
- **Words**: cat, dog, sat (lowercase; in quotes when somebody says them). Never "word 1" or "class A".
- **Models**: *the three-word model*, *the two-layer model*, *the rival*, *the grown model*, *the grown rival*. Runs are "seed 0" to "seed 4".
- **Contexts**: "cat dog cat" and "dog", always written as what was heard, never "context A".
- **Moods**: *playful* and *sleepy*. Sessions are "the first session" and so on.
- **Guests**: *the bowl*, *the small Gaussian* (the old page's "Model A"). A guest is introduced as a guest.
- "cat" is a word, "cats" is the count of how often it was heard (the column of W). Say "sat's dog weight" for the entry -2.

Say once on each page which letters are names of quantities and that cat, dog and sat are words.

## Notation, the whole course
| Symbol | Meaning | Shape here | From lesson |
|---|---|---|---|
| x | input vector | 2 | 0 |
| W | weight matrix; one row per word | 3 × 2 | 0 |
| z = W x | scores (code calls them logits) | 3 | 0 |
| q = softmax(z) | the model's probabilities | 3 | 0 |
| y | the target: 1 for the true word, 0 elsewhere (one-hot) | 3 | 0 |
| p | the truth: the distribution being matched. y is p when one word is known to be right | 3 | 12 |
| L | loss, in nats: L = -ln q(true word) | one number | 0 |
| ln | natural log, always written ln; bits are ln / ln 2, written log₂. In code `log` is ln | | 1 |
| ᵀ | transpose | | 3 |
| X, Z = X Wᵀ | a batch: one example per **row**, as PyTorch stores it | n × 2, n × 3 | 3 |
| ∇ with the variable below it, ∇_W L | the gradient: one slope per entry, **same shape as the variable** | 3 × 2 | 4 |
| ∇_z L = q - y, ∇_W L = (q - y) xᵀ | the famous gradient, derived once in lesson 4 | 3; 3 × 2 | 4 |
| η | step size (learning rate); before lesson 4 write "step" | | 4 |
| W₁, h, W₂ | first weights, hidden layer after ReLU, second weights | 3 × 2, 3, 3 × 3 | 5 |
| J | Jacobian: rows are outputs, columns are inputs | | 6 |
| λ | eigenvalue. A multiplier is μ, a ridge strength is α | | 8 |
| s₁ ≥ s₂; u, v | singular values; left and right singular vectors | | 9 |
| H | Hessian (lessons 10, 11). Entropy always has its argument: H(p) | 6 × 6 | 10, 14 |
| 𝔼, Var, σ | expectation, variance, standard deviation. The sigmoid is written out: sigmoid(z) | | 12 |
| N(mean, variance) | Gaussian; the second number is **always the variance** | | 12 |
| T | temperature, only in softmax(z / T) | | 13 |
| H(p, q), KL(p ‖ q) | cross-entropy, divergence; truth first | | 14 |

- **A vector is a column** in formulas and is written (2, 1) in running text. W x is matrix times column.
- **p truth, q model, through lesson 19.** Lesson 4 says once that many papers, and our Loss functions page, write p - y for the same thing. **Lessons 20 and 21** use the papers' letters (p the model, q the approximation or the noising process, z the hidden cause) and open by saying so; scores are not used there, so z never means two things on one page. In the numbers below, the mood example's p(sat) is the model in that sense.
- Decimals: three places in prose (0.665, 2.408); fractions where they are exact (1/4, 11/16).

## How it grows
| Stage | Lesson | What is added | By-hand facts |
|---|---|---|---|
| The three-word model | 0 | x, W, one true word, one update | scores (2, 1, 0); q (0.665, 0.245, 0.090); loss 2.408; step 0.1 gives 1.773, 0.3 gives 0.778, 1 gives 0.011 |
| The two-layer model | 5 | one hidden layer of three ReLU units, same x, same scores | W₁ x = (1, 1, -1), h = (1, 1, 0); the third unit is off, so its gradients are 0; one step of 0.1: 2.408 to 0.728 |
| The eight examples | 10 | after "cat dog cat": cat, dog, sat, sat; after "dog": cat, cat, dog, sat | mean loss 1.628; best possible 1.5 bits = 1.040; curvature at the best weights 0.970 to 0.097 (ratio 10.0); step limit 2.06: step 2 settles, step 2.5 bounces at 1.20 forever |
| The habit (a data distribution) | 12 | how the toddler really talks: after "cat", sat half the time; after "dog" or "sat", cat half the time; the rest are quarters | the eight examples hold exactly these shares. Joint table in eighths: 1 1 2 / 2 1 1. After "cat dog cat": entropy 1.5 bits, cross-entropy 1.658, KL 0.618; the loss has variance exactly 11/16 |
| The rival | 16 | one weight changed: sat's dog weight -1 instead of -2 | true gain 0.274 nats per word, sd 0.475; 24 paired words give 80% power, 135 per model without pairing |
| The mood (a hidden cause) | 20 | playful (3/8, 3/8, 1/4) or sleepy (1/8, 1/8, 3/4), half each; their average is the habit after "cat" | sat was heard: p(sleepy) = 3/4; ln p(sat) = ln 1/2; the guess (1/2, 1/2) gives the bound -0.837, gap 0.144. EM on four sessions: first round p(sleepy) = 81/97 |

Facts that link stages, worth using:
- The best weights are solved by hand (lesson 3): X = [[2, 1], [0, 1]], determinant 2, X Wᵀ = ln p gives W = ln 2 × [(-1/2, 2/3), (0, -1/3), (1/2, -1/3)] after centring each column. Gradient descent (lesson 10) reaches the same **probabilities**; its weights differ by a constant added to a whole column, which no probability can see (the two zero curvatures).
- Those eight examples have a finite best answer because the same input is followed by different words. With the single example of lesson 0 the best weights are infinitely large, so **no step ever makes that loss grow**: never use it to show the step limit (the old root's error).
- x lies along W's second singular direction and sat's row is at a right angle to x. Singular values √6 and 1.
- The habit's eigenvalues are 1, 0 and -1/4: the distance to the long-run shares (2/5, 1/4, 7/20) shrinks to a quarter with every word and flips its sign.
- Losses after "cat dog cat" are 0.408 + (0, 1, 2): averages, variances and standard errors can be done in the head.
- **A coincidence to avoid explaining**: the rival's loss on cat and dog is 0.1438 higher, and the mood gap is 0.1438. They are different formulas that agree to five decimals (0.143839 and 0.143841).

## The grown model
The same kind of model: `z = W₂ relu(W₁ x)`, softmax, no biases, where x is the vectors of the last four words side by side.

**The text.** `TinyStories-valid.txt` (https://huggingface.co/datasets/roneneldan/TinyStories, revision `f54c09fd23315a6f9c86f9dc80f725de7d8f9c64`), licence CDLA-Sharing-1.0, 19,447,282 bytes, sha256 `94e431816c4cce81ff71e4408ff8d3bda9a42e8d2663986697c3954288cb38b4`. Stories for small children, generated by GPT-3.5 and GPT-4. Chosen because its everyday words let a tiny model become good, **cat, dog and sat are in it** (2,385, 4,342 and 906 times in training), it is one small file, and the LLM training course already uses the same dataset.

**Words.** Lowercase words and `. , ! ? "`; the 1,998 commonest in the training stories plus `<end>` (end of a story, and what stands before its first word) and `<rare>` (3.8% of held-out words; it sometimes tops a list of predictions, so say what it is). 21,990 stories, no exact copies; a tenth are held out: 19,791 stories and 4,006,918 words to train, 2,199 stories and 447,290 words held out.

**Sizes.** E 2000 × 32, W₁ 128 × 128, W₂ 2000 × 128: **336,384 weights**. Small enough for NumPy, large enough for a spectrum. **The grown rival** is the same with 160 hidden units (404,480 weights).

**Seeds.** At the same seed the two models start from the same word vectors and, for the 128 hidden units both have, the same `W1` rows; the rival's 32 extra units, the output weights and the order of the examples differ. Over the five seeds their losses correlate at 0.91. Treat a seed as a label for a run, and pair on the held-out words, not on the seed.

**Training.** Plain gradient descent, the one-line update of lesson 0, on batches of 128 words, six passes (187,824 updates); step 1.0 for the first half, then shrinking tenfold. Word vectors start very small (sd 0.02), so what they hold at the end was learned. PyTorch, CPU, 8 threads, about 90 to 140 s per run on a shared machine.

**Held-out loss, nats per word**
| | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 | mean (sd) |
|---|---|---|---|---|---|---|
| grown model | 2.9504 | 2.9512 | 2.9480 | 2.9520 | 2.9475 | 2.9498 (0.0020) |
| grown rival | 2.9230 | 2.9225 | 2.9191 | 2.9251 | 2.9206 | 2.9221 (0.0023) |

For comparison: uniform 7.601, word frequencies 5.404, counts of the last word only 3.656. Perplexity 19.1; the likeliest word is right 36.1% of the time.

What is worth showing (seed 0, `grown.*`):
- **Word vectors**: cosine of cat and dog 0.827, cat and sat 0.076, dog and sat -0.018. Nearest to red: blue, yellow, orange, purple, green; to sat: lay, sitting; to park: beach, zoo, farm.
- **Predictions**: "once upon a" gives time 0.998; "lily was very" gives excited 0.470, happy 0.176; "the little dog" gives was 0.319.
- **The rival's gain** (`grown_rival.*`; plain `rival.*` is the three-word rival): 0.0278 nats on average over seeds, and all five agree. On one seed the gain per word is 0.0274 with sd 0.724, so it takes about **5,500 paired words to see it with 80% power, and 118,000 per model without pairing**. On all held-out words it is beyond doubt, so lesson 17 must draw a smaller test set to make the question real. Words in a story are not independent: counting stories raises the standard error from 0.00108 to 0.00118.
- **Calibration**: calibration error 0.004; no temperature helps (1.00 is best on the grid). Its average entropy, 2.910, is close to its loss.
- **Singular values**: W₁ starts with a largest value of 2.8 and ends at 14.5 with a long tail. Cutting W₁ to rank 64 costs 0.07 nats, to rank 32 costs 0.59; W₂ is hurt sooner (rank 64 costs 0.27). The table E uses nearly all its 32 directions (26 hold 90%): it is not low rank. `grown.loss_when_truncated` is measured on every ninth held-out word, where the uncut loss is 2.959.
- 72% of hidden values are zero after ReLU.

**Where things are.** In the repo: logs, vocabulary, loss by story, `grown_fig.js`. In `~/kb_data/math/world/` (never committed): the text (`dl/`), word numbers and **one loss per held-out word for all ten models, same words in the same order** (`data/losses_<name>.npy`), weights before and after training (`ckpt/<name>.npz`), with names `grown_seed0` to `grown_seed4` and `rival_seed0` to `rival_seed4`.

## Guests
| Guest | For | Where |
|---|---|---|
| The bowl, (a² + 10 b²)/2 from (10, 1) | step limit 0.2, ravine, momentum (10) | here: `bowl.*` |
| The small Gaussian: hidden z ~ N(0, 1), seen x = 1.5 with noise variance 1/4 | the ELBO on a continuous cause, scores and Tweedie exactly (20, 21) | here: `small_gaussian.*` |
| Large scores (1000, 999, 0) | overflow (18) | here: `float.*` |
| GPT-2's matrices, SmolLM2's gradients, breast-cancer regression, A = [[3, 0], [4, 5]], the nearly parallel B, least squares on three points, the powers-of-two code | one point each | the old pages' own scripts (`../../linear_algebra/src/`, `../../numerical_computing/src/`, `../../calculus_and_optimisation/src/`, `../../information_theory/src/`); recomputed in the inventories |

## Lesson by lesson: what to use, and what the world cannot show
| Lesson | Use (`numbers.json` prefix) | Not in the world: bring a guest or say so |
|---|---|---|
| 1 | `three.exp_*`, `three.loss_if_word` (losses differ by 1 because scores do) | |
| 2 | `vectors.*`; `grown.nearest_words`, `grown.cosine_spread` (random vectors: 1/√32) | near-orthogonality at hundreds of dimensions: a five-line random draw |
| 3 | `matrices.*`, `eight.W_best` | |
| 4 | `three.grad_*`, `three.nudge_*` | kinks: ReLU in the two-layer model |
| 5 | `two.*`; the grown model's gradient check | the eight bugs: the old Gradient lab |
| 6 | `two.*`, `three.hessian_z` (it is also the softmax Jacobian) | layer norm: the old page's (2, 1, 0, -1) |
| 7 | `rank.*` | overdetermined fits with real noise: three points |
| 8 | `habit.eigenvalues`, `habit.after_cat`; PCA on the grown word vectors | repeated or complex eigenvalues |
| 9 | `svd.*`, `grown.singular_values`, `grown.loss_when_truncated` | bad conditioning (W's is only 2.4) and vanishing gradients (two layers are too few): guests |
| 10 | `eight.*`, `bowl.*`, `three.curvature_max` | sharpness during training: the old edge-of-stability run |
| 11 | the three-word loss is convex in W, the two-layer loss is not | constraints: no natural one here |
| 12 | `habit.*`, `truth.*` | densities: a guest Gaussian |
| 13 | `truth.*`, `three.temperature_*`, `grown.calibration`, `grown.loss_by_temperature` | squared error (no numeric target); an **over**confident model: the grown one is well calibrated, so divide its scores by T below 1 |
| 14 | `truth.*` (whole and half bits), `grown.yardsticks`, `grown.perplexity` | |
| 15 | `truth.mutual_information_bits`: only 0.061, honest but small | InfoNCE and the ln N ceiling: the old signals example |
| 16 | `truth.loss_sd`, `truth.standard_error`, `eight.pair_gradients_sat_dog`, `grown.held_out_loss` | |
| 17 | `rival.*`; `rival.sample` (twenty drawn words); `grown_rival.*` and the saved per-word losses | many comparisons: simulate |
| 18 | `float.*` | underflowing gradients: SmolLM2 |
| 19 | `sampling.*`, the habit as a Markov chain | gradients through a **continuous** draw: x² or the small Gaussian |
| 20 | `mood.*`, `small_gaussian.*` | the VAE at size |
| 21 | `small_gaussian.*` | everything else: words are discrete, so noise is added to a number, not to the model |

## The seven parts
Names word for word, colours as CSS variables (added by `MWD.style()`, light and dark; neighbours stay distinguishable for colour-blind readers, checked with a palette validator). **A colour never stands alone**: the part's number is always in or beside it.

| Part | Lessons | Colour | Light | Dark |
|---|---|---|---|---|
| 1 The language | 0 to 3 | `--mw-p1` blue | #2f6fb5 | #5f9fe0 |
| 2 Learning | 4 to 6 | `--mw-p2` green | #3f8a3c | #4fa84f |
| 3 What is inside a matrix | 7 to 9 | `--mw-p3` purple | #8a5cb8 | #a37bd6 |
| 4 Going downhill | 10, 11 | `--mw-p4` crimson | #c4406e | #e0608a |
| 5 Uncertainty | 12 to 17 | `--mw-p5` gold | #b08a1e | #b8942f |
| 6 On a real computer | 18 | `--mw-p6` teal | #0f9184 | #1fa899 |
| 7 Models that sample | 19 to 21 | `--mw-p7` orange | #c8692c | #d9773f |

Lesson 22 belongs to no part ("read last"). Titles, questions, slogans, part questions and "after it you can" live once, in `MWD.COURSE`; `check_draw.mjs` compares them with the table in course.md. Inside figures colours mean something else: **q model blue (`--c1`), p and y truth green (`--c3`), gradients orange (`--c2`), the rival purple (`--c4`)**.

## Using it in a page
In the page's `src/build.sh`, after the error box and before the page's own scripts:
```sh
WD=../../src/world   # a lesson (topic_math/<lesson>/src); the root page (topic_math/src) uses WD=world
for f in $WD/world.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
```
Add `$WD/grown_fig.js` (about 20 KB) only when the page draws the grown model. Then, inside `RD.onRender` so it draws at the measured width: `MWD.draw(el,'model',{lit:['q','y','gz']})`.

**`MW`** (world.js, no DOM): `forward(x,Ws)`, `loss(x,Ws,target)`, `backward(x,Ws,target)` (`.grads`, `.gx`, `.hbar`), `update`, `descend`, `hessian`, `softmax`, `entropy`, `crossEntropy`, `kl`, `eigSym`, `inv2`, `em`, `smallGaussian(mean,variance)`, `bowlPath(step,n)`, `rng(seed)`, `draw(p,u)`, the constants (`MW.x`, `MW.W`, `MW.W1`, `MW.X8`, `MW.HABIT`, ...) and `numbers()`.

**`MWD`** (world_draw.js); each returns a string and takes `width`; options are listed above each function:
| Drawing | What |
|---|---|
| `model` | the model with its real numbers, forwards and backwards; `stage:'two'`; `lit` fades the rest; `parts:true` marks where each part of the course lives; `show:'forward'`; any x, W, y, step |
| `blocks`, `matrix`, `heat` | matrices with values and signs between them (wraps on a narrow screen), one matrix with highlighted cells or rows, a large matrix as colour |
| `strip`, `courseMap`, `place(lesson)` | the one-line strip, the map grouped by part (pass `href` and `time`), the header text "Part 2, Learning: lesson 5 of 22" |
| `plane` | vectors, points, lines, right angles, angles, shapes, and where a matrix sends the grid; labels avoid each other (up to about 25 points; beyond that a label can land nearer another point) |
| `plot` | curves with axes (log too), points, tangents, areas, dashed reference lines |
| `bars` | one or more distributions over the same words |

Step text and captions go in HTML beside the figure. `demo.html` (not published) shows everything; open it from disk.

**In Python**, a lesson's exercise can start from `from model import *` in this folder; the grown weights are `np.load('~/kb_data/math/world/ckpt/grown_seed0.npz')` (expand the `~`), keys `E`, `W1`, `W2` and the starting values `E_start`, `W1_start`, `W2_start`. `prepare.load()['held']` gives the held-out contexts, words and story numbers. **`forward`, `losses`, `backward` and `update` run unchanged on both sizes**; the grown model only adds `embed` in front.

## Files and commands
| File | What |
|---|---|
| `model.py` | the reference: one model, any size, NumPy float64; the world's constants |
| `twin_torch.py` | the PyTorch twin: autograd, no gradient written by hand |
| `world.js` | the browser engine, written separately; `MW.numbers()` gives the same keys |
| `by_hand.py`, `build_numbers.py` | every canonical number, each with how it was obtained, into `numbers.json`, `grown_fig.js`, `runs/held_out_by_story.json` |
| `prepare.py`, `train.py`, `train_all.sh` | text to word numbers; one training run; all eleven |
| `check_world.py`, `check_draw.mjs` | the two checks below |
| `runs/` | logs with loss curves, data facts, vocabulary, held-out loss by story |

CPU only. Environment, outside the repo (never the shared `.venv`): `uv venv ~/kb_data/math/venv --python 3.12`, then `VIRTUAL_ENV=~/kb_data/math/venv uv pip install torch==2.15.0 numpy==2.5.5 scipy==1.18.1 sympy==1.14.0`. Node 20 with the puppeteer of `html_utils`. From this folder, with `P=~/kb_data/math/venv/bin/python` and `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=8`:

| Step | Command | Time (rough) |
|---|---|---|
| data | `$P prepare.py` | 20 s |
| ten models and the repeat | `bash train_all.sh` | 22 min |
| numbers | `$P build_numbers.py` | 2 min |
| check the numbers | `$P check_world.py` | 1 min |
| check the drawings | `node check_draw.mjs [folder for screenshots]` | 20 s |

`check_world.py`: `numbers.json`, NumPy and world.js agree on every by-hand key and PyTorch on every key a library can compute, to 1e-11; NumPy equals PyTorch on the grown model's losses, all its gradient entries and five updates; finite differences agree; saved losses and weight hashes match the logs; the repeated run gave the same weights. Weights are bit for bit the same only on the same machine type, torch version and 8 threads; the by-hand numbers are the same everywhere.
