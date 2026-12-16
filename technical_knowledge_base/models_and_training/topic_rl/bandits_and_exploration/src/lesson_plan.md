# Lesson 1: Bandits and exploration (lesson plan, 2026-12-16)

Course: `../../src/course.md`, row 1. World: `../../src/world/README.md`, "Doors": one state, the start cell a1 with three doors; door 1, 2, 3 pay a random reward, Gaussian with means 0.4, 1.0, 0.7 and standard deviation 1. Every number below is from `numbers.json` (`doors`, `bridge`), from `src/lesson_numbers.mjs` (the world engine, `src/lesson_numbers.json`) or computed live on the page by the same engine; `src/check_lesson.mjs` checks the prose against them. Runs use the canonical doors experiment's seeds, so "run 18" is run 18 of the 2,000 in `numbers.json`.

## Opening
- Last lesson (0): the room, the loop, the return, the policy as arrows, V(s) as the average return, Q(s, a) as the average return after a move; exploitation vs exploration named in one line. What it could not do: the agent never chose; we handed it a policy and averaged thousands of walks.
- This lesson: strip the room to one cell, a1, with three doors. Each opening pays a random amount; 1,000 openings; collect as much as you can. The puzzle: the first two openings of one agent: door 2 paid −0.03, door 1 paid 1.61. Which door is best? (Door 2: true mean 1.0; door 1: 0.4, the worst.) One payout misleads, and you only learn about the doors you open.
- At the end: estimate a door's value by averaging, with the update every later lesson reuses; say why always taking the best-looking door fails and measure what that costs (regret); use ε-greedy and UCB and say which pays less in the long run and why.
- Core ideas (7): the multi-armed bandit; the incremental update; the exploration-exploitation dilemma; ε-greedy; regret; optimism and UCB; contextual bandits.
- You need: lesson 0.

## 1. The multi-armed bandit: three doors, one room
- Question: what exactly is the problem, and what is a door "worth"?
- Worked instance: the doors' payout curves (three normal curves, means 0.4, 1.0, 0.7, sd 1: they overlap heavily); run 18's first two payouts drawn on them (door 2: −0.03, door 1: 1.61).
- Plain: each opening is a one-step episode: you open a door, you are paid, you are back in a1. A door's value q(a) is its average payout (lesson 0's Q with one state and one step). The agent does not know q; it keeps an estimate Q(a), the average of the payouts it has seen from door a, and a count N(a).
- Named: multi-armed bandit (k-armed; slot machine "one-armed bandit"), arm = door. Goal: largest total payout over 1,000 openings.
- Worked numbers: door 1's first five payouts in run 18: 1.61, 0.65, 0.32, −0.19, 0.47; average 0.57 (true 0.4).
- Wrong idea: "one payout tells you the door's value" (door 2 once paid −0.03).
- Different from supervised learning: you see the payout of the door you opened only (no label for the others).
- LLM box: one prompt with answers checked by a verifier is a bandit at the level of whole answers: each answer is a door, the verifier's 0 or 1 is the payout. Bridge: the toy policy's route succeeds with probability 0.044. Detail in lesson 8.
- Recap. Next: keeping an average without storing every payout.

## 2. The incremental update: new = old + α (target − old)
- Definition box: new estimate = old estimate + α × (target − old estimate); α the step size; target − old the error.
- Worked instance: door 1's five payouts processed one at a time with α = 1/n: 0 → 1.61 → 1.13 → 0.86 → 0.60 → 0.57; each step closes the fraction 1/n of the gap. Same numbers as the plain average. Figure: a number line stepper (old dot, target cross, the move α × gap).
- Derivation in a closed aside: Q_{n+1} = (1/n) Σ R_i = Q_n + (1/n)(R_n − Q_n).
- Constant α = 0.1 on the same payouts: 0.16, 0.21, 0.22, 0.18, 0.21: slow from a start of 0, old payouts fade (weight 0.1, 0.09, 0.081, ...). Why later lessons use a constant α: their targets keep changing (built from estimates that are still learning), so old targets should be forgotten. Says "lesson 3" without using its terms.
- Code: the five-line Python update.
- Wrong idea: "α is a learning rate as in SGD, so it is a tuning knob only": it is (the same move: a step towards a target), and with 1/n it gives the exact average; the analogy holds: Q is a parameter, (target − Q)² a loss, its gradient step with step size α/2... (keep short: it is SGD on the squared error with one parameter).
- Check: Q = 0.57 after five payouts; the sixth payout is 0.91 (run 18, step 7): new Q? 0.57 + (1/6)(0.91 − 0.57) = 0.63.
  - Needs the sixth payout from the engine: greedy run 18's 7th reward. Use lesson_numbers (add if needed) or choose the check from existing numbers.
- Recap.

## 3. The exploration-exploitation dilemma: greedy gets stuck
- Question: with estimates in hand, which door do you open next?
- Worked instance: greedy, run 18 (figure, doors stepper): step 1 all Q = 0, tie, door 2 by chance, pays −0.03; step 2 doors 1 and 3 tie at 0, door 1, pays 1.61; step 3 on: door 1 has the best estimate, and its average never falls below 0, the untried door 3's 0; after 1,000 steps door 1 999 times, door 2 once, door 3 never. It locked onto the worst door.
- 2,000 runs (numbers.json): greedy opens door 2 46.1% of the time; in 1,077 of 2,000 runs its most-opened door is not door 2.
- Plain: exploitation (open the best-looking door) and exploration (open another to learn) compete: the dilemma. A wrong estimate is only corrected by opening that door again; greedy never does.
- Slogan lands: "Estimate by averaging; explore because your estimates are wrong."
- Wrong idea: "more data fixes it": greedy has 999 payouts of door 1, but zero of door 3 and one of door 2; data on the wrong door does not help.
- Recap.

