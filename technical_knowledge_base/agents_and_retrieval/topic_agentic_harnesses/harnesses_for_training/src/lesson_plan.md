# Lesson 20, "Training with a harness: from finch's runs to a better model": plan

**Question.** How does an agent's work become training data? **Opening case**: new-postcard, five tries, all five report success, two repair the cause.

| | core idea | shown by |
|---|---|---|
| 1 | Weights and harness: what is trained | five steps, run to run again (animation) |
| 2 | Loss mask | one whole run of 1,314 tokens in blocks, 170 with a yes |
| 3 | Learning from good runs | three sieves: 230, 188, 108, 42 |
| 4 | Environment: start, statement, box, tests that must turn green and stay green | the postcard judged, step by step (animation) |
| 5 | Reward and group | 0, 1, 0, 0, 1 around 0.4; the loss of section 2 times this number, on the recorded text run through the model again; 46 groups, 25 all equal |
| 6 | Token in, token out | one reply, 27 tokens drawn and 26 when cut again; 17 of 3,982 replies |
| 7 | Proxy | the same 230 tries before three judges |
| 8 | Transfer to another harness | Polar's four pairs; three studies that tested in a harness not used in training |

**Not here**: policy gradients (RL for LLMs), GRPO in practice (RL fine-tuning in practice), how to build a mask in code (Supervised fine-tuning), prompt injection. **Defensive**: ways to a reward without the work are named in principle, from published counts, each with what closes it; no recipe.

**Cut for length**: Agent Lightning's and Lego-RL's gains (A2), SWE-Gym's ranges (A2), a template's round trip (A3), harness search (A4 and the older page).

## Not run: a small training (decided on 25 December 2026: not run, stays a proposal)
LoRA on Qwen3.5-4B with solved runs. The question: does finch solve more after it has learnt from its own good runs, and does the refused `list_directory` call go away?
- **Data**: new tries at practice tasks only (not the 46): about 40 new practice tasks would have to be made, ten tries each; two sets, solved and clean, at most three tries for each task; token numbers recorded this time.
- **Training**: loss mask on the model's tokens, LoRA, one pass; two seeds for each set. `peft` is not installed.
- **Test**: the 46 tasks, untouched by training, 5 tries each, in the same hold as an untrained round; then the same models in a second harness (one shell tool) for transfer.
- **What could be told**: equal rounds differ by up to 9 points, so only a larger gain counts.
- **Cost**: a card of 24 GB for a good part of a day, tasks and rounds included; an estimate, not measured.
