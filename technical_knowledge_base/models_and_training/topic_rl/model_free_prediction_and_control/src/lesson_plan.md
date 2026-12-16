# Lesson 3: Model-free prediction and control (lesson plan, 2026-12-16)

Course: `../../src/course.md`, row 3. World: `../../src/world/README.md`, stage 3 (the hidden model: the slippery floor with P not given) for Part 1 and stage 4 (the cliff) for Part 2. Every number below is from `numbers.json`, from the world engine run live on the page, or from `src/lesson_numbers.mjs` (which runs the same engine); `src/check_lesson.mjs` checks the prose numbers against the engine. One page, two parts (Part 1 prediction, Part 2 control), each with its own recap: the split of Silver's lectures 4 and 5.

## Opening
- Last lessons: lesson 0 (the room, a value is the average return from a cell, Q is a lookup, V needs the model to pick a move); lesson 1 (the step size alpha in new = old + alpha (target - old); epsilon-greedy); lesson 2 (with the model, the Bellman expectation equation, sweeps, policy iteration, GPI; the slippery floor, 0.8 / 0.1 / 0.1).
- What that could not do: DP reads P from the rulebook. Stage 3 keeps the slippery floor but hides its rulebook: the agent sees the cells it walks through and the rewards, nothing else.
- Question: "The map is hidden: how do you learn values, then good behaviour, from walking alone?" Shown as the backup at a1 that DP computed with 0.8 / 0.1 / 0.1, with those numbers now unknown.
- End: estimate a policy's values from walks by Monte Carlo and TD, by hand; find a good policy with SARSA and Q-learning on the cliff and say why they find different paths; know what on-policy, off-policy and importance sampling mean, and where each appears in LLM training.
- The 9 core ideas (Part 1: Monte Carlo prediction; Temporal-difference learning, TD(0); Bias and variance; n-step TD and TD(lambda). Part 2: Model-free control; SARSA; Q-learning; On-policy and off-policy learning; Importance sampling).
- You need: lessons 0, 1, 2.

## Part 1: prediction (a fixed policy, the route policy "right, then down in column d", on the slippery floor with the model hidden; gamma 1; alpha 0.1; V starts at 0)
### 1. Monte Carlo prediction
- Question: lesson 0 averaged walks from a1. Can every cell learn from the same walks?
- Worked: episode 1 a1 b1 c1 d1 d2 d3 d4, returns -6 ... -1, every visited cell moves 10% towards its return: a1 -0.6, b1 -0.5, ..., d3 -0.1. Episode 2 slips up at b1 (b1 visited twice, returns -6 and -5): b1 -0.5 -> -1.05 -> -1.445; a1 -0.6 -> -1.24. After 5: a1 -3.09, d1 -2.41; true a1 -7.52 (computed with the model, for checking only).
- Plain: every cell the episode visited moves towards the return that followed it, once the episode has ended. Constant alpha from 0 is slow: the plain average of a1's five returns (-6, -7, -7, -8, -9) is -7.4.
- Formula: V(S_t) <- V(S_t) + alpha (G_t - V(S_t)); alpha re-defined.
- Wrong idea: MC can update as it walks (G_t needs every reward to the end).
- Check: V(d2) after episode 1 (-0.2).
- In an LLM: GRPO scores every token of an answer with the answer's final reward: a Monte Carlo return.