## 4. ε-greedy: explore at random, a little
- Definition box.
- Worked instance: run 7 with ε = 0.1: starts on door 1, a random pick finds door 3 (0.54 vs 0.42) by step 84, at step 85 a random pick opens door 2 for the first time (pays 3.26) and door 2 leads from then on; at 1,000: 51, 860, 89.
- Numbers: probability of the greedy door 0.9 + 0.1/3 = 0.933, each other 0.033; door 2 is first found on average after about 30 steps when it is not the greedy door (1/0.033).
- 2,000 runs: best door 84.9% of steps, 91.6% at step 1,000; only 90 of 2,000 runs end with another most-opened door.
- The cost: it keeps opening a random door one step in ten forever, 1 in 15 a worse door: ε × average gap ≈ 0.03 per step.
- LLM box: temperature as exploration.
- Check: at ε = 0.1 with three doors, how often does ε-greedy open door 1 once door 2 leads? (0.033.)

## 5. Regret: measuring the cost of learning
- Definition box: regret after T steps = the payout an agent that always opened the best door would expect, minus the payout this agent expects: Σ_t (q* − q(A_t)) = Σ_a N(a) Δ(a).
- Worked: greedy run 18: 999 × 0.6 = 599.4; ε run 7: 51 × 0.6 + 89 × 0.3 = 57.3.
- Averages over 2,000 runs (figure: curves, 10,000 steps): greedy 227 at 1,000, 2,271 at 10,000 (a straight line); ε-greedy 58.5 and 330 (a straight line after the start: 0.03 per step).
- Plain: linear regret = paying the same every step forever. Could regret grow more slowly? Only if exploration fades as the evidence grows, but not to zero.
- Expected (uses q, not the noisy payouts), so luck in payouts does not count.
- Recap.

## 6. Optimism in the face of uncertainty, and UCB
- Definition box.
- Optimistic initial values: start every estimate at 5 with α = 0.1: every door disappoints in turn; regret 64.5 over 1,000 steps (greedy 227); with the plain average the optimism is erased on the first opening (140). It only explores at the start.
- UCB: score = Q(a) + c √(ln t / N(a)); c = 2; ln natural log; t the step. Worked: run 18 step 7: Q = 0.80, −0.03, 0.53; N = 3, 1, 2; bonus 1.61, 2.79, 1.97; scores 2.41, 2.76, 2.50: door 2, the worst estimate, gets the next opening because it has the least evidence; it pays 1.51. At 1,000: 54, 857, 89.
- Regret: 64.1 at 1,000 (a little above ε's 58.5), 84.2 at 2,000 (below ε's 89.9), 134.7 at 10,000 against ε's 329.7: each doubling of the steps adds about 20.
- Plain: the bonus shrinks for doors you open and grows slowly for doors you do not: exploration aimed at doors that might be best, fading as you learn.
- Wrong idea: "UCB is just more exploration": it explores less than ε-greedy in the long run, and only where it is still uncertain.
- Recap.

## 7. Contextual bandits
- Definition box: before each choice the agent sees a context; the best door depends on it; the choice does not change the next context.
- Example: a news site (context: the reader; doors: articles; payout: a click). An A/B test is the familiar bandit: two versions, explore (split traffic) then commit; a bandit shifts traffic as evidence comes in.
- Ladder figure (kept from the old page): bandit, contextual bandit, full RL.
- LLM box: RL on many prompts: each prompt is a context, the answer the action, the score the payout; InstructGPT describes its PPO stage this way ("a bandit environment"). Token by token it is full RL (lessons 3 and 5).
- Recap.

## Summary for later
- You can now; the idea in one sentence; formulas (update, ε-greedy probabilities, regret, UCB); a table of the methods on the doors (regret at 1,000 and 10,000, best door %); the 7 core ideas with definitions; new terms; the GPI picture is lesson 2's, so not here (no policy evaluation yet); still broken: one state, no consequences: lesson 2 puts the states back, with the rules known.

## Advanced tab (old Reading, by section, each with a line naming the lesson section it extends)
A0 all strategies at a glance (old one-screen table, new terms); A1 the trade-off in theory (Bayes-optimal play, Gittins); A2 step sizes (constant α, exponential recency weighting, the weights slider, stochastic approximation conditions); A3 five strategies on five arms (3D stage, greedy and ε-greedy details, GLIE, optimistic, UCB1, the pull-by-pull explorer); A4 Thompson sampling (hero stage); A5 gradient bandits; A6 regret bounds (Lai and Robbins, finite-time bounds, regret chart); A7 contextual bandits in production (LinUCB, replay evaluation, A/B tests as explore-then-commit with the before/after, where bandits are used); A8 exploration in full RL (gridworld stage, families, Montezuma's Revenge); A9 exploration in LLM training; A10 common mistakes. Then the 10-armed testbed tab (unchanged), Further reading (Silver Lecture 9 and S&B chapter 2 at the top).

## Terms and symbols, where each is shown, named and defined
agent, environment, reward, episode, return, state, action, policy, Q(s, a), exploitation, exploration (re-defined in the opening); door, payout, multi-armed bandit, arm, k, q(a), Q(a), N(a), estimate, sample average, normal curve, standard deviation (s1); update rule, α, step size, target, error, constant step size (s2); greedy, tie, dilemma (s3); ε, ε-greedy (s4); temperature (LLM box s4); regret, q*, gap Δ(a), linear regret (s5); optimism, optimistic initial values, UCB, bonus, c, t, ln (s6); context, contextual bandit, A/B test (s7); verifier, prompt (LLM boxes, re-defined). In `terms.json`.
