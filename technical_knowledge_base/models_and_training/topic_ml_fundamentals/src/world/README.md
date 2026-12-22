# The running world of the ML fundamentals course

Every lesson author reads this first. The plan is [../course.md](../course.md). This folder holds the world's spec, its code, its canonical numbers and the shared drawings. Quote numbers from `numbers.json`, never from memory or from an old page.

## The story
**Messages arrive in the support inbox of a small online shop. For each one: is it urgent, how long will it take, which one first?** It starts with eight messages that fit on one screen and two clues, hours waited and exclamation marks. Then come thousands of simulated messages whose rule we wrote ourselves, so every model can be compared with the best score possible; then their words, and the photos of parcels attached to them.

Why a simulated inbox: in real data nobody knows how good a model could be. Here p(urgent) is known for every message. Say this once on the root, and say "simulated" whenever a number comes from it.

## Names (they must not read as notation)
- **Messages** are named by their sender: Nadia, Omar, Lena (urgent), Victor, Rosa, Tom, Ines, Hugo (not urgent). The five new ones: Maya, Paul, Elif, Jonas, Sofia. Never "message 1" or "x₁".
- **Clues** is the course's word for features (say "features" once, at the definition, and use the standard name in headings): *hours waited*, *exclamation marks* ("marks" for short), *length*, *account age*, *order value*, *earlier messages*.
- **Customers** are *new* (account under 30 days) or *regular*. Do not write "old customer": old and new messages are the training and the held-out ones.
- **Models**: *the rule made by eye* (waited 4 hours or more), *the hand-made model* (hours + 2 marks - 8), *the first guess* and *the updated model* (one step of learning), *the best line*; on the inbox *the line* (logistic regression), *the boosted trees*, *the small network*, and *the best possible* (the rule itself). Runs are "seed 0" and so on.
- **The four times** are the four messages of 10 to 40 words; **the fifth** is the ticket left open.

## Notation, the whole course
The Math course's letters where the same thing appears (its table: topic_math/src/world/README.md).

| Symbol | Meaning | From lesson |
|---|---|---|
| x | the clues of one message, a vector | 0 |
| X | many messages, one per **row** | 1 |
| w, b | weights, one per clue; the constant | 1 |
| z = w · x + b | the score, before it becomes a probability (code: logit) | 1 |
| q = sigmoid(z) | the model's probability of urgent; softmax(z) for many classes | 1 |
| y | the target: 1 urgent, 0 not; or the minutes | 0 |
| ŷ | a predicted **number** (minutes). A predicted probability is q, never ŷ | 1 |
| L | loss, a mean over messages, in nats for probabilities | 0 |
| ln | natural log, always written ln | 1 |
| η | step size (learning rate) | 1 |
| p | the true probability, known only because the inbox is simulated | 2 |
| λ | the strength of a penalty (weight decay, ridge). The Math course writes α for ridge and keeps λ for eigenvalues: say so once in lesson 10 | 10 |
| σ, N(mean, variance) | standard deviation only; the Gaussian's second number is always the variance. The sigmoid is written out: sigmoid(z) | 2, 8 |
| h, W₁, W₂ | hidden layer after its bend, and the weights before and after it | 7 |
| T | temperature, only in z / T | 14 |

TP, FP, FN, TN are always in this order, written out at first use. "Precision" and "recall" never share a letter with p.

## How it grows, with the by-hand facts
`by_hand` keys in brackets. Everything here is exact or rounded to three decimals.

