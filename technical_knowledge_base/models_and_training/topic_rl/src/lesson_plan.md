# Lesson 0 plan: Topic: rl, "start here" (2026-12-16 course)

Reader: Khalid, ML engineer, PyTorch daily, maths rusty, visual; new to RL; learns it to use with LLMs (RLHF, GRPO, RLVR). Nothing before this lesson. Course plan: `course.md`, row 0. World: stage 1, the room (`world/README.md`). Every number below is from `world/numbers.json`, from the world engine run in the page (`world.js`, seed stated), or from `lesson0/average_returns.py`.

## Opening (no summary)
- Where we are: the first lesson; nothing assumed beyond supervised learning.
- The problem, on the world: a 4 x 4 room, the agent starts in a1, the goal is d4; every move costs −1. Nobody tells it which move is right. How can it learn to get there quickly from a score alone?
- At the end: you can say what an agent, a reward, a return, a policy, a value and a Q value are, compute each on the room by hand, and say what each is when the agent is a language model.
- You need: supervised learning (a loss, a label, a training step). No RL.

## 1. What is different from supervised learning?
- Question: in supervised learning every example comes with the right answer. What does the agent in the room get instead?
- Worked instance: at a1 a labeller would say "right" (or "down"); the room says only −1 after whatever move. Up into the wall: −1, still in a1. Right: −1, now in b1. Same reward; the difference shows only later, in how many moves are still to come. A full walk is judged by its total.
- Plain words: three differences (Silver L1; S&B ch. 1, ch. 2 evaluative against instructive feedback): a score, not a label; the score can be delayed (credit assignment named); the agent's own moves choose the data it sees (exploration against exploitation named).
- Slogan: "Reward says how good, not what is right."
- Tempting wrong idea: "the reward is a label for the move". Why wrong: both moves above get −1.
- Check (optional): the agent moves up at a1 and gets −1, then right and gets −1. What has it learned about which move is better? Answer: nothing yet from those two rewards; the difference is in what follows.
- Figure: two small grids of the room side by side: "supervised learning would give" (a1 with the label arrow) against "RL gives" (a1, a move and −1 for each move). Static.
- Recap: the agent learns from a number per move, and has to work out which moves led to a good total.

## 2. The loop: state, action, reward, next state
- Question: what exactly happens at each step?
- Worked instance: one walk of 7 moves: up (bump, stays in a1), right, right, down, down, right, down; cells a1 a1 b1 c1 c2 c3 d3 d4. Each step written as (S_t, A_t, R_{t+1}, S_{t+1}) with t.
- Plain words: the agent sees the state, picks an action, the environment returns a reward and the next state; repeat until the goal (a terminal state); one start-to-goal run is an episode. Black box first (bare loop), then labelled.
- Symbols: S_t (state at step t, here the cell), A_t (action, one of U D L R), R_{t+1} (the reward for A_t, arrives with the next state, hence t+1), t (the step counter from 0).
- Figure: stepper (RD.anim, autoplay): step 1 the bare loop; step 2 labelled; steps 3 to 9 the seven moves on the grid with the loop's labels filled; last step the episode ends at d4.
- No check (the stepper is the worked example).
- Recap: an episode is a list of (state, action, reward) triples ending at the goal.

## 3. The return: one number for a whole walk
- Question: the agent got seven rewards. Which number says how good the walk was?
- Worked instance: the walk above: G_0 = 7 × (−1) = −7. The shortest route (6 moves): −6. A random walk (seed 2, the first five walks): −66, −8, −18, −53, −6.
- Recursion with numbers: G_0 = R_1 + G_1: −7 = −1 + (−6).
- Discount: weights 1, γ, γ², ... ; γ = 0.9 on the 6-move route: −(1 + 0.9 + 0.81 + 0.729 + 0.6561 + 0.59049) = −4.68559. Why: a reward k steps away counts γ^k; it keeps returns finite when episodes may not end; γ is part of the problem's definition. In this room γ = 1 is fine: every walk ends (−1 per move already rewards short routes).
- Slogan: "A reward k steps away is worth γ^k as much."
- Formula: G_t = R_{t+1} + γ R_{t+2} + γ² R_{t+3} + ... = R_{t+1} + γ G_{t+1}; code form (four lines of Python).
- Tempting wrong idea: "the agent maximises the next reward". It maximises the return.
- Check: the return of an 8-move walk at γ = 1? (−8.) At γ = 0.9, is the 6-move route's −4.69 better or worse than the 7-move walk? (Compute: −5.217031; still worse, so shorter still wins.)
- Figure: bars of the 6 rewards and their weights; segmented γ = 1 / 0.9; caption gives the sum.
- Recap.

## 4. The policy: what the agent does in each cell
- Question: what exactly is the agent learning?
- Worked instance: the random policy (each move 1/4 in every cell), and the shortest-route policy (down or right, tied; column d down; row 4 right; from `numbers.json` opt_arrows).
- Plain words: a policy π gives, for each state, a probability for each action; deterministic or stochastic. Map to known: like a classifier's softmax over 4 classes per cell; where it breaks: no label says which class is right.
- Symbol: π(a | s), e.g. π(R | a1) = 1/4 for the random policy; 1/2 for the shortest-route policy with its tie split.
- Figure: grid with arrows, toggle random / shortest-route.
- Recap.

