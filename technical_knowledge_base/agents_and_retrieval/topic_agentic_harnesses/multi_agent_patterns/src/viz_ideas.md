# Visuals of lesson 9 (26 December 2026)

| section | visual | why this kind |
|---|---|---|
| start | the two recorded halves and the error, marked | the mistake is in two words; a drawing would hide it |
| 1 Interface | bars: right halves that also fit together | one share for each arrangement |
| 2 Second agent | stepper with two windows | the change is the point: what goes in, what comes back, what is thrown away |
| 3 Brief | two real briefs with their reports | the text is the subject |
| 4 Search kept apart | four bars: window and tokens read, without and with a helper | the one goes down, the other up |
| 5 Equal tokens | double bars: named when faulty, named when sound | the distance between the two is what counts |
| 6 Reviewer | the same question in two windows, recorded | the text is the subject |
| 7 One writer | stepper: two writers, one writer, and a reviewer | who may change the project |
| 8 Handover | stepper: handover, agents as tools | who has the conversation |

3D: none of ours; depth would carry nothing here. The older page's four stages stand in Advanced.

# The older page

# Visualisation ideas: Multi-agent patterns

Method: `.claude/skills/explainer-page/visuals/choosing.md`, and `.claude/skills/explainer-page/page-kinds/topic-child.md`. The page explains mechanisms that replaced or compete with each other (one loop against several; handoff against agent-as-tool; debate against voting), so each gets a before/after view on the same input, drawn from real recordings.

## What the text needs to be understood
1. What "who decides" and "who sees what" mean for each pattern (shapes).
2. Why a single loop fails on wide material (context growth, skipped reading) and what isolation changes, in time and in tokens.
3. What a handoff passes to the next agent compared with an agent called as a tool.
4. Why parallel writers fail (implicit decisions), concretely.
5. Whether debate beats voting at equal cost.
6. Where the money goes (fresh, written, cached, output).

## Built (ranked by teaching value)
| # | Idea | Where | Data | Score (insight/fidelity/effort) | Why it earns its place |
|---|---|---|---|---|---|
| 1 | **Lanes replay**: one row per model loop, one bar per call (height = context sent, to one scale), a time cursor with play/pause/step/scrub/speed; toggle single / lead + 6 / fan-out / blackboard / Sonnet single, all on the same clock | Reading 3 (animated), Audit lab (static, every run) | redacted stream-json: timestamps and per-call usage | 5/5/3 | The before/after of the page: the single agent's bars climb toward the window line while the workers stay low and run side by side |
| 2 | **Request stacks for handoff vs agent-as-tool**: step through every request the local model received (proxy log), new messages outlined, with what it answered | Reading 6 | logging proxy around mlx_lm.server | 5/5/3 | Shows literally that the specialist gets the whole history in one design and a generated sentence in the other, and the SDK's "Multiple handoffs detected" tool result |
| 3 | **Two halves side by side** with the names each writer produced and read highlighted, plus the merged output | Reading 7 | the files the writers wrote, the hidden check's output | 5/5/2 | Makes "implicit decision" concrete: `length` against `word_count` |
| 4 | **Accuracy against tokens** scatter for five aggregation methods on the same calls; exact vote-of-k curve; debate transition counts; puzzle grid with per-call answers diffed letter by letter | Reading 8, Debate lab | 270 recorded calls | 4/5/3 | A paired comparison, so the gaps are not sampling noise between methods |
| 5 | **Pattern picker**: eight small diagrams (control arrows solid, passed content dashed) with who decides / who sees / cost shape / examples | Reading 1 | definitions, sourced | 4/4/2 | The vocabulary of the page in one card |
| 6 | **Cost by component** stacked bars per design (fresh, written, cached, output), cache-write price implied from the reported total | Reading 9 | result.modelUsage | 4/5/1 | Shows the square-law term is cheap under caching and output/thinking dominate |
| 7 | **Found/missed matrix**: 16 planted bugs x every run | Audit lab | answers vs key | 3/5/1 | Shows which bugs the single agent never looked at |

