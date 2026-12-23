# Lesson 12 expert review, final polish (2026-12-23)

## Errors

1. Section 2: "lesson 1's 4.1 came from another pair, robin-grpo against robin-dpo, at 1.46". Lesson 1's MDE of 4.1 comes from robin-dpo against its own seed-1 twin. Its text reads: "robin-dpo and its seed-1 twin ... paired standard error is 0.206 / √200 = 1.46 points. The MDE is 2.80 × 1.46 = 4.1 points". Its grpo-against-dpo pair also had 1.46, "by chance". So lesson 1 used the same kind of pair, and the gap from 4.4 comes from lesson 1's GPU answers against these CPU ones. Correction: "lesson 1's 4.1 came from the same twin on GPU answers (1.46)". The twin aside's "lesson 1's robin-grpo against robin-dpo had 1.46" is correct.
2. The order of events against section 1 does not hold together.
   - The timeline puts the error analysis after week 2 ("section 1's traces come from its traffic"). But week 2's gate already used the three-slice golden set (section 2: "Error analysis said what to hold"), whose capitalised slice exists because of that analysis.
   - Section 1 still says "last month's traffic", yet by week 3 robin-dpo has served about a week.
   - Correction (any one of these): say the error analysis ran on robin-dpo's pre-release traffic (a beta) before week 2; or say the phrasings came from lesson 2 and the error analysis confirmed them; or mark the order as illustrative here too.

## Doubtful but defensible

- "about 36% of unchanged releases come out inconclusive". This counts the three paired tests only. With the ending bar's 7.5% false fails, about 33% of whole releases come out inconclusive (0.925 × 0.357). Say "of the paired tests" or "about a third".
- Timeline: "From that it fixes the margins, the ending bar and the token cap". The bar and the cap do not come from the twin's noise. Say "then it fixes".
- "main reward signal (the score training optimised, from a learned reward model)": OpenAI does not say the primary signal is a learned reward model. Say "the score training optimised" only.

## Verified

- Paired rule as stated matches gate.py's verdict(): fail when the interval's upper end is below zero and the mean ≤ −m; pass when the lower end is above −m; otherwise inconclusive.
- Margins: product tolerance in principle, MDE rounded up on robin; 5 and 6 match the policy.
- Inconclusive 1 − 0.6392 − 0.0036 = 0.357, which matches gate.json. Ending bar: 0.0688 and 0.0066, either 0.0749.
- 130 stories: 17/5.25 − 1.96 = 1.28 gives n = 129.
- Closing: robin-dpo's aggregate is +41.1 and it shipped. Weeks 4 to 7 rose (+9.3, +15.1, +14.6, +21.9) and failed. "The word rule, the score every failing run raised" is true on both slices.
- Round-6 notes applied: "typical noise level", and the closing sentence is split.
- Glosses: the GPU/CPU float-order cause (lesson 2), AUC 0.641 near the best possible 0.65 and above Evidently's 0.55, lower-casing as a pipeline fix, pinning "where the provider offers" dated versions. All correct.
- "The margins manage multiple comparisons; they do not solve them" is a fair summary.
- The final scan found nothing else new.
