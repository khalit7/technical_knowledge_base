# Visualisation ideas: Value-based deep RL

The page's question: what goes wrong when Q-learning's table becomes a network, and which repair fixes which failure, with what evidence? A visual earns its place when it makes one failure or one repair measurable. Scores follow `.claude/skills/explainer-page/visuals/choosing.md` (0 to 2 per question; reproduction and computability count double; +1 for a before/after animation; build cost subtracted).

Existing visuals checked first: the parent root's Method atlas, Taxonomy and Milestones tabs (Atari tables with protocols, the Agent57 misprint); the archived long root's triad widget and maximisation-bias slider (`src/for_children/reading_full/`); the sibling Model-free prediction and control's Maximisation bias tab (Example 6.7 live, E[max of N normals]); the old Deep RL embed's "overest" widget.

| # | Idea | What it shows, what the reader does | Data and formulas | Placement | Score | Status |
|---|---|---|---|---|---|---|
| VB-1 | **Moving target against frozen target**, before/after animation | Two states whose features share a weight; exact expected semi-gradient updates; online target (C = 1) diverges, target network (C = 5) converges, "C = ∞" is fitted Q iteration; value-space plot of estimate and target, log-error chart of both runs, sliders C, replay share, α | Constructed example (labelled illustrative): features (1, 0), (2, 2); true values 9 and 10; online growth about 4% per update; Python reference | Reading §4 | 14 | built |
| VB-2 | **Deadly triad, w and 2w plus Baird**, before/after animation | Off-policy against on-policy distribution on S&B §11.2's example and Baird's seven states (expected updates, 1,000 sweeps) | S&B factor 1 + α(2γ − 1); Figure 11.2 right setting (α 0.01, w0); reproduces in shape (the book prints only curves) | Reading §2 | 14 | built (extends the archived root widget) |
| VB-3 | **Overestimation from function approximation**: van Hasselt et al. 2015 Figure 2 rebuilt, animated | Ten polynomial fits added one by one, their max, max − true, double estimator − true; three presets and a degree slider | Deterministic construction from the paper's text and footnotes; printed averages +0.61/−0.02, +0.47/+0.02, +3.35/−0.02 reproduced independently | Reading §5 | 16 | built |
| VB-4 | **C51 projection step by step**, with Algorithm 1 as printed against equation 7 | Shrink by γ, shift by r, clip, split to neighbours; DQN's scalar target as a dashed line; mass kept; r = 0, γ = 1 button | Equation 7 and Algorithm 1 of Bellemare et al.; illustrative two-bump distribution; finding: the printed pseudocode drops exact grid hits | Reading §9 | 13 | built |
| VB-5 | **Rainbow ablation, game by game** | All 330 bars of Figure 4 decoded from the PDF's vector rectangles; summary table (median, mean, hurt, helped, strongest, clipped), every game per component, one game across six components, predict-reveal on double Q | `inputs/rainbow_fig4_decoded.json`; validated (highlight = max in 55/55 games; medians rank as the text) | Own tab, summary bars in §11 | 13 | built |
| VB-6 | Extended Data Table 3 bars | Replay x target network on five games, relative or raw | Nature DQN, image table transcribed and labelled | Reading §4 | 9 | built |
| VB-7 | Prioritised replay probabilities and weights | α, β, proportional or rank; P(i), w(i), effective weight N·P·w | Schaul et al. eq. 1 and IS weights; illustrative TD errors | Reading §7 | 8 | built |
| VB-8 | "One agent, several medians" bars | DQN, Rainbow, QR-DQN medians under different protocols and tables, each bar labelled | Printed values: Double DQN Tables 1 and 2, Dueling Table 1, Rainbow Table 2, QR-DQN Table 1, IQN Table 1 | Reading §13 | 9 | built (static) |
| VB-9 | Soft-divergence rates by bootstrap target | 61/33/14/10% | van Hasselt et al. 2018 Figure 2 labels (transcribed) | Reading §2 | 6 | built (static) |
| VB-10 | Maximisation bias slider (E[max of N normals]) | | Already a tab on Model-free prediction and control | linked | | rejected: repeats a sibling |
| VB-11 | Atari leaderboard or per-game chart | | The parent's Milestones tab owns the Atari tables with protocols | linked | | rejected: belongs to the root |
| VB-12 | Rainbow median curves (Figure 3) | | Curves only; the method forbids reading curves | none | | rejected |
| VB-13 | Real DQN trained offline on a small task, with and without target network | Seeds on CartPole-like tasks often show no clear difference; a noisy result would teach less than the exact example and invite over-reading | | none | 6 | rejected for VB-1 |
| VB-14 | Dueling V/A decomposition widget | One example already in the text; nothing to move that teaches beyond it | | none | 4 | rejected |
| VB-15 | NoisyNet weight-noise toy | No published figure to reproduce; the effect needs a full agent | | none | 4 | rejected |