## 5. Value: how good is a cell, on average?
- Question: under the random policy, how good is it to stand in a1? Different walks from a1 give very different returns (−66, −8, ...): which number is "the" answer?
- Worked instance: the widget walks the random agent from a1 (world engine, seed 2): first walks −66, −8, −18, −53, −6; running average after 5 walks −30.2, after 10 −72.3, 100 −62.93, 1000 −60.48, 10000 −59.65; the exact value −59.43 (= −416/7, `numbers.json`, computed in lesson 2).
- Plain words: the value of a state is the average return of many walks from it, following the policy. This is where "expected" is taken: over the random choices of the policy (and, from lesson 2, of the floor). Value depends on the policy: a1 is −59.43 for the random agent, −6 for the shortest-route agent, whose walks are all the same, so the average is that one return.
- Value against reward (Khalid's question): at c4 the reward for the next move is −1 whichever move; the value is −30 under the random policy and −1 under the shortest-route policy. Reward is one step; value is everything still to come, averaged.
- Slogan: "Value = expected return from here, under this policy."
- Formula: V_π(s) = E_π[G_t | S_t = s], E as "average over many walks". Code: `average_returns.py`, output pasted (−182, ..., −59.42 after 100,000).
- Tempting wrong idea: "a cell's value is the reward you get there" / "value is a property of the cell alone".
- Check: predict V(c4) under the random policy: closer to −1 or to −59? (−30.)
- Figures: the widget (auto:false); the value grid, toggle random / shortest-route (all 15 cells, `numbers.json` V_random and V_opt).
- Recap.

## 6. Q: one number per move
- Question: the agent stands in a1 and knows V. Which move should it make?
- Worked instance: Q*(a1, ·) = up −7, down −6, left −7, right −6 (up bumps the wall: −1, still a1, then −6). Lookup: pick the largest (down or right). From V alone: up leads to a1 (−1 + V(a1) = −7), right to b1 (−1 + V(b1) = −6): this needs to know where each move leads, the room's rules.
- Plain words: Q(s, a) is the average return if you take a first and then follow the policy. With Q, choosing is a lookup; with V you need the map. Lessons 3 onwards learn without the map, so they learn Q.
- Symbol: Q_π(s, a); the best policy's V* and Q*; "optimal".
- Tempting wrong idea: "V and Q are two unrelated things": V(s) is the average of Q(s, a) over the policy's moves (a1 under the shortest-route policy: 1/2 × (−6) + 1/2 × (−6) = −6).
- Check: at b2, Q* for each move? (up −5, down −4, left −5, right −4.)
- Figure: grid with Q* at the edges, a1 outlined.
- Recap.

## 7. When the agent is a language model (In an LLM)
- The same loop: state = prompt plus tokens so far; action = next token; transition = append the token (known); reward at the end (a verifier or a reward model). The bridge: the model reads the room's map and writes R R R D D D END; walked from a1, it ends on d4: reward 1, once at the end. γ = 1, and every answer ends because of the 10-token cap (in a real model, the maximum length).
- Return = the one end reward. Value of a prefix = the chance of success from there: the toy policy (U 0.1, D 0.3, L 0.1, R 0.3, END 0.2 at every prefix) has V(empty prefix) = 0.0441.
- Where it is used today: RLHF, GRPO, RLVR (lesson 8). Where it differs: far too many prefixes for a table (lessons 4 and 5).
- Figure: stepper of RLWD.route, tokens arriving.

## Close
- You can now: list.
- Summary for later: one sentence; formulas G, V, Q; the terms table, one line each.
- Still broken: the values here were averages of a fixed policy's walks; the good policy was read off the map. An agent that must find good moves by trying them, when every try costs, is lesson 1 (three doors).
- The course: lessons 1 to 9, one line each (the course plan's questions), times "~" (TODO, wiring pass).

## What goes to Advanced
The reward hypothesis and proxies (reward hacking); state, Markov and partial observability (Atari frame, poker hand, LM prefix), MDP named; how far ahead γ looks (1/(1−γ), 0.99^29 ≈ 0.75, γ = 1 for LMs) with a 2D weights chart replacing the old 3D loop stage; the reward index convention; reward is not value in Silver's student example; words later lessons use (learning against planning, bootstrapping, on-policy, off-policy, offline).

## Terms and symbols (shown, named, defined)
agent, environment (s1, room figure); reward (s1); credit assignment (s1); exploration, exploitation (s1); state S_t, action A_t, R_{t+1}, t, step, next state, episode, terminal (s2); return G_t, γ discount (s3); policy π, π(a | s), deterministic, stochastic (s4); value V_π(s), expected / E (s5); Q_π(s, a), optimal V*, Q* (s6); prefix, token, verifier, reward model (s7).
