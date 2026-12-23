# Lesson 8 plan: Mixture of experts

Course plan: `~/kb_data/llm_architecture/review_work/decisions.md` (row 8, built from this page). Brief: `review_work/brief_l8.txt`. Running world: robin (`robin-base`, the training course), wren (5.9 M, the course's training runs), the guest Qwen2.5-0.5B (named once; this lesson's real model is OLMoE-1B-7B, a second guest). Every number comes from `src/lesson8/out/` (scripts beside it) or a cited source.

## The question
Lesson 3 ended: a feed-forward layer is a sum of rules, and more rules helped wren at every width (1.935, 1.888, 1.840, 1.804), but each doubling costs learned numbers and work for every token. Most rules are silent for any one token (10% of robin's last block wake). Can a token use only some of them?

Failure first, on the world: robin's feed-forward layers do 57% of its work per token (`robin_cost.py`). A 4x wider wren (4,096 hidden units) costs 4x the feed-forward work per token. Is there a model with the wide one's learned numbers and the narrow one's work?

## Core ideas (headings; the same numbered list in the opening and the summary). At most 3 new names a section.
1. **The mixture-of-experts layer**: many feed-forward layers, a few used per token. Def: the feed-forward layer replaced by E smaller feed-forward layers (experts) and a router that sends each token to k of them. New names: expert, mixture-of-experts layer (MoE), sparse. Worked: robin's work split (57% FFN); wren as built, wren wide, MoE wren drawn to scale (stored against used per token). Slogan: "Store many rules, run a few." Tempting wrong idea: an expert is a separate model.
2. **The router**: which experts, and how much of each. Def: a small learned table that scores every expert for a token; top-k; the chosen scores, softmaxed, weight the outputs. New names: router, top-k routing, gate weight. Worked: toy (4 experts of one unit each; units 1 and 2 are lesson 3's); "the" goes to experts 1 and 3 with 0.75 and 0.25; "dog" to 2 and 4. Formula y = Σ_{i in top-k} g_i E_i(x). Code (PyTorch, 15 lines). Tempting wrong idea: the router knows what the experts know (it learns only from what it picked). Stepper.
3. **Load balancing**: why a router left alone uses few experts. Def: keeping each expert's share of the tokens (its load) near equal. New names: load, collapse, balancing loss. Worked: wren MoE without balancing (3 seeds): load per expert per block over training (figure); with the Switch loss (3 seeds). Loss by hand: 4 experts, all tokens to one: 2.8 against 1.0. Why it collapses: the rich-get-richer loop (aside, likely; measured: the share at step 0 vs end). Code line.
4. **Balancing without a loss, finer and shared experts** (DeepSeek's three changes). New names: bias balancing (auxiliary-loss-free), fine-grained experts, shared expert. Each one paragraph plus one wren result (3 seeds) when it beats the seed spread; else say so. Sources 2408.15664, 2401.06066.
5. **Total and active parameters**: what an MoE costs. Def: total = everything stored; active = what one token computes with. New names: total parameters, active parameters. Worked: wren MoE 15.3 M total, 5.9 M active; against dense wren (same active) and dense wide wren (same total), 3 seeds each. Real models: Mixtral 47 B / 13 B, DeepSeek-V3 671 / 37, Qwen3-235B-A22B, OLMoE 6.9 / 1.3. Memory: every expert stored; a batch touches most experts; serving spreads them over GPUs (one clause, link inference).
6. **What experts do once trained** (X1). Claim: experts follow the token, not the topic. OLMoE-1B-7B on 2,000 news articles in four topics: how often two tokens get the same first-choice expert: same token, different topic; different token, same topic; different token, different topic (control). Exception: Qiu et al. 2025 (global-batch balancing gives domain experts), OLMoE paper's arXiv expert; disputed: Herbst 2026, Wang 2026. How far to trust.

## Opening
Lesson 3's one-liner and width result; robin in one clause; the guest named once; the question; what you will be able to do; the 6 core ideas; you need lessons 0 and 3 (and 2 for softmax over scores), softmax.

## Summary for later
Core ideas table with toy column; other words; you can now; what is still open: lesson 9, a fixed-size memory (attention's cost grows with the text; MoE made the feed-forward side cheap per token, but every token still reads all earlier tokens).

## Advanced
The older page whole (A0 to A10, every id kept): capacity and drops (A4), expert parallelism (A7), serving (A8), configs (A9), design questions (A10).

## Terms and symbols
Earlier lessons (re-defined in a clause): token, vector, width, block, feed-forward layer, hidden unit, key and value of a unit, hidden width, softmax, loss (nats), learned numbers (parameters), robin, wren, the guest. New: expert, mixture-of-experts layer, sparse, router, top-k, gate weight, load, collapse, balancing loss, bias balancing, fine-grained expert, shared expert, total parameters, active parameters, first-choice expert. Symbols: E (experts), k (chosen per token), x (token's vector), g_i (gate weight), E_i(x) (expert i's output), f_i and P_i (the loss), α (its weight, 0.01).
