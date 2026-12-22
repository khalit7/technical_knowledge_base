# Lesson plan: Loss functions (lesson 4)

**Question**: one ticket that nobody closed turned a good line into nonsense. Whose fault is it, and which mistakes should hurt most?
**Slogan**: The loss says what a mistake costs; the model does the rest.
**Prerequisites**: lesson 3 (the metrics, the fifth message, prices and thresholds) and Math 13 (maximum likelihood); lesson 1 brings the line, q and the slope q - y.

| Section | One idea | Numbers |
|---|---|---|
| 1 Loss and metric | a count does not move when a weight moves a little, a loss does | hand-made model, base -8 to -10.5: mistakes 1, 1, 1, 2, 1; loss 0.337 to 0.278 to 0.343 |
| 2 Price and pull | the pull is what trains | errors 1, 7, 374, -11 under two prices |
| 3 Mean and median | squared error lands on the mean, absolute error on the median | five times; guesses 40, 54, 119 |
| 4 Outliers | one large pull tilts the whole line | 14x+5, 80x-105, 15x+9 |
| 5 Huber loss | grow, then stop growing | threshold 20: 20x-5; six inboxes with 1% open tickets |
| 6 Cross-entropy | a sure mistake keeps its full pull | score -6: two factors, 404 and 1.995 times 0.00247; nine and one alike |
| 7 Class weights | they shift the probability, like a threshold | 18 of 100, weight 5: 0.523; inbox 0.13 to 0.72 recall |
| 8 Label smoothing | a slightly unsure target | 0.9 and 0.1; no help on the inbox; guest: ImageNet with noise |
| 9 Hinge loss | stop pulling once right by a margin | Hugo -2; -1, 0, 2, 3 |
| 10 Pairwise loss | only the order | Nadia 1, Rosa 2 |
| In code | three blocks, torch | prices of three lines; probabilities against scores; what "mean" divides by |

**Closed asides**: why an absolute-error line touches two messages, which Huber threshold, focal loss, terms, the combined problem of Part 1.
**If too long**: 9, then 8, become closed asides.
**Letters**: e (real minus guess), q, y, z (score), delta. The Advanced tab keeps p and says so in its first lines.
**Conventions**: smoothing 0.2 means targets 0.9 and 0.1 (as in PyTorch's `label_smoothing`); Huber's threshold is 20 minutes by hand and scikit-learn's own (about 11 minutes) in the inbox table.
**Not here**: where losses come from (Math 13), KL (Math 14), z-loss (Advanced), preference losses (Preference tuning).
**Combined problem**: another shop, three groups of messages (Part 1: thresholds, precision and recall, the choice of loss, honest splits).
