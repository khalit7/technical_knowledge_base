# Lesson 17: Is the improvement real? Tests and power

- **Reader**: the maths of lessons 0 to 5, 12, 13 and 16. **Question**: a rival model scored higher: is it better? **Slogan**: "Decide the sample size before you look."
- **Opening**: twenty words, model 1.531, rival 1.337, two 95% intervals that overlap. The true gain stays closed until section 5.

| Section (core idea) | Minutes | Question | Worked instance | Wrong idea refuted |
|---|---|---|---|---|
| 1 Null hypothesis and permutation test | 3 | what would luck alone do? | the twenty gains; one, ten, 1,000, all 2^20 rounds of coins: 0.081 | |
| 2 p-value | 3 | what does 0.081 say and not say? | 200 ideas, 20 good: 9 of 25 finds are false | "5% chance that the models are equal" |
| 3 Paired difference | 3 | why do overlapping bars settle nothing? | four words; 1.134 against 0.475 | "bars overlap, so no difference" |
| 4 Paired t-test, interval for the difference | 3 | what should you report? | 1.83 standard errors; -0.028 to 0.417; four reports | "significant" answers everything |
| 5 Power and sample size | 4 | how many words before you look? | 2.802 standard errors; 24 and 135; simulated | plugging in the measured gain |
| 6 Clustered pairs | 3 | real stories? | first 20 stories; 109 sets; 32 stories | |
| 7 Many comparisons | 3 | twenty rivals? | 400 words each, true gain 0, best 0.068 | |
| 8 Peeking | 2 | may you stop when it looks good? | ten looks 20% | "almost! a few more words" |
| 9 McNemar's test | 2 | right or wrong only? | 232 against 218 | |
| 10 Reading an ablation table | 4 | which rows to believe? | tricks A and B are seeds 4 and 3 | word-level significance judges the recipe |

- Then: Build it, summary, Part 5 recap and combined problem (closed), interview questions (closed).
- **Terms and symbols**: `terms.json`. Letters: n, s, σ, t as in lesson 16; "gain" is a word, not a letter; p-value is always written out because p is the truth in this course.
- **Advanced**: lesson 16's A7 to A9 as A1 to A3 (anchors kept: `rd-s7`, `rd-s7b`, `rd-s8`, `rd-s8b`, `rd-s9`), plus letters, which test when, planned looks. **Power lab**: lesson 16's CI and test lab, power first.