| Stage | Lessons | By-hand facts |
|---|---|---|
| **1. The eight messages** [`eight.*`] | 0, 1, 3, 5, 6 | (hours, marks): urgent Nadia (9, 2), Omar (7, 1), Lena (5, 3); not Victor (4, 0), Rosa (2, 2), Tom (1, 1), Ines (3, 1), Hugo (8, 1). Always "not urgent": 5/8 right. "Waited h hours or more" makes 5, 4, 3, 2, **1**, 2, 2, 3, 2, 3 mistakes for h = 1 to 10 |
| The hand-made model [`model.*`, `rank.*`] | 1, 3 | hours + 2 marks - 8 gives 5, 1, 3, -4, -2, -5, -3, 2; loss 0.337 (Hugo alone 2.127). At z > 0: TP 3, FP 1, FN 0, TN 4, precision 3/4, recall 1, F1 6/7, accuracy 7/8. At z > 2.5: 2, 0, 1, 5, precision 1, recall 2/3, F1 4/5, **the same accuracy with the other kind of mistake**. Order Nadia, Lena, Hugo, Omar, ...; ROC area 14/15, average precision 11/12 |
| One update [`first.*`, `updated.*`] | 1 | from hours/2 + marks - 7 (calls nothing urgent) with step 0.2: gradient (-1.888, -0.556, -0.276), new weights (0.878, 1.111, -6.945), loss 0.678 to 0.319, mistakes 3 to 1 |
| The best line [`best.*`] | 1, 4 | (0.865, 2.736, -9.361), loss 0.258. It makes **two** mistakes, Omar and Hugo: a lower loss is not fewer mistakes |
| The first question of a tree [`tree.*`] | 5 | "5 hours or more?": impurity 15/32 to 3/16, gain 9/32; sides 0 and 3/8. Entropy asks the same: 0.954 to 0.406 bits |
| Two groups [`groups.*`] | 6 | from Nadia and Tom, k-means puts Nadia, Omar, Lena, Hugo together at once; centres (7.25, 1.75) and (2.5, 1); squared distances 40 to 18.5 |
| Five new messages [`new.*`] | 0, 2, 6 | rule made by eye 3/5, hand-made model 4/5 (misses Jonas), a lookup table has no answer |
| **2. The four times** [`times.*`] | 1 | length in tens of words 1, 2, 3, 4; minutes 24, 22, 54, 60. ŷ = 14 x + 5, errors 5, -11, 7, -1; mean squared error 49, its root 7, mean absolute error 6, R² 5/6; always the mean (40): 294; median 39 |
| The fifth time [`fifth.*`] | 4 | forty words, 435 minutes. Mean 40 to 119, median 39 to 54. Squared error: 80 x - 105 (a negative time for the shortest message). Absolute error: 12 x + 12 on the four, 15 x + 9 with the fifth. Huber with 20: 20 x - 5 |
| Boosting by hand [`boost.*`] | 5 | start 40; round 1 "over twenty words" -17 / +17; round 2 "over thirty" -1 / +3; squared error 1176, 20, 8 |
| **3. The inbox** | 1 to 11 | the rule below |
| **4. The four corners** [`corners.*`] | 7 | (regular, long wait): urgent if exactly one of them. h1 = ReLU(long - regular), h2 = ReLU(regular - long), z = 2 h1 + 2 h2 - 1 gives -1, 1, 1, -1; loss 0.313 against ln 2 = 0.693 for the best line, which gets at most 3/4 right |
| **5. The words** | 6, 13, 14 | `words.named_pairs()`: eight pairs, same words, opposite answers |
| **6. The photos** [`photo.*`] | 12 | 6 × 6 with a falling tear and a label line; the filter [2 -1 -1 / -1 2 -1 / -1 -1 2] answers 6 on the tear and 0 all along the line; 10 numbers to learn against 592 |

Worth using, and worth avoiding:
- No line separates the eight: Omar (7 hours, one mark, urgent) lies between Ines (3) and Hugo (8), who also have one mark. That is why the best weights are finite.
- TP, FP, FN, TN differ in both tables, but with eight messages and one mistake **one count must be 0**, so one of precision and recall is 1. For a table without a zero use the simulated inbox. Among the first three of the ranking, precision and recall are both 2/3: do not use that cut.
- Two exact coincidences: Omar's loss (0.313) equals the loss of the corner network, because both have score 1; the squared errors of the four times sum to 196 = 14 × 14, unrelated to the slope 14.

## The inbox: the rule
```
new customer (account under 30 days):  score = -7.0 + 0.35 × hours + 1.00 × marks + 0.01 × order value
regular customer:                      score =  0.5 - 0.80 × hours                + 0.01 × order value
p(urgent) = sigmoid(score)
```
In words: a new customer gets worried as the hours pass and shouts; a regular knows the shop, so a regular who writes at once has a real emergency and one who has waited can wait. **Exclamation marks count only for new customers; waiting counts in opposite directions.** Length and earlier messages do not matter for urgency.

