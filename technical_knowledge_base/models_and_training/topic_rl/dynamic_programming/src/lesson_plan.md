# Lesson 2: Dynamic programming (lesson plan, 2026-12-16)

Course: `../../src/course.md`, row 2. World: `../../src/world/README.md`, stages 1 (the room) and 2 (the slippery floor). Every number below is from `numbers.json`, from the world engine run live on the page, or from `src/dp_room.py` and `src/lesson_numbers.py` (checked by `src/check_lesson.py`).

## Opening
- Last lessons: lesson 0 gave the room (4 x 4, start a1, goal d4, -1 per move), the loop, the return, a policy as arrows, V(s) as the average return from s (averaged over many walks), Q as four numbers per cell and "picking from Q is a lookup, from V you need to know where each move leads". Lesson 1 gave averaging, `new = old + alpha (target - old)` and epsilon-greedy.
- What they could not do: averaging walks is slow and noisy (the random policy's walks from a1 last about 59 moves on average), and it never says which policy is best.
- The question: you are handed the rules of the room exactly (for every cell and move, where you land and what it costs). Can you compute the values with arithmetic alone, with no walking, and then the best policy?
- At the end: compute any policy's values and the best policy of the room, by hand on one cell and with 30 lines of NumPy for the whole room; know why this does not scale and what the next lesson removes.
- You need: lesson 0 and lesson 1.

## 1. Knowing the map: the model
- Question: what exactly does "knowing the rules" give you?
- Worked instance: a1's four moves: up into the wall (stay in a1, -1), down to a2 (-1), left into the wall (a1, -1), right to b1 (-1), each with probability 1. Figure: the room with a1's four moves drawn to where they land.
- Plain: a table, for every cell and move, of where you land (with what probability) and the reward. Named the model: P(s' | s, a) and R(s, a). With S, A and gamma it is the MDP <S, A, P, R, gamma>. Markov: the landing depends only on the cell and the move, not on the path so far.
- Map to what he knows: DP from algorithms courses (shortest paths, Fibonacci): solve a big problem from the answers of smaller ones, stored in a table. Here the smaller problem is "the value of the next cell".
- Wrong idea: DP is a learning algorithm. It never takes a step; it computes from the table (planning).
- Recap.

## 2. The value of a cell from the value of the next cell (Bellman expectation equation)
- Question: lesson 0 averaged whole walks. Is there a relation between neighbouring values that we can use instead?
- Worked instance 1 (one branch): policy "right along row 1, then down column D": V(a1) = -6 = -1 + V(b1) = -1 + (-5). From the return: G = R_next + G from the next cell.
- Worked instance 2 (four branches): the uniform random policy, values computed later in the lesson: V(a1) = -59.43, V(a2) = V(b1) = -57.43. V(a1) = 1/4 (-1 + V(a1)) + 1/4 (-1 + V(a2)) + 1/4 (-1 + V(a1)) + 1/4 (-1 + V(b1)) = 1/4 (-60.43 - 58.43 - 60.43 - 58.43) = -59.43. When the expectation is taken: over the move the policy picks (here 1/4 each); next lesson section 7 adds where the floor sends you.
- Plain statement + slogan "Value now = reward now + discounted value next".
- Formula last: V_pi(s) = sum_a pi(a | s) [ R(s, a) + gamma V_pi(s') ] with s' the landing cell (deterministic room); every symbol defined.
- Why it holds: G_t = R_{t+1} + gamma G_{t+1}; average both sides; Markov lets the average of the rest of the walk be V(s').
- Wrong ideas: (a) value is the reward next to the cell (no: -1 everywhere, values -1 to -59); (b) the equation is an algorithm (no: a condition the true values satisfy; V(a1) is on both sides).
- Check: under the route policy, V(c1) = ? (-4 = -1 + V(d1) = -1 + (-3)).
- Recap: 15 equations, 15 unknowns; how to find numbers that satisfy them all?

## 3. Turn the equation into an update and sweep (policy evaluation)
- Question: how to solve the 15 equations?
- Worked instance: random policy, start V = 0 everywhere; sweep 1: every cell -1; sweep 2: -2 except d3 and c4 -1.75 (d3: 1/4 (-1 + V(d2)) + 1/4 (-1 + 0) + 1/4 (-1 + V(c3)) + 1/4 (-1 + V(d3)) with sweep-1 values: 1/4 (-2 - 1 - 2 - 2) = -1.75); sweep 3: a1 -3, d3 and c4 -2.4375, c3 -2.875; sweep 10: a1 -9.93; sweep 100 -51.23; converged -59.43 after 701 sweeps (largest change below 1e-6).
- Plain: backup = apply the right-hand side to one cell; sweep = every cell once, from the previous sweep's values. Sweep k = the average return of walks cut off after k moves; it converges because the cut-off part shrinks as most walks have ended. Slogan lands: "turn it into an update and sweep".
- Formula: V_{k+1}(s) = sum_a pi(a|s) [R + gamma V_k(s')].
- gamma = 1 safe? Only when every walk ends: a policy that always walks up from a1 never ends, its value runs to minus infinity (each sweep subtracts 1). The random walk always ends eventually.
- Wrong idea: the values after 3 sweeps are the policy's values (they are 3-step values: -3 against -59.43).
- Check: predict c4 after sweep 2 (-1.75, by the same arithmetic as d3, mirrored).
- In an LLM box: the Bellman equation is what PPO's critic (value head) is trained towards; state = prompt plus tokens so far, transition known (append), reward at the end, gamma = 1 and the length cap ends every answer; bridge: V(empty prefix) under the toy policy = 0.0441 = its chance to succeed; 349,525 prefixes for the toy, a 5,108-digit count for a 128K-vocabulary model with 1,000-token answers: nobody sweeps.
- Recap.

## 4. Act greedily on the values (policy improvement)
- Question: we can score a policy. How do we get a better one?
- Worked instance: at a1 with the random policy's values: Q(a1, up) = -1 + V(a1) = -60.43, down -1 + V(a2) = -58.43, left -60.43, right -58.43: pick down or right. Needs the model: knowing where each move lands (lesson 0's "V needs the map"). Whole room: the greedy arrows on V_random all point along shortest routes; the new policy's values are -6 at a1 (from 59.43 to 6 moves).
- Plain + theorem in words: the greedy policy is at least as good in every cell; if greedy changes nothing, the policy is already optimal.
- Formula: pi'(s) = argmax_a [R(s, a) + gamma V_pi(s')] = argmax_a Q_pi(s, a).
- Wrong idea: you need good values to improve; the random policy's terrible values already point the right way (they rank the neighbours correctly).
- Check: b1: why does greedy pick right only, not down? (V(c1) = -54.29 beats V(b2) = -54.57).

## 5. Policy iteration and the two lines (GPI)
- Worked instance on the room: pi0 random, V(a1) -59.43; pi1 greedy, V(a1) -6; pi2 = pi1 plus tied arrows, values unchanged; one more improvement changes nothing: stop. 3 evaluations (numbers.json counts).
- Figure: Silver's two converging lines (Lecture 3, slide 13; Khalid's buddy visual as reference): upper line V = V_pi, lower line pi = greedy(V); evaluation moves onto one, improvement onto the other; they meet at V*, pi*.
- Plain: generalised policy iteration (GPI): any interleaving of evaluation and improvement; the recurring picture of the course.
- Stops when the policy stops changing (finite: the room has finitely many policies, none repeats).
- In an LLM box: PPO is GPI: the critic evaluates, the gradient step improves (lesson 5).
- Check: what if evaluation stops after 3 sweeps before improving? (Leads to section 6.)

## 6. Why wait? Value iteration and the optimality equation
- Question: evaluation took 701 sweeps, yet the first improvement already gave the best policy. Can we improve after every sweep?
- Worked instance: V_{k+1}(s) = max over moves of (-1 + V_k(s')); room sweeps 0 to 7: after k sweeps every cell holds -min(k, moves to d4); exact after 6 (a1 is 6 moves away), sweep 7 changes nothing. Intermediate values belong to no policy (after 2 sweeps a1 says -2).
- Bellman optimality equation V*(s) = max_a [...]; Q*(a1): up -7, down -6, left -7, right -6.
- Is the problem solved once V* is known? Yes: with Q*, argmax is a lookup; with V*, one step of lookahead using the model.
- Code: `src/dp_room.py`, its real output.
- In an LLM box (short): value iteration over prefixes is what nobody can run; sampled versions of this backup are next.
- Check: predict V(a1) after 3 sweeps (-3).

## 7. The slippery floor: the average over where you land
- Question: with a slip, the expectation becomes visible: what changes?
- Worked instance: c3, down: 0.8 to c4, 0.1 to b3, 0.1 to d3: 0.8 (-1 + V*(c4)) + 0.1 (-1 + V*(b3)) + 0.1 (-1 + V*(d3)) = 0.8 (-2.41) + 0.1 (-4.92) + 0.1 (-2.41) = -2.66; right the same; up and left -4.67; V*(c3) = -2.66.
- Full equations with sum over s' of P(s' | s, a); two averages: the policy's choice and the floor.
- V*(a1) -7.40 vs -6; b1 picks only right (its slips land on b1 or b2; down's slips can land on a1, a step back): Q*(b1): right -6.29, down -6.39. Value iteration: 30 sweeps to converge, greedy already optimal after 6; policy iteration: 2 evaluations.
- Check: does the slip change the random policy's values? (No: under the uniform policy a slip only reshuffles which direction is taken, each still 1/4; V(a1) = -59.43 on both floors.)

## 8. Planning, not learning, and why it cannot scale
- DP needs P and R; a sweep reads every cell, move and landing cell: 60 look-ups on the room, 180 on the slippery floor; states multiply (backgammon about 10^20; Go 10^170: sources line).
- What is still broken: the model. Lesson 3 hides it.

## Summary for later
- You can now ...; core sentence; formulas; table of the three methods (with room numbers); the small GPI diagram; new terms with one line each; what is still broken.

## Advanced tab
The old Reading tab's sections, true and useful but not on the core path, each with a line naming the lesson section it extends: the MDP in general (history, POMDP, the student example), the return and discounting (sampler), the four Bellman equations and the matrix solution (student widget, correction box), backups and Figure 4.1 (3D stage), the improvement theorem and its proof, policy iteration details (tie bug, modified PI, GPI quotes), value iteration's facts and the gambler's problem, sweep order on the corridor, convergence and the contraction, PI against VI, cost and the curse (calculator, LP view), asynchronous DP, beyond DP (the 4 x 3 world, model against samples), history and mistakes. Dropped: the old hero stage (its two facts, the Class 3 backup and the shortest-path sweeps, are kept in Advanced section a3 and in the lesson's section 6) and the old value-iteration stage on Silver's grid (the lesson's section 6 shows the same sweeps on the room, which is Silver's grid mirrored).

## Terms and symbols, where each is shown, named and defined
model, P(s' | s, a), R(s, a), MDP, S, A, gamma, Markov (s1); state, action, reward, policy pi, pi(a | s), return G, V, V_pi (re-defined s1 and s2); Bellman expectation equation, expectation (s2); backup, sweep, policy evaluation, V_k, theta, synchronous (s3); critic (LLM box s3); Q, Q_pi, greedy, policy improvement, argmax (s4); policy iteration, GPI (s5); value iteration, V*, Q*, pi*, Bellman optimality equation, max (s6); slip (s7); planning, curse of dimensionality (s8). Listed in `terms.json`.
