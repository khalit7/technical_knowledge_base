# Visualisation ideas: Model-free prediction and control

Question the page makes measurable: what stands in for DP's expectation (MC return, TD target, n-step / lambda blend, SARSA's A', Q-learning's max, importance-weighted return), and what each choice costs in bias, variance and online reward. Scores follow `.claude/skills/explainer-page/visuals/choosing.md` (0-2 each; reproduction and computability x2; +1 animation; cost subtracted).

| # | Idea | Placement | Score | Reproduces | Decision |
|---|---|---|---|---|---|
| MF-1 | One episode, four learners (MC, SARSA, Expected SARSA, Q-learning on the same recorded episode, small cliff), before/after per step, counters | Reading, inline | 15 | Worked SARSA -53 / Q-learning -5 logic on a whole episode; checked by recompute.py | built |
| MF-2 | TD or Monte Carlo (Example 6.2, Figure 6.2) | tab | 16 | shape; start error sqrt(1/18) | reused from Topic: rl lab |
| MF-3 | n-step and TD(lambda) (Figures 7.2, 12.3, 12.6) | tab | 14 | shape | reused |
| MF-4 | Cliff walking (Example 6.6) with exact eps-greedy return -50.80 | tab | 16 | shape + exact | reused |
| MF-5 | Maximisation bias (Figure 6.5) with one run animated and E[max] widget | tab | 15 | shape; 10 B actions assumed (book: "many"; Zhang uses 10) | built |
| MF-6 | Importance sampling: Example 5.4 (Figure 5.3) with exact state value; Example 5.5 (Figure 5.4) | tab | 15 | Example 5.4 value independently (-0.277204 vs -0.27726); figures in shape | built |
| MF-7 | lambda-return weights slider on the worked episode | Reading | 9 | 0.625 worked value | built (from old embed) |
| MF-8 | One transition, two targets calculator (+ Expected SARSA) | Reading | 8 | -53 / -5 | built (from old embed) |
| MF-9 | Cliff edge fall chance (eps, m, k) | Reading | 7 | 0.776, 22% | built (from old embed) |
| MF-10 | Which method decision tree | Reading | static | old embed | built |
| MF-11 | Blackjack MC ES policy against the exact optimal policy (Figure 5.2) | tab | 12 | would need the book's policy read off an image; millions of episodes to settle near-ties | rejected for cost; candidate if Khalid wants MC control shown live |
| MF-12 | Expected SARSA step-size sweep (Figure 6.3) | tab | 10 | asymptotic curve needs 100,000 episodes per setting | rejected (phone cost); Expected SARSA offered as an agent in the cliff tab |
| MF-13 | Quiz / flashcards like the old embed | Reading | n/a | n/a | kept as a collapsible "Check yourself" list (content carried, no scoring UI) |

What the methodology lacked: guidance for a figure whose free parameter the book leaves unstated (number of actions in B, cliff alpha): expose it as a control, label the default as assumed with a source for the choice, and test only claims that hold across it.

## 2026-10-24 rebuild
| # | Idea | Placement | Decision |
|---|---|---|---|
| MF-2 to MF-6 | the five experiment tabs | Reading, inline beside their sections (1, 2, 4, 5, 6) | moved: each explains one mechanism |
| MF-10 | Which method decision tree | Reading | removed: the section 8 table says the same in one screen |
| MF-13 | Check yourself list | Reading | removed: no quizzes under the teaching contract; every answer restated a section |
| MF-14 | Hero: the two choices of a target (how far it looks along one trajectory; which next action it trusts) | Reading, top | built, static annotated diagram |
| MF-15 | Baird's counterexample with the three legs of the deadly triad as switches, largest |value| over 1,000 expected sweeps on a log axis | Reading, section 7 | built; defaults reproduce Figure 11.2 (right) in shape (w8 335, w1..w6 114, w7 6.85), checked by recompute.py |
| MF-16 | The w, 2w two-state divergence animated | section 7 | rejected: Value-based deep RL already draws it; the numbers (10, 11, 12.1) are one sentence here |
| MF-17 | A paper or book figure as an image | any | rejected: every canonical figure is rerun live; no physical object to photograph |

## 2026-11-06 pass (split layout, 3D stages, autoplay)
| # | Idea | Placement | Decision |
|---|---|---|---|
| MF-14b | Hero as a 3D stage: the walk as a lattice of states by time with value bars, each target a bar on a shelf behind V(C), then the cliff transition's three targets | Reading, top | built (`37_js_sc_hero.js`), replaces the static hero |
| MF-1b | One episode, four learners as four grids side by side in depth, four action-value bars per cell, seven explained stretches | section 4 | built (`38_js_sc_four.js`), replaces the 2D animation and its learner toggle |
| MF-18 | On phones, stack the four grids in one column | section 4 | rejected: the stage is height-limited on a phone, so each grid came out smaller than in the 2 x 2 layout |
| MF-19 | Baird's counterexample as a 3D star of seven states with growing value bars | section 7 | rejected: the message is growth on a log axis, which the 2D chart shows; the switches stay |
| MF-20 | Cliff lab's 4 x 12 grid in 3D | section 4 | rejected: the four-learner stage already shows the cliff in 3D; the lab's job is the 500-episode learning curve |

## 2026-11-19 visual pass (3D step fixes)
- Hero (`37_js_sc_hero.js`), step 8 (three targets for Q(S, right)): crowded at 1400 px (the target shelf sat against S, the Expected SARSA label on S's square, four S′ labels and the full cliff around the streams). The shelf moves further back (z -2.75) with the camera framing it, the cliff recedes to .25 and S′ names only the two values the targets use (down -100, right -4; up and left are named at step 7). Step count and list text unchanged.

## Lesson 3 figures (2026-12-16 rebuild; Reading)
| # | Idea | Placement | Decision |
|---|---|---|---|
| ML-0 | The hidden model: route policy and a1's three unknown outcomes | Reading, opening | built (static) |
| ML-1 | Monte Carlo on five seeded walks, 7 steps | section 1 | built (stepper) |
| ML-3 | TD(0) on the same walks, 6 steps; plus a timeline of which cells change per move, TD against MC | section 2 | built (stepper + static) |
| ML-4 | Three targets for V(a1) on one axis: returns, TD with true values, TD with the agent's estimates | section 3 | built (static) |
| ML-5 | lambda slider: weights of G(1) to the return and the lambda-return on walk 1 | section 4 | built (widget) |
| ML-6 | The cliff and three paths (7, 9, 11 moves) | section 5 | built (static) |
| ML-7 | One SARSA update from the optimal Q (-5 to -56.5) | section 6 | built (stepper) |
| ML-8 | Q-learning's update on the same move, then 100 x 500 walks: paths and reward curves | section 7 | built (stepper; computed on first view) |
| ML-9 | Importance sampling on the cliff: ratios per move, weight 0 off the path, the average -7 | section 9 | built (stepper) |
| ML-10 | GPI picture with this lesson's two swaps | summary | built (static) |
| ML-11 | A 3D hero for the lesson | rejected: depth carries no information here; every figure is 2D |
