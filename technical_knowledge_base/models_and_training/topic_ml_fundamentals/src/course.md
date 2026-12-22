# ML fundamentals: course plan

Approved by Khalid on 2026-12-22. Level: from zero, for an AI engineer who trains models in PyTorch. Goals: build it in code, know the internals, judge and debug, answer interview questions. Evidence: CPU runs; a GPU job only if a lesson truly needs one, under the bench lock, behind the other session. Old pages are reused, restructured, retitled, split or retired; nothing true is lost (ledger). Each lesson publishes after at most six review rounds and a final polish; his own reading decides reworks.

**Spine:** learn a rule from examples that works on examples nobody has seen.
**World:** one support inbox ([world/README.md](world/README.md)). Messages arrive at a small online shop; for each the course asks: is it urgent, how long will it take, which one first? The inbox is simulated with a known rule, so every model can be compared with the best score possible. Real datasets are guests where the toy cannot show the point.

| # | Page (folder) | The question it answers | World stage | Slogan | Path |
|---|---|---|---|---|---|
| **Part 1** | **Learning from examples** | How does a machine learn a rule, and how do you know it did? | | | |
| 0 | Topic: ml-fundamentals (root, rebuilt) | What does it mean to learn from examples? | the eight messages by hand, then the inbox | "Learning is doing well on what you have not seen." | core |
| 1 | Linear and logistic regression (new: linear_and_logistic_regression) | How do you draw the best line, for a number and for a yes or no? | minutes to solve; urgent or not | "Weigh the clues, add them up; for a yes or no, squash the sum." | core |
| 2 | Overfitting and honest splits (new: overfitting_and_honest_splits) | Will it work on new messages? | the same inbox with few messages and flexible models; a leak | "Keep some data the model never sees, and look at it once." | core |
| 3 | Evaluation metrics (evaluation_metrics) | Is it good enough to use? | few messages are urgent; a queue in order | "Choose the number that hurts when the users hurt." | core |
| 4 | Loss functions (loss_functions) | Which mistakes should hurt most? | one absurd solving time; a wrong label | "The loss says what a mistake costs; the model does the rest." | core |
| **Part 2** | **Tables, and data without labels** | What if a line is not enough, or nobody marked the answers? | | | |
| 5 | Trees, forests and boosting (classical_ml, retitled) | Why do yes/no questions beat lines on tables? | the clue that only matters for new customers | "Ask simple questions; let many trees vote or correct each other." | core |
| 6 | Without labels: neighbours, clusters and fewer dimensions (new: without_labels) | What can you find when nobody marked the answers? | what kinds of messages come in; a strange one | "Near things are alike, if near is measured well." | core |
| **Part 3** | **Neural networks that train** | How do you build a deep model, and make it learn? | | | |
| 7 | From a line to a network: hidden layers and activations (activation_functions) | What does a hidden layer add? | waiting means the opposite for new and regular customers | "Bend, then add: enough bends make any shape." | core |
| 8 | Initialisation and normalisation (normalisation_and_initialisation) | How does a signal survive many layers? | the network made deep | "Keep sizes near one, messages apart, and steps small." | core |
| 9 | Optimisers and learning-rate schedules (optimisers_and_learning_rate_schedulers) | How do you take better steps? | the deep network, many optimisers | "Give every weight a step that fits it, and make all steps smaller at the end." | core |
| 10 | Regularisation (regularisation) | How do you stop a model from memorising? | few labelled messages, big network | "Make memorising hard, or stop in time." | core |
| 11 | Why won't it learn? Debugging a training run (new: debugging_training) | A run went wrong: how do you find out why? | six broken runs of the inbox network | "Make it fail small, then change one thing." | core |
| **Part 4** | **Learning what to look at** | What if the inputs are pictures, words or unlabelled? | | | |
| 12 | Convolutional networks (new: convolutional_networks) | How do you read an image? | the photo of a parcel: torn or not? | "One small detector, tried everywhere." | wider |
| 13 | Sequence models before the transformer (sequence_models_pre_transformer) | How do you read word by word, and why did attention win? | "not urgent": the words in order | "Carry a summary forward; then learn to look back." | wider |
| 14 | Labels for free: pairs, embeddings and self-supervised learning (contrastive_and_self_supervised_learning) | How do you learn from data without labels at scale? | two messages about the same problem | "Pull partners together, push strangers apart." | wider |
| 15 | ML fundamentals: the map (new: the_map_of_ml, read last) | Which method fits this problem, and what do real models use? | everything side by side | (reference page) | core |

