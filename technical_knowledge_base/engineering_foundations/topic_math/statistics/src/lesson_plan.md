# Lesson 16 (Averages and error bars): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 16); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`truth.*`, `eight.*`, `grown.*`) or `out/numbers.json` written by `compute.py`; `check_numbers.py` checks the page against both.
The reader has lessons 0 to 4 and 12: mean, variance, "variances of independent things add", "a X has a² times the variance", the normal and the central limit theorem. Tests, p-values and power are lesson 17's.

## Opening
Two tests of 16 words after "cat dog cat", the same model: 1.783 and 1.470, 0.313 apart. How far can an average loss be trusted, and how many words until the second decimal? Truth known (1.658, sd 0.829), so every method can be checked.

## Sections: question / instance / wrong idea / figure / minutes
1. **Histogram, median and quantiles**: a sentence's 13 losses, sorted; then 447,290 losses. Wrong: the mean is the typical loss (58% lie below it). Stepper and histogram. 4
2. **Estimate and sampling distribution**: tests of 16 words again and again (1, 2, 10, 100, all). Wrong: the average loss is a property of the model alone. Stepper. 3
3. **Standard error**: derived on 4 words (2.75, 0.171875, 0.415), then n; slogan; law of large numbers with its rate; the puzzle's gap (one pair in three). Wrong: more data makes single losses less spread. Stepper. 4
4. **Sample standard deviation (n - 1)**: two losses, all three gaps, 0.6875 exactly. Proof in an aside. Stepper. 3
5. **Confidence interval**: built in four steps, checked on 100 tests (98) and exactly (0.950); words for the second decimal (105,644). Wrong: 95% chance that the truth is in this one. Stepper. 5
6. **Bootstrap**: test A by hand, the median of 400 real losses works, the largest fails. Wrong: more resamples are more data. Two steppers. 4
7. **Clustered data**: copies are not data; 2,199 stories; 0.0036 becomes 0.0074. Figure. 3.5
8. **Spread over seeds**: five trainings, sd 0.0020; three error bars from the same five numbers; the seeds share their test words. Wrong: a small bar over seeds means a trustworthy score. Stepper. 3
9. **Minibatch noise**: eight slopes, batches of 2, 8, 32; the grown model's whole gradient. Wrong: four times the batch, four times as good. Stepper. 3
**Build it**: 6 blocks of NumPy, checked against SciPy and PyTorch. **Summary**, **Interview questions**.

## Not on the main line
Asides: what the law of large numbers promises and what not; the proof of n - 1; why the t multiplier; the formula by story and its small correction.
Advanced: the page's first version, A0 to A13, whole, plus four short tools (quantiles and averages on a log scale, correlation, moving average, a line on log axes).
A7 to A9 (tests, power, which test, many tests) and the test half of the lab wait there for lesson 17.

## Letters
n how many numbers; σ the true standard deviation of one; s the sample's; μ the true mean; B the number of examples in a batch; t the multiplier.
