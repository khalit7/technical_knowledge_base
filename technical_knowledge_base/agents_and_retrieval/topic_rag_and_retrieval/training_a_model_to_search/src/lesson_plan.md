# Lesson plan: Training a model to search with reinforcement learning (lesson 15)

**Question**: can a small model learn, from nothing but marks for its own tries, when to search and what for?
**Slogan**: It can only choose among the things that it still tries.
**Prerequisites**: lesson 14 (the search loop, bridge questions), restated; softmax and gradients are known; GRPO is taught here on four tries, its derivation stays with the RL course.

| Section | One idea | Numbers (`runs/results.json`) |
|---|---|---|
| Start | told that it may search, a small model does worse than without a choice | |
| 1 Rollout | who wrote which token, before and after | Mount Gunnison: 115 of 1,497 tokens; .401 against .197 |
| 2 GRPO | from marks to advantages; without tags the mark is 0 | four real tries: 1.1, .5, .1, 0; average .425; one step of 18 x 8 (the nudge to .628 in an aside) |
| 3 Loss mask | surprise x advantage, over the model's own tokens | 141 against 441 tokens; surprise 49 against 813; Search-R1 .431, .343 |
| 4 Retrieval collapse | what we saw, one part of a reason, and what is not known | 13, 21, 23, 11, 6, 0%; advantage -.11 |
| 5 Coverage reward | pay for finding: one run of two | the Brisco group; +.099 and -.007 |
| 6 The deciding baseline | one search that reads as much | 13% to 59% at the second search; the 12-paragraph runs |
| 7 Reward gaming | searches after everything was found are free | 695 of 2,000; 1.39 a question |
| 8 What others needed | size of two published runs beside ours | sources opened 2026-12-24 |
| 9 Which one when | the decision | |

**Order**: the mark before the advantage, the average reward before the nudge, one whole step (made, kept, thrown away) before any result; the triumph (.441 against .197) before the check that undoes it.
**Never say** "coverage works": two runs, two outcomes, and an accident between them.
**Not here**: deriving GRPO (RL for LLMs), reading general RL curves (RL fine-tuning in practice), prompts for the loop (lesson 14).
