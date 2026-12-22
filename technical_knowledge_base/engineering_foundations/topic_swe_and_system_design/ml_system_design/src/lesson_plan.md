# Lesson 13 plan: ML system design, putting models in products

Course plan row 13 (`../../src/course.md`). Question: what changes when the slow, expensive dependency is a model?
Slogan: "The model is a dependency with a bill attached."
Prerequisites: lesson 12 (observability), lesson 6 (the plan of 30 GPUs), lesson 0 of the inference course; recalled in a clause: lesson 11 (deadline, breaker, canary). Next: lesson 14 (case studies).

## World
One app, two features. (a) Flag a conversation that needs a person: a logistic regression on four features, trained from the app's Postgres, served by a small FastAPI service. Conversations and labels are synthetic (seeded). (b) The reply: a language model at a provider, played by the course's model stub. One workload for money: lesson 6's message, 512 tokens in and 256 out. One provider's prices (`data/prices.json`).
Opening puzzle: model B wins the test on past conversations and loses in the app.

## Sections (question / worked instance / wrong idea)
1. The decision and its costs: what does a mistake cost? $2 a look, $10 a miss; nobody, everybody, the rule. Wrong: best accuracy.
2. Training-serving skew: why does the same model decide differently in the app? One conversation, 4 messages or 7 rows.
3. The feedback loop and drift: which conversations does the model learn from? A billing bug in week 4; 2% random looks. Wrong: no complaint means "no".
4. Offline score, online result: why did the better model lose? Leakage; shadow, canary, A/B test. Closes the puzzle.
5. Fallback: what does the user see when the provider is down? Refuses, hangs, breaks off; with and without a second provider.
6. Cost per reply: tokens times price; provider against own GPUs; tokens, not messages.
7. Prompt caching: the time first or last; then the smaller model and the router.
8. The design ladder: each step because a named test failed. Wrong: fine-tune facts in.
Summary: both designs on one page, as in an interview; ideas; puzzle answered; terms; next lesson 14.

## Left out of the main line, and where it is
Runs A1; metric ladder A2; feature stores A3; four gaps and rollout machinery A4; batch, online, streaming, latency budget A5; hidden loops and monitoring A6; second budget A7; gateway, tenants, caches, failure table A8; interview method A9; Cost-quality lab in its own tab.