What the methodology lacked for this page: a rule for figures that are drawn as vector shapes. Decoding rectangle heights from the PDF is exact (unlike reading curves), and was validated against the figure's own highlighting; it is labelled "decoded from the figure".

## 2026-10-24 rebuild to the teaching contract
| # | Change | Why |
|---|---|---|
| VB-16 | **Hero: DQN's loop as a static annotated diagram** (`29_js_hero.js`, now the stage `40_js_sc_hero.js`), with a blue tag where each later fix acts (Double, dueling, prioritised, multi-step, distributional, NoisyNet). Three columns from 600 px, two below | The page is "one loop, six repairs": a structure, so a static diagram; it is the map every section returns to. Built |
| VB-14 | Dueling, revived as a **toggle-compare of end states** (`26b_js_du.js`, now the stage `41_js_sc_du.js`): V, A, A minus mean or max, Q, on the text's example V = 5, A = (1, −1, 3) | The rejection said "nothing to move"; the point is the two combinations (ranking survives, meaning of V does not), which a toggle shows. Built |
| VB-17 | **n-step corridor** (`27b_js_ns.js`): one slider n, four sweeps of synchronous n-step backups on 12 states | The only mechanism without a picture; exact (reach after k sweeps is k·n), defaults land on the ⌈12/n⌉ formula in the caption. Built |
| VB-15 | NoisyNet, revived as a **static structure**: factorised against independent noise for a 6 × 4 layer (`28b_js_nz.js`, now the stage `42_js_sc_nz.js`) | Shows why factorised noise costs p + q draws (rank one), the claim the text makes; values labelled illustrative. Built |
| VB-5 | Rainbow ablation moved from its own tab into Reading §10 (summary bars and table, one game across six removals, the predict; every game per component in a closed block) | It explains one mechanism (the ablation) at the moment the text discusses it. Moved |
| VB-2 | Triad widget (w, 2w and Baird) **removed**: Model-free prediction and control's Reading section 7 now owns the deadly triad with Baird's counterexample and each leg switchable | One owner per concept. The engine functions (`VBE.triad`, `VBE.baird`) stay in `21_js_vb_engine.js` and its checks, no longer drawn. Removed |
| | Real images | None: the canonical figures (Nature DQN Figure 1, Rainbow figures) are not openly licensed, and an Atari console photo would not teach the mechanism. |

## 2026-11-06 pass (split layout and 3D)
- Built: 3D hero (the DQN loop in space, one update, where each fix acts); 3D dueling head; 3D NoisyNet noise field (rank one against independent). The 2D hero diagram, dueling toggle and noise matrix were retired.
- Considered and kept 2D: van Hasselt et al.'s ten fits as ten plates in depth (depth would separate the fits but hide the sign of the error curve, which is the point); Rainbow's 6 × 55 ablation as a bar field (a heatmap reads better flat, and the summary is a ranking); C51's projection with the next-state plate behind the target plate (one return axis is enough); Extended Data Table 3 as a 5 × 4 bar field (a comparison along one axis).
- Built 2026-11-06 (v2 pass): Ape-X's 360 actors, one shared replay and one learner, then R2D2's sequences (section 11, `43_js_sc_ax.js`).

## Lesson 4 (2026-12-16): the Reading tab's figures on the big room

All from `big_room_dqn.py` or `lesson_numbers.py`; the VB figures above now sit in the Advanced tab, except VB-6 (Extended Data Table 3), which moved into the lesson.

| # | Figure | Kind | Section | Status |
|---|---|---|---|---|
| L4-1 | V* on the big room, the 106 given cells, the network's guesses, its errors | stepper (5 steps), world_draw grids | 1 | built |
| L4-2 | One move: Q(a1, down) and its label over ten gradient steps | stepper (4 steps), chart | 2 | built |
| L4-3 | The two-state triad: off-policy, on-policy, Monte Carlo, table; then the naive runs' largest Q on a log scale | stepper (7 steps), charts | 3 | built |
| L4-4 | One minibatch without and with replay | static, two grids | 4 | built |
| L4-5 | Moving against frozen label on the same move | static chart | 5 | built |
| L4-6 | DQN's loop, part by part | stepper (7 steps), diagram | 6 | built |
| L4-6b | The 4-version ablation: RMS error or largest Q, three seeds each | chart with a toggle, log scale | 6 | built |
| L4-7 | Expected max of m noisy estimates, the decoupled estimate, then the bias on the big room | stepper (4 steps), bars and chart | 7 | built |
| L4-8 | Generalised policy iteration with this lesson's evaluation and improvement | static | Summary | built |
| idea | Snapshots of max Q over the room during training (naive against DQN): the data are in `big_room_out.json` (`snaps`) | grids | 3 or 6 | not built: the curves already carry the point |

Added 2026-12-23: `l4-f6` keeps its loop diagram and gains a table of eight sampled rows that fills by column groups (stored row, label, prediction, after the step), the pattern of lesson 5's `pg-f8`. Rejected: a second figure for the iteration (it would repeat the loop's list).