**Why waiting must flip, for lesson 7.** A clue that merely "counts only for new customers" gives four corners with one urgent corner, and a line separates those (checked). Only a flip makes the four corners impossible for a line. So lesson 5 may say "the clue that only counts for new customers" (marks), and lesson 7 must say "waiting means the opposite for the two kinds of customers".

`make_inbox(messages=6000, seed=0)`: about 1,600 customers, 3.7 messages each, 180 days, 17 to 20% urgent. Clues in `X` in the order of `CLUES`. Also:
| Column or option | What | For |
|---|---|---|
| `p`, `best_possible(p, y)` | the truth; the best expected accuracy and loss, and what the rule scores on these labels | all |
| `minutes` | expected 5 + 1.4 per word + the topic's own (refund +9, login -4, damaged +15, praise -6), times noise with sd one third | 1 (topic is the one-hot feature) |
| `minutes_logged` | the same with 1% of tickets left open for hours | 4 |
| `minutes_pace` | one customer in five always takes four times as long as the others | 2, the same customer on both sides |
| `characters` | says the same as length | 1 |
| `escalated` | the leak: written down after somebody had read the message | 2, 11 |
| `wrong_labels=0.2` | flips labels; the clean ones are in `urgent_true` | 4, 10 |
| `rule_change=RULE_CHANGE` | waiting counts more and more as the days pass | 2, splits by time |
| `with_products(X)` | adds "new", new × hours, new × marks: with them a line is as good as the rule | 5, 7 |
| `split_by_customer(box)` | training and held-out rows with no customer on both sides | all |

Without options only the clues drift (waits grow by about a fifth, new customers from 45% to 65%), never the rule.

**Models against the best possible** (`measured.table`: 8 seeds, a new inbox each time, about 1,780 held-out messages; mean, sd over seeds):
| | accuracy | loss | recall | precision |
|---|---|---|---|---|
| best possible | 0.905 (0.007) | 0.221 (0.017) | 0.635 | 0.790 |
| line with three made-up clues | 0.905 (0.008) | 0.224 (0.019) | 0.638 | 0.788 |
| boosted trees | 0.900 (0.007) | 0.237 (0.016) | 0.598 | 0.794 |
| random forest | 0.897 (0.011) | 0.248 (0.019) | 0.573 | 0.794 |
| small network (two layers of 32) | 0.884 (0.011) | 0.268 (0.019) | 0.572 | 0.720 |
| logistic regression | 0.838 (0.013) | 0.415 (0.018) | 0.136 | 0.759 |
| always "not urgent" | 0.822 (0.009) | 0.469 (0.014) | 0 | none |

Most of the sd is the luck of the held-out labels, shared by all models; compare on the same messages (`gaps_same_messages`). Every gap in the table has the same sign on 8 of 8 seeds in loss, and in accuracy except best possible over boosted trees (7 of 8: a model can beat the rule by luck on 1,800 messages; the expected best is 0.906 and 0.216).

