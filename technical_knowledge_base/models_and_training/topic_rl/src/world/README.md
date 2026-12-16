# The running world of the RL course

One small grid world that grows lesson by lesson ([../course.md](../course.md)), so the reader always holds one picture and every new method is seen against the last on the same ground. This folder holds its engine, used by every RL lesson's page, and the reference implementation that checks it.

## Naming and drawing (every lesson uses these)
- Cells are named by column letter then row number: **columns a, b, c, ... left to right, rows 1, 2, 3, ... top to bottom** (row 1 at the top, the reverse of chess; never write "like a chessboard"), so the top-left cell is a1 (lowercase, so a cell never reads as the action symbol A_t; chosen by Khalid 2026-12-16). Keys in `numbers.json` keep their old capitalised names (`V_A1`, `bellman_backup_C3`): they are identifiers, not prose. Moves are **up, down, left, right** (written U, D, L, R in the LLM bridge).
- A move into the outer wall leaves the agent where it is (and still costs the step's reward).
- In figures: the goal is green, the cliff dark red, the start marked S; a value V(s) is printed in its cell and shades it (one sequential colour scale per page); Q(s, a) is four small numbers at the cell's edges; a policy is an arrow per cell (several arrows when tied, thinner for lower probability); an agent's walk is a line through cell centres with a dot per step.
- Every figure's first step says which stage it shows, the reward rule, γ and what the numbers in the cells are.

## The stages
| Stage | Lessons | The world | What it adds |
|---|---|---|---|
| 1. The room | 0, 2 | 4 x 4, start a1, goal d4 (terminal), reward -1 per move, deterministic moves, gamma = 1 (gamma = 0.9 also used in lesson 0 to show discounting) | Optimal values are minus the number of moves to the goal: V*(a1) = -6 |
| Doors | 1 | One state, the start cell a1 with three doors; each door pays a random reward, Gaussian with means 0.4, 1.0 and 0.7 (doors 1, 2, 3) and standard deviation 1 | A bandit: no states, no delay; only exploration |
| 2. The slippery floor | 2, 3, 6 | Stage 1, but a move goes the intended way with probability 0.8 and each perpendicular way with 0.1 | The expectation in the Bellman equation becomes visible |
| 3. The hidden model | 3 | Stage 2, but the agent only sees the cells it walks through and the rewards; P is not given | Learning from samples: Monte Carlo and TD |
| 4. The cliff | 3, 7 | 6 x 4 (columns a to f, rows 1 to 4), start a4, goal f4, cliff b4 to e4; stepping into the cliff costs -100 and sends the agent back to a4 (the episode goes on); every other move -1; deterministic | SARSA against Q-learning; exploring near the edge has a cost |
| 5. The big room | 4 | The same room as a 20 x 20 grid with internal walls, the agent's position given as two numbers (x, y) in [0, 1] instead of a cell name | A table cannot generalise to cells it has not visited; a network can |
| 6. The fog | 5 | Silver's aliased corridor: a top row of five cells (a1 to e1) above three cells: a2 and e2 are pits (-10, end), c2 is the goal (+10, end), and b2 and d2 are walls; the agent observes only which of its four sides are walls, so b1 and d1 (walls above and below) look identical | Any deterministic policy gets stuck in an aliased cell; a stochastic one does not |
| LLM bridge | every lesson's "In an LLM" box | A language model sees the stage-1 map as its prompt and writes a route as tokens from {U, D, L, R, END}, at most 10 tokens; the route is walked from a1; reward 1 if it ends on d4, else 0, given once at the end | State = prompt plus tokens so far; action = next token; transition = append the token (known); reward at the end; gamma = 1, and every answer ends because of the 10-token cap |

Lesson agents may add a guest example where it makes one point better (Silver's Driving Home for TD, the AB example for batch TD, a maths answer with a verifier for RLVR); a guest is introduced as a guest and does not replace the world.

## What the engine provides
- `world.js`: pure functions, no DOM: the stages above (and a constructor for any grid with walls, terminals, cliff cells and slip probability), a seeded random number generator, step and episode sampling, policy evaluation (synchronous and in place, every sweep kept), policy iteration, value iteration, Monte Carlo (first-visit and every-visit), TD(0), n-step TD and the lambda-return, SARSA, Expected SARSA, Q-learning, the bandit strategies (greedy, epsilon-greedy, UCB, with the incremental mean and constant alpha), and the route-as-tokens environment (walk a token sequence, reward, a toy tabular policy over prefixes, a group of sampled routes with GRPO advantages).
- `world_draw.js`: draws a stage as an SVG grid at the measured container width, light and dark themes through the template's CSS variables: values and shading, Q numbers, arrows, walks, highlights of the cells a step is about, labels on the figure.
- `world.py`: the same algorithms in Python, the reference.
- `numbers.json`: the canonical numbers every lesson quotes (written by `world.py`), and `check_world.mjs`, which runs `world.js` on the same inputs and compares every number with `numbers.json`.
- How a page uses it: its `src/build.sh` concatenates `../../src/world/world.js` and `world_draw.js` (or `../src/world/` from the root) into the page's scripts, so every page stays one self-contained file and every lesson's numbers come from the same code.

## Canonical numbers
Written by `world.py` into `numbers.json` (run `.venv/bin/python3 world.py`, about 20 s) and checked by `node check_world.mjs` (world.js against numbers.json: 1283 numbers, 0 mismatches; every seeded run is bit for bit equal, because both use the same mulberry32 stream and the same ln and cos written with + - * / only). Quote from `numbers.json`; the prose below is for finding them. Values are rounded here, never in the file.

**Stage 1, the room** (gamma 1 unless said):
- Optimal values: V*(s) = minus the moves to d4: a1 −6, b1 and a2 −5, ..., d3 and c4 −1. Optimal policy: down or right everywhere (both tied) except column D (down) and row 4 (right).
- Q* at a1: up −7, down −6, left −7, right −6 (up and left bump the wall: −1 and still at a1).
- Return of the shortest route (6 moves): −6 at gamma 1; −4.68559 at gamma 0.9 (−(1 + 0.9 + ... + 0.9^5)).
- The uniform random policy, synchronous evaluation from V = 0 (`V_random_by_sweep`): after sweep 1 every cell is −1; after sweep 2 every cell is −2 except d3 and c4 (−1.75); after sweep 3 a1 is −3, d3 and c4 −2.4375, c3 −2.875; after sweep 10 a1 is −9.93. Converged (exact fractions): a1 −416/7 = −59.43, b1 and a2 −57.43, c3 −40.86, d3 and c4 −30. It takes 701 synchronous sweeps (456 in place) for the largest change to fall below 1e-6.
- The Bellman expectation equation checked at a1 with the converged values: V(a1) = 1/4 (−1 + V(a1)) [up, wall] + 1/4 (−1 + V(a2)) + 1/4 (−1 + V(a1)) [left, wall] + 1/4 (−1 + V(b1)) = −59.43.

**Stage 2, the slippery floor** (0.8 intended, 0.1 each perpendicular way, gamma 1):
- Optimal values: a1 −7.40, b1 and a2 −6.29, c1 and a3 −5.18, d1 and a4 −4.17, b2 −5.16, c2 and b3 −3.92, d2 and b4 −2.80, c3 −2.66, d3 and c4 −1.41. Arrows: down and right tied in a1, b2 and c3 (the diagonal); elsewhere one move: down in c1, a2, c2 and column D, right in b1, a3, b3 and row 4.
- A hand-checkable backup at c3 (`bellman_backup_C3`): Q*(c3, down) = 0.8 (−1 + V*(c4)) + 0.1 (−1 + V*(b3)) + 0.1 (−1 + V*(d3)) = 0.8 (−2.41) + 0.1 (−4.92) + 0.1 (−2.41) = −2.66 = V*(c3); right gives the same (tied); up and left −4.67.
- The random policy's values are exactly those of stage 1 (a1 −59.43): under the uniform policy the slip only reshuffles which of the four directions is taken, each still with probability 1/4. A point worth making in lesson 2.
- Iteration counts (`counts`): policy iteration from the uniform random policy, exact evaluation, greedy improvement keeping ties: stage 1 takes 3 evaluations (the policy is already optimal after 1 improvement; the second only adds tied arrows), stage 2 takes 2 (optimal after 1). Value iteration from V = 0 until the largest change is below 1e-6: stage 1 takes 7 sweeps (the values are exact after 6; the greedy policy is optimal after 6), stage 2 takes 30 sweeps (the greedy policy is already optimal after 6).

**Stage 3, the hidden model** (stage 2's floor; the policy evaluated is "right, then down in column D"; gamma 1; alpha 0.1; V starts at 0; seed 2026):
- True values of that policy: a1 −7.52, b1 −6.40, c1 −5.29, d1 −4.20, d2 −2.81, d3 −1.41 (all 15 cells in `V_true`).
- Five episodes from a1 (`episodes`, with the actions chosen and the directions actually taken): 1 a1 b1 c1 d1 d2 d3 d4 (no slip, return −6); 2 slips up at b1 into the wall (stays, return −7); 3 slips right at d2 into the wall; 4 stays twice at d1; 5 slips left from d1 to c1 and back (return −9).
- Episode 1's updates: Monte Carlo moves every visited cell towards its return: a1 to −0.6, b1 −0.5, c1 −0.4, d1 −0.3, d2 −0.2, d3 −0.1. TD(0) moves each cell once per step towards −1 + V(next) = −1 (all V are 0): all six cells to −0.1. After the five episodes: MC a1 −3.09, d1 −2.41; TD(0) a1 −0.52, d1 −0.85 (every update is in `updates`, every V in `V_after`). Also first-visit MC, 2-step TD and the lambda-returns of episode 1 at lambda 0.5 with the true V.
- After 100 more episodes (seed 2027): V(a1) MC −8.06, TD(0) −5.73; RMS error over all 15 cells MC 2.29, TD(0) 2.70 (cells the policy rarely visits stay near 0 and dominate both; at alpha 0.1 from V = 0 TD propagates slowly with gamma 1: do not quote this as "MC beats TD").

**Stage 4, the cliff** (epsilon 0.1, alpha 0.5, gamma 1, Q starts at 0, 500 episodes, 100 seeded runs; paths of length 7 along the edge, 9 by row 2, 11 by row 1):
- Q-learning: all 100 runs learn the edge path a4 a3 b3 ... f3 f4; mean sum of rewards per episode −25.1 over all 500, −23.2 over the last 100 (0.15 falls per episode: epsilon-greedy steps off the edge).
- SARSA: learns the safe way: the greedy path crosses column D in row 1 in 72 runs, row 2 in 18, row 3 in 1, and 9 runs end with a greedy policy that loops (alpha 0.5 makes Q noisy); the most common path a4 a3 a2 a1 b1 ... f1 f2 f3 f4 (27 runs). Mean sum of rewards −20.8 over all 500, −18.2 over the last 100 (0.05 falls per episode). So SARSA does better online, Q-learning learns the shorter path: the book's point.
- Expected SARSA: all 100 runs learn the row-2 path; −16.0 over 500, −13.2 over the last 100.
- Curves in blocks of 10 episodes (`curve_blocks_of_10`).

**Sutton and Barto check** (`book_check_cliff_12x4`; the book's own 12 x 4 cliff, 50 runs): Example 6.6 (2020 edition, p. 132) states only epsilon 0.1; it does not state alpha. Its plot is an unnumbered figure (Figure 6.4 is the backup diagrams, p. 134). With alpha 0.5 (our choice; widely used in public reproductions of this figure, but not from the book): mean sum of rewards over episodes 101 to 500 SARSA −27.7, Q-learning −49.9, against the book's plateaus of about −25 and −50 (reproduces). Over the first 100 episodes: SARSA −70.4, Q-learning −82.3, Expected SARSA −56.7, consistent with the interim curves of Figure 6.3 (p. 133) read at alpha 0.5 (about −70, −80 and −60; read by eye).

**The doors** (means 0.4, 1.0, 0.7 for doors 1, 2, 3, sd 1; incremental mean from Q = 0; 1000 steps; 2000 seeded runs, as the book's testbed averages):
- Greedy: 0.773 reward per step, the best door 46.1% of the time; in 1077 of 2000 runs its most-pulled door is not door 2 (stuck).
- Epsilon-greedy (0.1): 0.942 per step, best door 84.9% (91.6% at step 1000).
- UCB (c = 2, as in the book's Figure 2.4): 0.936 per step, best door 83.3% (92.5% at step 1000); 0.969 over the last 100 steps against 0.964 for epsilon-greedy. Curves in blocks of 50 steps.

**Stage 5, the big room**: 20 x 20, start a1, goal t20, walls f1--f15, k6--k20, p1--p15; V*(a1) = −60 (a 60-move path); the input for a network is (x, y) = (column / 19, row / 19), so a1 is (0, 0) and t20 (1, 1).

**Stage 6, the fog** (choices this setup made: −1 per move, +10 into the goal c2, −10 into a pit, gamma 1, the episode starts in a1 or e1 with probability 1/2 each): the observations are a1 "UL", b1 "UD", c1 "U", d1 "UD", e1 "UR" (walls up, down, left, right), so b1 and d1 look the same. `RLW.stage6()` marks a1 as its start (the S in figures); the canonical values average a start in a1 and one in e1, so a figure of the fog should say the episode starts in either corner.
- Best deterministic policy (all 256 checked): −1: from one corner it walks to the goal (+8) and from the other it must jump into the pit (−10), because any deterministic choice in the aliased cells sends it back towards that corner forever (value minus infinity).
- Best stochastic policy: left or right with probability 1/2 in the aliased cells (scanned 0.01 to 0.99): 6 from either corner (exactly 10 − 1/p − 1/(1 − p) at p = 0.5); at p = 0.25 or 0.75 it is 4.67, at 0.1 or 0.9 −1.11.

**The LLM bridge** (tokens U D L R END, at most 10; walked from a1, walls stay put, reaching d4 does not stop the walk; reward 1 if the walk ends on d4, given once at the end; gamma 1):
- The shortest route: R R R D D D END (cells a1 b1 c1 d1 d2 d3 d4), reward 1.
- The toy policy (the same at every prefix: U 0.1, D 0.3, L 0.1, R 0.3, END 0.2) succeeds with probability 0.04407 (exactly 0.0440700912..., in `numbers.json`).
- A fixed group of 4 routes (seed hs(8, 1, 1), the first with mixed rewards): "R END" (0), "D D END" (0), "R U R R L D D R R D" (1: ten tokens, cut off by the cap, ends on d4), "L U D L D D L D END" (0). Mean 0.25, std 0.433 (population std, as the existing RL pages), GRPO advantages −0.577, −0.577, +1.732, −0.577. Their log-probabilities are in `logprobs`.

## How a page includes it
`world.js` defines `window.RLW` and `world_draw.js` defines `window.RLWD`; both are plain scripts. In the page's `src/build.sh`, put them before the page's own scripts (they must load before any part that uses them), right after the error box:
```sh
  cat parts/05z_errbox.js.html
  WD=../../src/world   # a lesson page (topic_rl/<lesson>/src); the root page (topic_rl/src) uses WD=world
  for f in $WD/world.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in parts/*.js; do ...   # the page's own scripts, as before
```
Then in a part: `const g=RLW.stage2(), V=RLW.valueIteration(g,1).V; RLWD.draw(el,'grid',g,{V,pi:RLW.greedy(g,V,1).pi})`, inside `RD.onRender` so it draws at the measured width. `RLWD.grid` returns an SVG string (options listed at the top of the function: V, Q, pi, walk, walkUpto, agent, hl, fill, text, sides, names, coords, maxCell); `RLWD.doors` and `RLWD.route` draw the doors and the route-as-tokens bridge (on a narrow screen the END chip shows as E). Captions and step text go in HTML beside the figure. `world_draw.js` adds one style element (`#rlwd-style`, the cliff colour for light and dark); SVGs carry the class `rlwd`. `demo.html` (not published) shows every stage; open it from disk.

