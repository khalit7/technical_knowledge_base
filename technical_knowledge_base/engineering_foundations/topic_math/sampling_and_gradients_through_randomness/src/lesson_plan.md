# Lesson 19 (Sampling, and gradients through randomness): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 19); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` or `out/numbers.json` from `compute.py`; `check_numbers.py` checks the page against both.
The reader has lessons 0 to 5, 12 and 13. Not lesson 8 (Markov chain, long run), 10, 14 (entropy, KL), 16 (standard error) or 18: each is defined in a clause where it is used. First lesson of Part 7.

## Opening
- What Part 7 is for. Lesson 13 scored words that came; now the model speaks, and we like some of its words: reward 1 for sat, 0 otherwise.
- The puzzle: nudge sat's score by 0.01 and draw again with the same random numbers. The first 12 words are the same; of 100,000 draws 146 change. In one draw the slope is 0. Yet the average reward, q(sat), does rise. Where is the slope?

## Sections: question / instance / idea / wrong idea / figure
1. **Sampling**: how does a computer draw a word? Stack 0.665, 0.245, 0.090 from 0 to 1; 0.012 cat, 0.062 cat, 0.977 sat, 0.699 dog. Wrong: "the draw is the likeliest word". Stepper.
2. **Gumbel-max trick**: the same distribution by noise on the scores and the largest. Uniforms 0.0117, 0.0620, 0.97691 give 0.508, -0.023, 3.757: sat (NOT the word the first number gives by stacking). Why: aside (clocks). Wrong: "any noise will do" (normal noise: 0.047 for sat). Stepper.
3. **Monte Carlo estimate**: average reward by drawing. 1 of 12 = 0.083; sd 0.286; standard error 0.286 / root n. Wrong: "more possible texts need more draws". Stepper: running average in its funnel.
4. **Importance sampling**: how often does the toddler say sat, from the model's draws? Weights 0.376, 1.022, 5.554; 5.554 / 12 = 0.463 against 1/2. Fails when q rarely draws what p likes: q(sat) = 0.001 gives no sat in 1,000 draws with probability 0.37, and nothing warns. Stepper.
5. **Score-function estimator**: slope of q = q x slope of ln q, so the slope of the average is an average over draws of reward x (y - q). By hand; against (-0.060, -0.022, 0.082). "Score" here is not z. Noise 0.260 around 0.082. Wrong: "the reward needs a slope". Stepper.
6. **Baseline**: rewards 10, 10, 11 have the same slopes and noise 3.123; minus 10.09 gives 0.235. Rewards 0, 0, 1: 0.260 to 0.235, small. Aside: why any constant; the average reward is not the best constant; all three slopes 0.1090 to 0.0914. Stepper.
7. **Reparameterisation**: x = mean + sd x noise, f = x^2 at mean 1: noise 0.5 gives slope 3. Variances 30, 18, 4. Slogan. Where it fails: words, which explains the puzzle. Wrong: "always less noisy". Stepper + histograms.
8. **Gumbel-softmax**: softmax with a small T in place of the largest. Bias and noise at T = 1, 0.5, 0.1. Wrong: "small T gives the exact slope for free". Stepper.
9. **Markov chain sampling, Metropolis**: when you cannot draw at once. The habit run; then scores without the total. Wrong: "steps are as good as independent draws" (cat: 1.66 times as many). Stepper.
**Build it**: two ways to draw, weights; slopes from draws on 3 words, on the grown model's 2,000, then learning by draws; PyTorch: surrogate loss, sample against rsample. **Summary**, **what is missing** (a dice roll nobody sees), **interview**.

## Order
1 before all; 2 puts the noise outside the scores, which 8 needs; 3 gives the standard error for 5 to 8; 4 the average under another distribution; 5 needs 3 and lesson 4; 6 repairs 5; 7 the other way; 8 joins 2 and 7; 9 needs 1 and 3 only.

## Letters
q model, p truth (as in lessons 0 to 18), z scores, y one-hot, u a uniform number, n draws, b baseline, x the drawn number in section 7 (not the model's counts; said there), μ its mean, σ standard deviation, ε standard normal noise, T temperature. Gumbel noise is written "noise", because g is a gradient elsewhere. "Score" is always z; the statistics word "score" (slope of ln q) is named once.

## Advanced
Letters; A1 sampling (lesson 12's A10, anchor rd-s10); A2 averages by sampling; A3 reparameterisation (lesson 12's A11, anchor rd-s11), with many numbers at once and a live optimiser rebuilt on this lesson's own task; A4 the two estimators for the ELBO (variational page, section 5, anchor vi-s5); A5 Metropolis in general.