## Rejected
- An animated message-passing "swarm" graph: no recorded data would drive it; it would be decoration.
- A token calculator with sliders for T, k, g, S: the formula is in the text and the real bills are shown; a free calculator would invite numbers the page cannot check.
- Simulating debate dynamics: the recorded transitions are better evidence.
- Recording Claude Code agent teams: they are not spawned in `-p` or SDK sessions (docs), so they would need an interactive session.

## Inspiration
- DeepSeek MLA explainer (before/after on one input, controls) for the lanes and the handoff stepper.
- The parent page's Orchestration lab lane view (single vs lead + subagents) extended to seven designs and more agents.

## What the methodology lacked here
- Guidance for comparing designs whose runs vary a lot between repeats: shown here by listing every run's value rather than a mean alone.
- Guidance on answer keys that are themselves imperfect: here the generator left two defensible kinds of "extra" report, so the page reports recall against the key and classifies extras instead of calling them false.

## Added in the 2026-10-24 rebuild (teaching contract)
- **Hero: pattern map** (`30_js_hero.js`): every pattern placed by who decides (your code, a model, nobody) and what each loop sees (its slice, or the shared history or store), each box carrying what it did here, green, red or amber. Static annotated diagram (structure); results computed from the recordings, not typed. Transposes to one band per decider below 600 px.
- **MAST failure modes to scale** (`30_js_mast.js`, Reading 10): 14 modes in 3 categories, bar length = prevalence over 1,642 traces as printed in arXiv 2503.13657 v3 Figure 1 (redrawn, not embedded: the paper is CC BY-NC-ND), category totals derived; the nearest case among this page's runs outlined.
- **Debate lab tab removed**: its content (methods table, vote-of-k bars, transitions, puzzle grid) explains one mechanism, so it moved into a closed block under the section 8 chart.
- Rejected again: a real image. Nothing physical to show; the papers' figures are either under NC-ND licences or diagrams this page already draws from its own data.

## 2026-11-06 rollout (split layout, renderer v2 stages)
| Visual | Kind now | Why |
|---|---|---|
| Fig. 1, every pattern on one floor (`40_js_sc_map.js`) | 3D stage, 10 steps | Replaces the 2D hero map and the pattern picker (#5): the map's two questions become the floor (columns who decides, rows what each loop sees) and each pattern stands in its cell as a small machine; the camera moves in on one per step and dots flow where work goes out and results come back; the last step colours each cell by its measured result. |
| Fig. 2, the audit on one token scale (`41_js_sc_aud.js`) | 3D stage, 6 steps | Context is a height: the 48-module pile against the 200,000-token window, then each loop's largest context for run 1 of one agent, Sonnet, lead + 6, fan-out and blackboard. All heights recorded. |
| Fig. 3, the support message request by request (`42_js_sc_ho.js`) | 3D stage, 3 / 3 / 6 steps with a mode toggle | Replaces the stepper (#2) as the driver: the message stack moves with a handoff and stays behind with agents as tools; the stepper's text viewer stays beside the step list. |
| Fig. 4, thirty puzzles as a field (`43_js_sc_deb.js`) | 3D stage, 5 steps | Every recorded answer as a tile (tall green right, flat red wrong): samples, votes, debate round with the changed answers lit, the debate majority, the judge. |
| Lanes replay (#1) | 2D widget, no autoplay | A 48-frame replay: the reader drives it (long-replay rule); a timeline reads best flat. |
| Check-round bars, two halves, accuracy against tokens, cost bars, MAST bars, Audit lab | 2D, right column | Numbers on an axis, code and text: flat is clearer. |
Rejected this pass: a 3D cost-column chart for section 9 (numbers on an axis; the bars already say it), a 3D version of the lanes (a timeline).