### 2. Temporal-difference learning, TD(0)
- Question: can we learn before the end? The Bellman equation says V(s) = average of R + gamma V(s'); one real step is one sample of that.
- Guest: Driving Home (S&B Example 6.1): predictions 30, 40, 35, 40, 43, 43; MC pulls each to 43, TD to the next prediction.
- Worked: episode 1 with V = 0: every target is -1 + 0, all six cells to -0.1; episode 2: a1 target -1 + V(b1) = -1.1, a1 -0.1 -> -0.2; b1 twice. After 5: a1 -0.52, d1 -0.85.
- "So MC updates every state the episode touched and TD only one per step?" Said in those words, with the picture: yes, and why TD's values lag (information moves back one cell per visit).
- Slogan "TD updates a guess towards a guess". Formula with TD target and TD error; numbers plugged. Map: a regression label behind a stop-gradient, except the label moves.
- Wrong idea: learning a guess from a guess cannot work (it converges in the table case: each target holds one real reward). Why aside closed.
- Check: V(d3) after episode 1 (-0.1).
- In an LLM: PPO's critic learns targets built from its own next estimate.

### 3. Bias and variance
- Question: which target is better?
- Worked: at a1, the MC target (a return) has standard deviation 1.82 (exact, from the model); the TD target with the true values takes -7.40 (0.8), -8.52 (0.1), -7.49 (0.1): mean -7.52, standard deviation 0.33. With the guesses after episode 1 the TD target is -1.1: biased. After 100 more episodes: V(a1) MC -8.06, TD -5.79 (continuing from the five walks).
- Plain: MC unbiased, noisy; TD low-noise, biased by its guesses until they are right. TD learns mid-episode and in tasks that never end.
- Wrong idea: TD is always better.
- Check: which estimate of a1 after 100 episodes is closer, and why.

### 4. n-step TD and TD(lambda)
- Question: something between one real reward and all of them?
- Worked: episode 1 at a1 with the true values: G(1) -7.40, G(2) -7.29, G(3) -7.20, G(4) -6.81, G(5) -6.41, G(6) = return -6. Lambda 0.5: weights 0.5, 0.25, 0.125, 0.0625, 0.03125, and 0.03125 left for the return: -7.24. Slider widget. 2-step TD after 5 episodes: a1 -1.00.
- "Is this TD(lambda)?": the lambda-return is the target TD(lambda) moves values towards; the online algorithm uses eligibility traces (Advanced); TD(0) is lambda = 0; GAE in PPO is the same dial.
- Wrong idea: more real rewards is always better (the middle of the dial usually wins; Advanced lab).
- Part 1 recap.

## Part 2: control (the cliff, stage 4: 6 x 4, start a4, goal f4, cliff b4 to e4, -100 and back to a4, -1 per move, deterministic; epsilon 0.1, alpha 0.5, gamma 1, Q starts at 0)
### 5. Model-free control
- Question: with V, picking a move needs P (lesson 0 and lesson 2's improvement). So learn Q. And a greedy agent stops trying moves (lesson 1's greedy door: stuck in 1,077 of 2,000 runs): epsilon-greedy.
- GPI with Q: evaluate by TD on Q at every step, improve by epsilon-greedy on the latest Q.
- Worked: epsilon 0.1, four moves: greedy move 0.925, each other 0.025.
- Wrong idea: learn V and pick the best neighbour (needs where moves land; the slip).

### 6. SARSA
- Worked: Q starts at the cliff's optimal values (computed with the model, as if already learned): Q(b3, right) = -5, Q(c3, .) up -6, down -107, left -6, right -4. Transition b3 -> right -> c3, R = -1; epsilon-greedy picks A' = down (0.025). SARSA target -1 + (-107) = -108; Q(b3, right) -5 -> -56.5.
- Formula; name from S, A, R, S', A'.
- Wrong idea: SARSA's -56.5 is an error (it is the risk its own exploration carries).

### 7. Q-learning
- Worked: same transition, target -1 + max = -5: unchanged. Then 500 episodes x 100 runs: Q-learning: edge path in all 100, -23.2 per episode over the last 100, 0.15 falls per episode; acting epsilon-greedily on the optimal Q is worth -22.60 exactly. SARSA: row 1 in 72 runs, row 2 in 18, row 3 in 1, loops 9; -18.2, 0.05 falls.
- Slogan "SARSA learns about what it does; Q-learning about what it would do if greedy." Q-learning is sampled value iteration.
- In an LLM: a max over about 128,000 tokens per prefix; standard LLM RL learns the policy instead.

### 8. On-policy and off-policy learning
- Behaviour policy, target policy; SARSA on, Q-learning off; why off-policy matters; wrong idea: off-policy = offline.

### 9. Importance sampling
- Worked: the cliff, target = greedy edge path, behaviour = epsilon-greedy: each greedy move 0.925, ratio 1/0.925 = 1.08 per move; the 7-move path is followed with probability 0.579 and weighted 1.73; average weighted return 0.579 x 1.73 x (-7) = -7 = V_pi(a4). Uniform behaviour: 1 in 16,384 episodes, weight 16,384.
- Formula; transition probabilities cancel (closed aside). PPO's ratio is the one-step case.
- Wrong idea: Q-learning needs importance sampling.
- Part 2 recap.

## Summary for later
You can now; one sentence; slogans; formulas; table (MC, TD(0), n-step / TD(lambda), SARSA, Q-learning; target, when it updates, which states, bias and variance, on/off-policy, the world's numbers); the 9 core ideas with definitions; new terms; the GPI picture with this lesson's swaps; still broken: a table cannot generalise (stage 5, lesson 4).

## Advanced (the old Reading, true and useful but not core)
A1 every method in one table; A2 MC and TD on the random walk (lab, batch, AB example, first and every visit, history); A3 the dial (n-step, traces, GAE, 19-state lab); A4 control (GLIE, MC control); A5 SARSA, Expected SARSA, Q-learning (calculator, four learners, cliff lab, convergence, which path SARSA learns); A6 maximisation bias and Double Q-learning; A7 off-policy Monte Carlo (ordinary and weighted, blackjack, infinite variance); A8 function approximation and the deadly triad (taught in lesson 4); A9 the map; A10 misconceptions and provenance.

## Terms and symbols (where shown, named, defined)
model (opening, recalled from lesson 2), model-free (opening), prediction and control (Part headers), episode, return G_t, alpha, gamma, V_pi, Monte Carlo prediction, every-visit / first-visit, TD target, TD error delta, bootstrapping, bias, variance, n-step return, lambda-return, TD(lambda), eligibility trace (one clause, Advanced), Q(s, a), epsilon-greedy, GPI, SARSA, A', Q-learning, behaviour policy b, target policy pi, on-policy, off-policy, importance sampling ratio rho, coverage. Full list with the defining phrases: `terms.json`.