## Lesson by lesson: what to use, and what the world cannot show
`measured` keys in brackets. "sd" is over seeds.
| Lesson | Use | Does not show here: bring a guest or say so |
|---|---|---|
| 0 | the eight, the five new, a lookup table | |
| 1 | the four times, one update, the best line; [`losses.minutes_weights`]: the per-word weight is 1.39 (sd 0.01) alone, 1.41 (sd 0.26) beside characters: it wobbles 20 times more | |
| 2 | [`splits`]: tree depth on 400 messages (held-out error lowest at 3 or 4 questions, 0.126, then up to 0.155 while training error falls to 0); bias and variance from 12 inboxes; learning curves; leaks: `escalated` 0.969 in the test and 0.871 in use; the same customer on both sides 23.8 minutes against 39.6, below the best possible for a stranger; rule change: 0.877 tested at random, 0.843 on the last 30 days | the default drift of the clues hardly hurts (0.910 against 0.903): use `rule_change`. The customer leak needs a model that remembers each customer's pace; it does not show on urgent. Double descent, benchmark contamination: guests |
| 3 | [`table`]; the line at threshold 1/2 finds only 14% of the urgent messages | text metrics |
| 4 | the fifth time; [`losses.absurd_times`]: squared error is 7.8 minutes too high on average; Huber (1.2 off) and absolute (1.4 off) are close; [`losses.weighting_the_rare_class`]: recall 0.13 to 0.72, precision 0.75 to 0.31, mean probability 0.18 to 0.48, so no longer a probability | **label smoothing does not help here**: with 20% wrong labels accuracy 0.849 without, 0.847 with, and a worse loss. Absolute error aims at the median, which is below the mean for these skewed times |
| 5 | the tree and the boosting by hand; [`splits.boosting_rounds`]: best at 30 to 100 rounds, then the held-out loss climbs; [`table`] | trees win here because the rule has a hard step at 30 days: say so; the evidence on real tables is a guest |
| 6 | the two groups; [`splits.nearest_25_neighbours`]: scaling helps for minutes (11.6 to 9.1) and **not** for urgent (accuracy 0.865 raw, 0.855 scaled); [`topics`]: k-means on word counts recovers problems poorly (0.44 of 8), on learned vectors exactly (1.00, with the elbow at 8); a spam message is far from everything, an odd pair of ordinary clues is not noticed | t-SNE and UMAP need a guest or the learned vectors |
| 7 | the corners; [`small.corners_solved_from_4000_random_starts`]: 2 units find a solution from 15% of random starts, 8 units from 89% (200 starts, used at first, gave 23% for 2 units: a lucky draw); [`small.width_and_bends_accuracy_loss`]: no bend 0.831, with ReLU 0.880, tanh and GELU the same, sigmoid slower | differences between ReLU, GELU and SiLU |
| 8 | [`deep.signal_size_by_layer`], ReLU after 20 layers: He 0.68, Xavier 0.0007, sd 1 about 2 × 10¹⁴, sd 0.01 zero; [`deep.twenty_layers_six_passes`]: a start that is too small never learns, He does, over 8 starts on 4 inboxes the shortcut buys the depth and LayerNorm makes it safe from any start (lesson 8 measured it; from PyTorch's default start the two tie). Zeros in `signal_size_by_layer` for sd 0.01 are rounding (values below 1e-12 are written as 0): 9e-14 at layer 10, 3e-26 at layer 20 | LayerNorm alone does not beat the plain network with He, and does not rescue the start that is too small |
| 9 | [`deep.optimisers_training_loss_after_four_passes`]: at its best step AdamW 0.288, RMSprop 0.303, momentum 0.313, plain 0.311 | two seeds, small gaps: only "a badly chosen step costs more than the choice of optimiser" is safe. Muon |
| 10 | [`small.300_messages`]: nothing 0.601 held-out loss, weight decay 0.402, dropout 0.418, early stopping 0.427, ten times the messages 0.343, boosted trees 0.303 | in accuracy the brakes gain about 1 point only: show the loss |
| 11 | [`deep.six_broken_runs_and_more`]: eleven runs with their loss curves (healthy, its plain gradient descent twin, and nine broken ones); the shuffled labels stop at the loss of "always not urgent" | loss on the wrong axis: a guest with many classes |
| 12 | the 6 × 6 photo; [`photos`]: 1,265 weights convolutional 0.991; 1,291 fully connected 0.528; 33,025 fully connected 0.772, and 0.603 once the parcel moves 3 pixels, where the convolutional one keeps 0.988 | receptive fields, ResNet, transfer: guests |
| 13 | [`words`]: a bag of words 0.673 (0.675 is the most it can expect), pairs of neighbouring words 0.898, RNN and LSTM 1.000; [`memory`]: after 40 filler words the RNN guesses, the LSTM reads 0.83 (one of three starts fails), after 80 neither | at these lengths and this size an LSTM is no cure, only better |
| 14 | [`pairs`]: right problem of eight for two wordings never paired in training: word counts 0.395, encoder 1.000; pull without push: all vectors alike (similarity 0.997 between different problems); batch 4, 16, 64 after 50 steps 0.686, 0.956, 0.994 | after pull only the ranking still works on tiny differences, so show the similarity, not the hit rate; temperature matters little |
| 15 | all tables side by side | |

Guests allowed: a real tabular dataset (5), digits or CIFAR pictures (12), real sentence embeddings (6, 14), the old pages' own runs (10, 11), GPT-2 or a small language model for the "In a real system" boxes. A guest is introduced as a guest, with its source.

## Using it in a page
In the page's `src/build.sh`, after the error box and before the page's own scripts:
```sh
WD=../../src/world   # a lesson (topic_ml_fundamentals/<lesson>/src); the root page (topic_ml_fundamentals/src) uses WD=world
for f in $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
```
Add `$WD/figures.js` (26 KB: 300 messages, eight photos, the measured curves, as `MLW_FIG`) only when the page draws them. Then, inside the page's render callback so it draws at the measured width: `MLW.draw(el,'plane',{boundary:(h,m)=>h+2*m-8,mistakes:true})`. Each function returns a string; options are listed above each one.
| Drawing | What |
|---|---|
| `strip`, `courseMap`, `place(lesson)` | the one-line strip, the map grouped by part (pass `href` and `time`; four part cards and "Read last"), the header text. The same API as `MWD` in the Math world, so the root's `make_static.mjs` works with `MLW`, `mlw-` classes and 4 + 1 cards |
| `card` | messages as cards; `hide:'label'` hides the answers |
| `plane` | two clues, messages as points, one or two models as regions given by a function; `mistakes:true` rings them |
| `network` | circles and lines with weights and values; without `layers` the corner network at `corner:0..3` |
| `filter`, `photo` | a filter on a grid with its sum and all its answers; a grey picture |
| `plot`, `bars` | curves with axes (log too), points, dashed reference lines; one or more distributions |

Colours are the template's variables only: parts 1 to 4 are `--c1` to `--c4` and always carry their number. **Inside figures: the model `--c1`, urgent `--c2` and a disc, not urgent `--c1` and a square, truth `--c3`, a second model `--c4`.** Titles, questions, slogans and "after it you can" live once, in `MLW.COURSE`; `check_draw.mjs` compares them with course.md ("after it you can" is not in the plan, it was written here). `MLW.DATA` holds the by-hand data. `demo.html` (not published) shows everything; open it from disk.

**In Python**, an exercise can start from `from inbox import *`, `from words import *`, `from photos import *`: NumPy only.

## Files and commands
| File | What |
|---|---|
| `inbox.py`, `words.py`, `photos.py` | the generators, each with its description on top |
| `by_hand.py` | every by-hand number, with how it was obtained |
| `exp_inbox.py`, `exp_words_photos.py` | the experiments behind the table above, into `runs/` |
| `build_numbers.py` | writes `numbers.json` and `figures.js` |
| `check_world.py`, `check_draw.mjs` | the two checks |

CPU only. Environment, outside the repository: `~/kb_data/mlf/venv` (Python 3.12, torch 2.16.0 CPU, scikit-learn 1.10.0, LightGBM, SciPy). From this folder, with `P=~/kb_data/mlf/venv/bin/python` and `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4`:

| Step | Command | Time (rough) |
|---|---|---|
| experiments | `$P exp_inbox.py table splits losses small deep` and `$P exp_words_photos.py words memory topics pairs photos` | 3 min |
| numbers | `$P build_numbers.py` | 2 s |
| check the numbers | `$P check_world.py` (`--again` repeats every experiment too) | 10 s (3 min) |
| check the drawings | `node check_draw.mjs [folder for screenshots]` | 20 s |
| 4,000 messages and 2,000 pairs as files | `$P words.py`, into `~/kb_data/mlf/world/` | 1 s |

`check_world.py` recomputes the by-hand numbers with scikit-learn, SciPy and PyTorch, writes the inbox's rule a second time, draws labels from it to confirm the best possible scores, and proves that the word pairs hold the same words. The by-hand numbers are the same everywhere; trained numbers repeat (to about a part in a thousand) only on the same machine type, library versions and four threads.

## Where a finished lesson replaced a number of this folder (2026-12-22)
The lessons are written; when they differ from `numbers.json`, the lesson's own runs (its `src/`) are the ones to quote.
- **Small training sets**: lesson 10 repeated them over thirty simulated shops with equal tries for every method; use its values, not `runs/small.json`.
- **Photos**: lesson 12 trains its networks with its own recipe over ten seeds (`convolutional_networks/src/compute.py`); its shares replace the ones here.
- **Words**: lesson 13's memory and copying tables come from its own search over step sizes.
- **Two groups**: the hand start ends at a squared distance of 18.5; the lowest possible for these eight messages is 17.87 (lesson 6).
- **Prices**: 45 and 5 minutes for a missed urgent message and a false alarm (lesson 3).
- `exp_inbox.py` sets the penalty with scikit-learn's older `C`; the lessons write `alpha` or λ.
