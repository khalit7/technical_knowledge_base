# Lesson 6 plan: Model-based RL and planning (2026-12-16 course)

Course row (`../../src/course.md`): "If you can learn or are given the rules, how do you think ahead before acting?" World: stage 2, the slippery floor (0.8 intended, 0.1 each perpendicular way, -1 per move, gamma 1), with a model learned from walks; guests: board games, in words only (Advanced keeps tic-tac-toe). Slogan: "Plan in your head, act in the world." Silver Lecture 8; Sutton and Barto chapter 8.

Every number below comes from `src/lesson_numbers.mjs` (the course engine `world.js` plus this lesson's `parts/22_js_l6_engine.js`, written to `src/lesson_numbers.json`); seeds: model walks rng(hs(6, 3, run)), Dyna real moves hs(6, 1, run), planning draws hs(6, 2, run), MCTS hs(6, 4, run).

## Opening
- Last lessons: lessons 3 to 5 learn only from real moves (model-free). Lesson 2 planned with the rules given. Lesson 5's "still broken": after 500 episodes on a five-cell corridor REINFORCE still averaged 4.75 of a possible 6.
- The failure, on the slippery room: Q-learning (lesson 3; epsilon 0.1, alpha 0.1, Q from 0) after 30 episodes still takes 26.9 moves per episode on average over episodes 21 to 30 (best possible: 7.40 on average), and its estimate of a1 is -2.62 against the true -7.40. It has tried every move from every cell many times; it just used each move once.
- Question: can the agent learn the rules of the room from its own walks, and then think ahead with them, so that it needs far fewer real moves?
- At the end: build a model by counting, run Dyna-Q, search a tree by hand at c1, read MCTS's four phases, say what AlphaZero trains on, and say why a planner's predictions are hopeful.
- Core ideas (6): model-based RL; Dyna-Q; forward search; Monte Carlo tree search; AlphaZero; model error.

## 1. Model-based RL: can the agent learn the rules from its walks?
- Definition box; worked: right from a1 counted over 3, 10 and 100 random walks (7 tries: b1 6, a2 1, a1 0; 16 tries: b1 11, a2 3, a1 2; 187: 150, 15, 22); true 0.8, 0.1, 0.1. Coverage: 50 of 60 pairs after 3 walks (128 moves), all 60 after 10 (372 moves).
- Formula: P-hat = N(s, a, s') / N(s, a); R-hat = average reward. Map: supervised learning (classifier from (s, a) to s'; counts = the maximum-likelihood answer).
- Wrong idea: "model" = a neural network, "model-based" = learned. Check: chance of no slip-up in 7 tries, 0.9^7 = 0.48.
- In an LLM: the transition is known; RLHF's reward model is a learned R only, used as a reward by PPO, never planned with.

## 2. Dyna-Q: rehearse between real moves
- Definition; worked: run 0, n = 5, first real move of episode 3 (a1 right to b1: -1.46 to -1.52) and its five planning updates, each with its numbers. Slogan here.
- Chart (100 runs): moves in the first 10 episodes 475, 276, 197 for n = 0, 5, 50; episodes 21 to 30: 26.9, 9.9, 8.3 per episode; estimate of a1 after 30 episodes -2.62, -4.59, -7.09 (true -7.40). Price: 51 updates per real move at n = 50.
- Q from 0 is optimistic (lesson 1). Background planning named. Code: `src/dyna_room.py` with its output.
- Wrong idea: planning adds information. Aside: Dyna against experience replay (lesson 4). Check: what planning does for a cell never visited.

## 3. Forward search: think ahead from where you stand
- Definition (and decision-time planning). Guess h = the dry room's values. Worked at c1, depth 1, all 12 leaves: right -4.1, down -4.2, up -5.0, left -5.7: picks right; the truth is down (Q* -5.18 against -5.25).
- Depth table 1 to 6: down wins from depth 3 (1,728 leaves); leaves 12^d (245,268 at 5: some lines reach d4 early).
- Wrong idea: search makes values unnecessary (guess 0 everywhere: every 3-move line scores -3). Check: is -4.61 the true value of c1?

## 4. Monte Carlo tree search
- Definition; each node a bandit with UCB (lesson 1, c = 2). Worked at c1 with the real rules sampled and new nodes valued by h: simulations 1 to 4, 5, then 6 in four phases (selection R then up at d1, expansion, evaluation -3, backup -4 and -5); visits after 10, 50, 200 (32, 89, 14, 65; 199 nodes); decision: most visited. 200 runs: down most visited in 158 (79%), 172 of 200 with 2,000 simulations.
- Aside: why the averages sit below Q*; rollouts (random policy's V(c1) = -54.29, lesson 2).
- In an LLM: test-time search. Wrong idea: pick the best average. Check: which move got fewest simulations.

## 5. AlphaZero
- Definition; worked: the search's visit shares at c1 (0.16, 0.445, 0.07, 0.325) as the policy target, cross-entropy against a uniform policy log 4 = 1.386; v trained on the return z. PUCT in words; GPI: search improves, the network imitates. Results in words, budgets in Advanced A7.
- In an LLM: best-of-N with a verifier (route bridge: 0.044 alone, 0.514 best of 16, 0.944 best of 64); training on the best answers is AlphaZero's loop (lesson 8). Wrong idea: search only at play time. Check: why visit counts and not the played move.

## 6. Model error
- Definition (exploitation, compounding). Worked: plan in the 3-walk model (value iteration, untried pairs planned as "stay, -1"): believes a1 -6.42, really -8.53 (ties split evenly) (V* -7.40); at a4 the plan walks down into the wall: right never tried, down tried twice and slipped once to b4. 100 models: 3 walks -6.51 against -9.65 (hopeful in 97); 10: -6.80 against -7.79 (93); 100: -7.25 against -7.45 (91).
- Compounding: the route policy's cell after t moves, model against room (total variation): 3 walks 0.20 after 1 move, 0.52 after 6; 10 walks 0.095, 0.19; 100 walks 0.027, 0.052; falls after move 6 as the walks end at d4.
- Remedies in words (more data where the plan goes, short rollouts, replanning, uncertainty, keep real experience). Wrong idea: 95% per step. In an LLM: reward hacking against a learned reward model; the KL anchor (lesson 8). Check: why the error is on the hopeful side (the max, lesson 4).

## Summary for later
You can now; one sentence; slogan; formulas; table (Dyna-Q, forward search, MCTS, AlphaZero: model, when it plans, what it produces, on the room); the six core ideas; new terms; GPI with this lesson's swap (improvement by search, evaluation by planning updates and by the network); still broken: everything here still needs to act in the world: lesson 7, offline RL, learns from a fixed log, where the max picks what the data never tried.

## Moves to Advanced
The whole old Reading tab, renumbered A1 to A14 with "Extends" lines: Figure 8.1 hero, Sutton and Barto's maze and Dyna-Q+, prioritised sweeping, tic-tac-toe MCTS and the replication, AlphaGo to EfficientZero, World Models to Dreamer, video world models, MPC, PETS, MBPO, the pendulum, when it pays, misconceptions.

## Terms and symbols (where each is shown, named, defined)
Earlier lessons, re-defined in a clause at first use: state s, action a, reward, return, gamma, policy, V, Q, V*, Q*, model P and R, planning, value iteration, greedy, epsilon-greedy, Q-learning, alpha, TD target, UCB and c, episode, optimistic start, GPI, max overestimation. New: model-based and model-free, learned model, P-hat and R-hat, simulated experience, planning update, Dyna-Q, n, background planning, decision-time planning, forward search, search tree, leaf, guess h, depth, MCTS, simulation, selection, expansion, evaluation, backup, node, rollout, prior, PUCT, self-play, AlphaZero, visit counts as the policy target, value target z, model error, model exploitation, compounding error, total variation, test-time search, best-of-N, verifier, reward hacking. All in `src/terms.json`.

Changed 2026-12-23: section 5 shows one self-played game as it is stored. Core ideas unchanged.
