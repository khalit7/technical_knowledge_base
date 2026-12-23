# Lesson 4: Value-based deep RL (lesson plan, 2026-12-16)

Course: `../../src/course.md`, row 4. World: `../../src/world/README.md`, stage 5 (the big room). Every network number
below is from `src/big_room_dqn.py` (output `big_room_out.json`, summary `big_room_output.txt`); the exact toy numbers
from `src/lesson_numbers.py`; the room's true values from the world engine (value iteration), computed on the page.

Note on the world: `RLW.stage5()` and `world.stage5()` spell the walls `F1`, `K6`, `P1` in capitals, which `cidx`
misreads (the walls land in columns d, n and s, and V*(a1) comes out -38). The page and the script build the room with
`makeGrid` and lowercase wall names (f1 to f15, k6 to k20, p1 to p15), which gives the README's V*(a1) = -60. Reported.

## Opening
- Last lesson (3): the map is hidden; TD updates a guess towards a guess; Q-learning learns Q(s, a) from single moves,
  target r + γ max Q(s', a'), off-policy (learns the greedy policy while acting ε-greedily); a table on the 6 x 4 cliff.
- What that cannot do: a table has one entry per cell and move and learns an entry only by visiting it; it has no
  guess for a cell it never saw. The big room: 354 free cells x 4 moves = 1,416 entries, still small, but it stands in
  for problems where the table cannot exist (lesson 2: Go 10^170 positions; an LLM's prefixes, a 5,100-digit count).
- The question: the agent now gets its position as two numbers (x, y). Can a network take them and output Q, guess for
  places it has not been, and be trained by Q-learning without blowing up?
- At the end: train a Q-network on the big room (the script, PyTorch), say why the naive version blows up, what replay and
  the target network each fix, and why Double DQN changes one line.
- Core ideas (6): function approximation, the deadly triad, experience replay, the target network, DQN, Double DQN.
- You need: lessons 0, 2, 3.

## 1. Function approximation: a network in place of the table
- Def box. Question: can a formula of the position replace the lookup?
- Worked: the big room (figure: walls, start, goal, V* shading: a1 -60). Someone gives you V* at 106 random cells (30%);
  regress a 2-256-256-1 MLP on (x, y) -> V*. RMS error 0.52 on those cells, 1.33 on the 248 others: 0.75 in the open,
  2.39 on the 58 unseen cells beside a wall (the value jumps across a wall: e5 and g5 are neighbours in (x, y)).
- Plain: weights shared, one update moves many cells; a table is the special case with one weight per (cell, move).
- Formula: Q(s, a) ≈ q̂(s, a; θ); network in the code.
- Wrong idea: "a network is a compressed table": it is a smooth function, it fills in and it smooths across walls.
- Check: where will the unseen error be largest? (beside walls.)
- Recap; next: no one gives us V*.

## 2. Q-learning with a network: a label that moves
- Question: what label do we regress onto when nobody has V*? Lesson 3's target r + γ max_a' Q(s', a').
- Worked: the DQN network of seed 1 after 20,000 steps, transition (a1, down, -1, a2); ten plain gradient steps of
  size 0.002: Q(a1, down) and y after each (`chase`). The label moves because a2 is a1's neighbour in (x, y).
- Plain + slogan "Supervised learning on targets it makes itself."; semi-gradient (no gradient into the label).
- Formula: loss (y - q̂(s, a; θ))², y = r + γ max_a' q̂(s', a'; θ) held fixed; code lines with `torch.no_grad()`.
- Wrong idea: "it is just supervised learning": the label moves, samples are correlated, the data depend on the policy.
- Aside: why not differentiate through the label (residual gradient).
- Check: with a table, does the label move after an update of Q(a1, down)? (No.)

## 3. The deadly triad
- Def box (S&B §11.3). Worked 1 (guest, S&B §11.2): w, 2w; α 0.1, γ 1: 10, 11, 12.1, ..., 25.94 after 10 updates
  (factor 1.1). Remove one leg: on-policy 10, 11, 6.6, ..., 1.25; Monte Carlo 10, 9, ..., 3.49; table V1 -> 16.51 towards
  V2 = 20, bounded. Worked 2 (the big room, real): the naive network (last 32 moves, label from the same network) and
  max |Q| over training against the largest true |Q| (61).
- Wrong idea: divergence is a bug or a too-large step size. Check: γ = 0.4 (factor 0.98: 10, 9.8, 9.604).
- Why DQN keeps all three legs, and tames them instead.

## 4. Experience replay
- Def. Worked: one minibatch of the naive run (last 32 moves: one stretch of one walk) against one of the replay run
  (32 moves from anywhere), cells drawn on the room (`batch_naive`, `batch_dqn`). Replay alone on the room: the run's numbers.
- Why it is allowed: Q-learning's target does not depend on the policy that chose the stored move. Reuse: each move is
  drawn about 32 times on average (32 per update x 10,000 updates it stays / 10,000 moves).
- Wrong idea: "replay is just a bigger batch". Check: can SARSA use it as is?

## 5. The target network
- Def. Worked: section 2's chase with the label from a frozen copy (`chase_frozen`): y stays, Q closes in.
- The cost: with C = 1,000, news from t20 travels about one move per copy (lesson 2: values spread one cell per sweep);
  a1 is 60 moves away: 60 copies = 60,000 updates at the least.
- Wrong idea: "the frozen target is correct" / "freezing cures the triad" (Tsitsiklis and Van Roy, Advanced).

## 6. DQN
- Def; the loop as a stepper on the big room (act, store, sample, label from the copy, step, copy every C).
- The ablation on the big room: 4 arms x 3 seeds (final RMS against Q*, largest |Q|, cells whose greedy walk reaches t20,
  moves from a1) and the Nature Extended Data Table 3 card (kept from the old page).
- Code: the update from the script. In an LLM: PPO's value head is trained like this (lessons 5 and 8 own the detail).
- Check: predict which single fix matters more.

## 7. Double DQN
- Def. Worked: probe numbers from the run (online and target Q at a cell) and the measured bias (mean max_a Q - V*) of
  DQN and Double DQN; Atari: van Hasselt et al. 2015 (overestimation in all 49 games; median 93.5% -> 114.7%).
- Formula, two lines of code. Wrong idea: "needs a second network". Check.

## Summary for later
- You can now; one sentence; slogan; formulas; the table of the five arms; GPI picture (evaluation: regression of a network
  onto labels from a frozen copy; improvement: the max in the label and ε-greedy acting); six core ideas; new terms.
- Still broken: the fog (lesson 5): Q-learning's greedy policy is deterministic, and in aliased cells every deterministic
  policy gets stuck; and the max over actions needs a small action set (an LLM has about 128,000 tokens).

## Advanced (the old Reading tab, kept)
A1 the DQN loop on Atari (3D) and the published recipe; A2 semi-gradient TD, the TD fixed point, kinds of approximator;
A3 the triad on Atari (soft divergence), Baird's counterexample, gradient-TD; A4 the target network as fitted Q iteration
(animation, FQI, counterexample); A5 overestimation with exact samples (van Hasselt Figure 2), Theorem 1; A6 dueling;
A7 prioritised replay; A8 multi-step; A9 distributional; A10 NoisyNet; A11 Rainbow and its ablation; A12 Ape-X, R2D2,
Agent57; A13 reading Atari numbers; A14 when to use value-based deep RL; A15 the big-room runs in detail (γ = 1 notes).

## Terms and symbols (where defined)
big room, (x, y) §1 opening and §1; function approximation, q̂, θ, weights §1; generalisation §1; TD target, label y §2;
semi-gradient §2; minibatch §2 (known from PyTorch); bootstrapping, off-policy, deadly triad §3; w (the toy's weight) §3;
replay buffer 𝒟 §4; target network θ⁻, C §5; DQN §6; overestimation §7; Double DQN §7; α, γ, ε, Q, V*, Q* re-defined
at first use (from lessons 0 to 3).

Changed 2026-12-23: section 2 calculates the loss before its gradient; section 6 follows one real turn of the loop; section 7 gives Double DQN's label on a real row. Core ideas unchanged.
