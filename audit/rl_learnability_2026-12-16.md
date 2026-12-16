# Can a newcomer learn RL from the RL pages? (analysis, 2026-12-16)

Khalid read Topic: rl and its eight children as his first RL material and could not learn the subject from them; he had to rewatch David Silver's course. This file records why, with evidence, and what could change. Nothing here has been applied yet.

## How it was analysed
- Plain text of all nine pages extracted (figures' step lists included); the root's opening and section 2 also looked at rendered, at 1400 px.
- Opinions consulted, each without this session's conclusions:
  - a fresh Claude subagent, given the pages, the rule files and the build history;
  - local qwen3.6 (27B class), given the root, the Model-free opening and the main rule files inline;
  - local qwen3.8, as a simulated newcomer (knows supervised learning and PyTorch, no RL) reading in order and naming the first sentence where it got lost, per section. Three runs: today's root cold; the root's long version of 2026-10-04 (commit e88cccbfe, foundations sections); and Model-free after reading root sections 1 and 2 and Dynamic programming first.
  - Codex could not be consulted: the account reports the free plan, and gpt-6-astra, gpt-6, gpt-5.5, gpt-5.4 and gpt-5 were all refused.
- The simulated reader is a weak proxy (a 27B model, one run each); its scores are used only to compare versions, and its first-lost points were checked against the text.

## Verdict
A genuine problem, concentrated in two places: the **entry point** (the root) and the **opening of every page**. Read in order, the bodies of the children are much better: Model-free scored 3 to 5 out of 5 per section after the root and Dynamic programming, against 1 to 2 for the root read cold. All three consulted models reached the same verdict independently.

## Evidence
- **The root is a map, not a lesson.** Its first sentence, "Every RL method estimates the same thing, the expected return that the Bellman equation describes ... a learned critic, a search, a group of answers", uses "expected return" and "Bellman equation" 24 and 53 lines before defining them. "Critic", "advantage", "baseline", "GAE" and "PPO" appear from the first screen and are only glossed in passing in section 4. Section 2 puts a ten-row table (DQN, REINFORCE, actor-critic, PPO, AlphaZero, MuZero, GRPO, RLVR...) straight after the Bellman equation, about five minutes into first contact. The hero is a 3D map of named boxes, which the contract's own 2026-11-19 rule now forbids.
- **Every child opens with the destination.** Each spends 800 to 1,000 words (3.5 to 4.5 min) before section 1 on an "idea in one screen", a hero figure that steps through every method at once, a New terms list and a table of all its methods: Model-free names 11 methods before teaching any, Policy gradients 12, Offline 10.
- **The spine is the expert's summary.** "One target, many estimators" is the unified view that Silver gives at the end of his Monte Carlo and TD lecture, after the methods are taught. Here it opens the root and organises every child.
- **No running example.** Ten-armed bandit, student MDP, 4 x 4 gridworld, corridor, random walk, cliff walking, blackjack, Atari, pendulum, GSM8K: each page picks its own.
- **Dense prose carrying proof-of-work.** Sentences hold three to five facts plus a citation, a section cross-reference and a label ("derived", "illustrative"); reproduction notes sit in the teaching text ("the book's plot must be cut off there; it does not say").
- **No link to what he knows.** No page says that a TD target is a regression label behind a stop-gradient, or that the policy-gradient loss is cross-entropy weighted by the advantage; no core algorithm is shown as code to run; he never watches an agent go from random to good.
- **Intuition gaps inside good bodies.** The simulated reader, in order, followed the equations of Model-free but not why bootstrapping works or what eligibility traces do (sections 2 and 7 scored 2 and 3).
- **The older long root taught the foundations better.** Its sections on the loop, returns, the MDP, and V, Q and Bellman scored 2 to 4, against 1 to 2 for today's sections 1 and 2.

## The rules and process that caused it
| Cause | Where |
|---|---|
| The 2026-10-24 rebuild brief sets the goal as "Khalid (MSc-level AI engineer with production LLM experience, a visual learner) understands the subject deeply in the least time", and never says the topic is from zero. The original build brief said "For this topic he asked to be TAUGHT FROM ZERO". All nine RL pages were rebuilt with the newer brief | `orchestration/briefs/rebuild-page.md` against `common.md` |
| "Open with the answer ... Where the subject is taught from zero, the opening still states where it ends up"; a child opens with "the core idea, the hero figure, then an 'in one screen' summary or comparison table"; "New terms" sits at the top | `teaching/page-quality.md`, `page-kinds/topic-child.md`, `teaching/teaching-contract.md` |
| The root became a map ("A root is a map, comparisons, definitions and child cards. It never re-teaches a child"), after Khalid's 2026-10-04 request for a quick overview. No page was then given the job of teaching the basics slowly | `topic-root.md`, `teaching-contract.md`, `topic_rl/src/README.md` |
| "Each fact said once"; restatement and recaps are `fat`; "Writing below the reader" is a fault, with no rule against writing above him; expertise reversal ("skip to what is different") | `page-quality.md`, `teaching-contract.md` |
| The knowledge ledger: "Delete only fat", "rewrite for density"; a child "owns every detail" of its subject, so the Reading tab tours every variant (Ape-X to Agent57, TRPO to SAC, Dr. GRPO to GSPO) | `teaching-contract.md`, `topic-child.md` |
| The RL spine breaks the rule that already exists: "use comparison axes as the organiser only when the things compared are already known"; the same file asks for a single concrete running example | `understand/curriculum.md` |
| The only comprehension check is the author agent asking itself "Could Khalid, starting at his stated level, follow every section?"; every other check is mechanical | `page-quality.md`, `build/checks.md` |

Smaller tensions: "No glossaries" against a New terms list on every page; "Each core paragraph opens with its claim" (for the buddy's anchors) favours statement-first over intuition-first prose; `reader.md` still says he reads on a phone.

## What could change
Two options, for Khalid to choose between (the second reverses his 2026-10-04 decision that the root be a quick overview):

**A. Light fix (keeps the pages as they are, fixes the entry and openings).**
1. The root's Reading tab becomes an on-ramp lesson, about 40 to 60 min: a tiny gridworld agent visibly learning; the loop, reward and return on that grid; policy, value and model drawn on the same grid (Silver's maze, three ways); one Bellman backup by hand on two cells; then the eight pages in plain words. The map, the three-axes table and the method table move to a "Map" tab, read after the pages.
2. Each child opens with the problem it solves and a concrete case; the "in one screen" summary, New terms and the method table move to the end ("Summary for later"), or into a closed "Already know this?" block at the top.
3. One running world (cliff walking or a 4 x 4 grid) shared by Dynamic programming, Model-free, Value-based and Policy gradients, so each new method is seen against the last on the same ground.
4. Plain intuitions where the reader got lost (bootstrapping, traces, the triad), the PyTorch counterpart of each core update, and 20 lines of runnable code per core algorithm.
5. Citations and reproduction notes move out of the teaching sentences into a sources line or closed blocks.

**B. Full learning path.** Everything in A, plus each child's Reading tab rewritten as one lesson in Silver's dependency order (DP, MC and TD prediction, control, function approximation and DQN, policy gradients to PPO, exploration, model-based, offline, RL for LLMs), each with: "so far" recap, the question, the previous method failing on the shared world, the idea, worked numbers, then picture, then formula, code, a learning curve, and "what is still broken". Variants (n-step and lambda, Double Q, importance sampling, Rainbow to Agent57, TRPO, DDPG, TD3, SAC, the GRPO fixes) move to an "Advanced" tab. The ledger keeps every unit but may place it in the reference tabs.

**Rule changes either way** (try them on RL first, then on the shared rules):
- Every brief, including `rebuild-page.md`, carries the reader's level for the topic from `reader.md` ("from zero" for RL).
- On a from-zero topic: open with the problem and a concrete instance; the destination summary goes at the end; a short recap opens each page; restating a foundation in one line where it is used is not fat; a budget of about one mechanism and three new terms per section.
- A from-zero spine is a concrete object or journey, never an abstraction (correct the RL row in `curriculum.md`).
- A from-zero root's Reading tab is the on-ramp; the map is a tab.
- A comparison visual of many methods comes only after each has been taught.
- A new check, the cold read: a fresh model given only the stated baseline reads the page in order and lists every term used before it is defined and every step it could not follow; each item is fixed or answered. Khalid's own reading stays the final check.

## Decided (Khalid, 2026-12-16)
- Option B, and the shared rules changed now (`.claude/skills/explainer-page/teaching/teaching-contract.md` and the files it names; evidence in `teaching/evidence-for-teaching.md`; review in `build/review.md`).
- Most topics are taught from zero; other pages will be redone one by one, on request.
- "In the least time" dropped from the goal: he is happy to spend more time; ambiguity is what wastes it. More words is not the fix.
- The root becomes a light lesson 0; a new synthesis page, read last, carries the overview and the comparisons (Silver's unified view, generalised policy iteration with what each method swaps, the axes, taxonomy, atlas, milestones).
- Exercises are allowed when always one click to skip; page splits are Claude's call.
- He learns RL to use it with LLMs: each lesson shows its core algorithm in the LLM setting in a few lines.
- Where he got lost (his buddy questions, read with permission): what α was; what the numbers in a figure were; the setup of Figure 4.1; when the expectation is taken; why Q is a lookup and V needs a model; value against the reward next to it; whether the λ-return is TD(λ); whether γ = 1 is safe when an LLM answer may not end soon; and he asked for Silver's policy-iteration diagram.
