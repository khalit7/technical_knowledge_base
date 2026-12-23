# Lesson 5 plan: policy gradients and actor-critic (2026-12-16 course)

Written from `../../src/course.md` (lesson 5) and the world's stage 6 (the fog) before the Reading HTML; kept as the record of what each section had to do.

## The problem and the running world
- Problem: in the fog (stage 6, Silver's aliased gridworld) b1 and d1 look the same (UD). Any deterministic policy gets at most −1; a coin toss there gets 6 (`numbers.json`, stage6). Value-based control (lessons 3, 4) can only pick a greedy move, plus ε-noise that costs everywhere (ε-greedy 0.1: −17.18, `fog_pg.py`).
- Question: when values are the wrong thing to learn, how do you improve the policy itself from rewards, and how do you do it safely without one big step ruining it?
- One-step case on lesson 1's doors (stage 1: means 0.4, 1.0, 0.7, sd 1) so the gradient can be computed by hand before episodes.

## The 7 core ideas (in order, one section each)
1. Policy-based RL: softmax over 16 logits (4 observations x 4 moves); J(θ) = ½(V(a1) + V(e1)); gradient ascent. Figure: the fog stepper and the J(p) scan (10 − 1/p − 1/(1 − p)).
2. The policy gradient: on the doors, exact gradient π_k (r̄_k − J) = (−0.1, +0.1, 0); one try (door 2 pays 0.93) gives a noisy unbiased estimate; the log-derivative trick; the theorem with G_t; environment probabilities drop out.
3. REINFORCE: one episode of the random policy by hand (seed 25: e1 right, e1 left, d1 left, c1 down; returns 7, 8, 9, 10), the update at α = 0.1; the PyTorch loss (return-weighted cross-entropy) from `reinforce_torch.py` with its real output; the "loss" is not a performance measure (−90.14 random vs 13.03 good); 20-run curves α = 0.01 and the collapse at α = 0.03.
4. The baseline and the advantage: doors with b = J (variance 1.01 to 0.69); advantages at a1 under the random policy; fog variance 1,234 to 627; In an LLM: GRPO's group baseline on the bridge (scores 0, 0, 1, 0).
5. Actor-critic: TD error as the weight (a1 right: δ = 0.6); 3-learner curves; GPI picture; In an LLM: the critic as a value head (one plain box, no recipe).
6. GAE: backward recursion on section 3's episode with the exact critic and an untrained critic, λ in {0, 0.5, 0.95, 1}; check Â_2 = 11.7.
7. PPO: on-policy cost; ratio and surrogate; ten unclipped epochs collapse (20 of 20 to −1.01); the clip case by case; ten clipped epochs fast and stable; In an LLM: the per-token KL penalty and the reward-model score at the end.

## Changed 2026-12-23 (Khalid's reading: "present how J is calculated first, then the gradient"; "I didn't understand the PPO algorithm")
- Section 2: J(θ) = Σ π(a) r̄(a) with its numbers, then three nudges of θ (0.710, 0.690, 0.700) as the gradient, then the log-derivative trick; for episodes J(θ) = Σ p(τ) G(τ) first, then the theorem.
- Section 7, in three parts: the ratio and the clip; the PPO algorithm step by step (one iteration on a batch of seven stored moves, `ppo_walk.py`, with the rollout buffer against DQN's replay buffer and the PyTorch code); the fog experiment, now after the algorithm it runs.

## Shape
Opening "Where we are" (last lessons, what that could not do, the question, the 7 core ideas, You need). Each section: `dl-def` box first, every figure's first step states the setup, a closed "Why ...?" aside for derivations, one "Tempting, but wrong", an optional check, "So far ... Next:", a sources line. Summary: You can now, the idea in one sentence, two slogans, formulas, methods table, the 7 core ideas, new terms, still broken (lesson 6: learning a model).

## Numbers
Every number from the world engine (`../../src/world`), `fog_pg.py` (`fog_pg.json`), `reinforce_torch.py` (`reinforce_torch.out`) or a cited source. `check_numbers.py` checks the prose against them.

## The course plan's core path (course.md, lesson 5), where each item is taught
- The fog, deterministic stuck, stochastic not: section 1. One-step case first: section 2 (the doors).
- Score function and REINFORCE next to the PyTorch loss, the "loss" is not performance: sections 2 and 3.
- Baseline and advantage: section 4. Actor-critic, the TD error as the advantage: section 5. GAE as lesson 3's λ dial: section 6.
- PPO: the ratio, why big steps collapse, the clip case by case: section 7.
- In an LLM: GRPO as REINFORCE with the group mean as baseline (section 4); the per-token loss and KL penalty of RLHF (section 7); the critic as a value head (section 5). Lesson 8 owns the recipes.
- Advanced: the full proof (A2), A2C and A3C (A7), natural gradient and TRPO (A8), PPO implementation details (A9, A10), DDPG, TD3, SAC (A11 to A14).