16 lessons: 13 core, 3 wider (12, 13, 14). No core lesson needs a wider one.

## What every lesson does
- The header names its part and place, and the strip of the four parts sits under it (as in the Math course). The first lesson of a part opens with what the part is for; the last closes with the part's recap and one skippable combined problem.
- Opens with a puzzle on the inbox; one core idea per section, defined first; numbers before formula, formula before the general statement; "In a real system" boxes tie it to an AI engineer's work, LLMs included; code he can run (NumPy or PyTorch first, then the library call), with real output; interview questions, closed; a summary for later.
- Reading at most 35 minutes. Old dense material goes to the Advanced tab, whole.
- Maths is linked to the Math course, restated in one clause, never taught again.

## The lessons
0. **Root.** Feature, label, model, prediction, loss, training, held-out data. By hand on the eight messages: guess urgent from two numbers with a rule made by eye, count the mistakes, let the machine move the line. A lookup table gets every old message right and is useless on a new one: that is why held-out data exists. Kinds of learning in one table (number, yes or no, many classes, order, no labels, self-made labels), each with an LLM example. Then the map of the four parts. Light: 25 minutes at most. The old root's Reading material (one training step in seven moments, the four threads, defaults across models) goes to 11 and 15; until they publish it stays in the root's Advanced and other tabs with its anchors.
1. **Lines.** One feature then several; the best line for minutes by hand on four messages (squared error, the normal equations linked to Math 7); reading a weight (units, "all else equal", two clues that say the same thing); a feature that is a word (one-hot); scaling; logistic: score, sigmoid, cross-entropy, the boundary; softmax as its many-class form; what a line cannot do. Takes linear and logistic regression and naive Bayes from classical_ml 1. "Your output head is logistic regression on learned features."
2. **Honest splits.** Training error against held-out error as the model gets more flexible (measured); underfitting and overfitting; bias and variance by retraining on fresh inboxes, not by formula first; train, validation, test and why the test set is opened once; cross-validation; learning curves (more data or a better model?); leakage: a clue from the future, the same customer on both sides, scaling before splitting; splits by time and by group; benchmark contamination as the LLM form. Takes bias and variance and double descent from regularisation (double descent in an aside).
3. **Metrics.** Reuse. Accuracy fails when few messages are urgent; the table of four counts; precision, recall, F1; threshold and cost; ROC and PR; calibration (short, Math 13 owns it); regression metrics; ranked lists (which message first). Text metrics and perplexity go to Advanced. Measurement pages own LLM evaluation.
4. **Losses.** Reuse. The loss is the cost of a mistake; squared, absolute, Huber on the absurd solving time (mean against median); cross-entropy and what its slope does; imbalance: weights and focal; label smoothing on wrong labels; margins; ranking losses short. Math 13 owns why losses are likelihoods, Math 14 the KL. Specialist losses stay in Advanced.
5. **Trees.** Reuse of classical_ml. One question by hand (impurity on the eight messages); growing and stopping; one tree is jumpy; bagging and forests; boosting by hand on residuals, two rounds; what gradient boosting libraries add; the knobs that matter; trees against networks on tables, with the evidence; feature importance and its traps; SVM in Advanced; hyperparameter search in short.
6. **Without labels.** New, from classical_ml 6 to 9. Distance and scaling; k nearest neighbours (and vector search as the same idea); k-means by hand, choosing k, when it fails; Gaussian mixtures in a clause (Math 20); PCA as the best flat view (Math 9 linked); t-SNE and UMAP: how to read them and not; anomaly detection. Everything ends in embeddings of text.
7. **Networks.** Waiting means the opposite for new and regular customers: no line can do it (four points by hand); one hidden layer of ReLU units solves it, worked by hand; what each unit draws; depth against width; why a nonlinearity must be there; sigmoid, tanh and saturation; ReLU, dead units, GELU, SiLU; gated units (SwiGLU) and what LLMs use. The backward pass is Math 5's. The Activation atlas stays.
8. **Signals.** The network made 20 layers deep: the numbers die or explode, measured layer by layer; variance through one layer by hand; Xavier, He; scaling the inputs; BatchNorm, LayerNorm, RMSNorm on one small table; residual connections; which goes where. Transformer placement (pre-norm, post-norm) belongs to LLM architecture: link.
9. **Steps.** From momentum (Math 10, one clause) to per-weight steps: Adam by hand for three steps; AdamW; Muon and the rest in short, with the evidence; learning-rate schedules, warmup; batch size and learning rate; how to pick a learning rate. The optimiser race stays.
10. **Regularisation.** Weight decay, L1, dropout, augmentation, early stopping, more data; each measured on the same small inbox; what networks that memorise everything do; what large models still use. Bias and variance is lesson 2's now.
11. **Debugging.** A method: check the data, a baseline, overfit one batch, compare the first loss with ln(classes), read curves, change one thing. Six broken runs to diagnose (learning rate, unshuffled or mislabelled data, missing zero_grad, loss on the wrong axis, saturated or dead units, leak that looks too good). Takes the root's Training lab, When training goes wrong and the loss-curve gallery. LLM run charts belong to Reading a training run (LLM training 2): link.
12. **Images.** A picture is a table of numbers; a fully connected layer forgets what is next to what; one filter by hand on a 6 x 6 photo; sharing weights; channels, stride, padding, pooling, output sizes and parameter counts; receptive field; a small network trained on the parcel photos and shown a shifted tear; what the filters learned; ResNet as the idea that made depth work; transfer learning in code; when a vision transformer is used instead (vision encoders own it).
13. **Sequences.** Reuse. Why a bag of words fails; recurrence by hand; gradient through time; LSTM gates; seq2seq, the bottleneck and the first attention; word vectors; why the transformer replaced them, link to LLM architecture. WaveNet and details in Advanced.
14. **Contrastive.** Reuse. Pairs from the data itself; InfoNCE by hand on a batch of four (its bound is Math 15's); temperature; negatives and batch size; collapse and how methods without negatives avoid it; masking; CLIP and text embeddings as the same loss; fine-tune or probe.
15. **The map.** Which method for which problem (data type, size, labels); the course on one page; symptom to lesson; defaults across landmark models (from the root); the seven moments of a training step and the four threads; interview questions across the course.

## Boundaries
Math owns: gradients, backprop, gradient descent and momentum, likelihood, KL, calibration, error bars and tests, InfoNCE's bound, PCA's algebra. LLM training 1 and 2 own the LLM step and its curves. LLM architecture (being rebuilt by another session: never edit it) owns attention, transformer blocks and where norms sit. Measurement owns LLM evaluation. Embedding models and Vision encoders own their models.

## Prerequisites (pages.json)
0 needs Topic: math (lesson 0 only); 1 needs 0 and Math 4 and 7; 2 needs 1; 3 needs 2; 4 needs 3 and Math 13; 5 needs 4; 6 needs 2; 7 needs 1 and Math 5; 8 needs 7; 9 needs 8 and Math 10; 10 needs 9 and 2; 11 needs 10; 12 needs 8; 13 needs 8; 14 needs 4 and 7; 15 needs 5, 6 and 11.

## Order of work
1. The world, built by one agent, its by-hand numbers recomputed by the lead.
2. Pilot: lessons 0 and 1. Then about four lessons at a time, published as they pass.
3. Lesson 15 and the root's trimming last, then the wiring pass.
