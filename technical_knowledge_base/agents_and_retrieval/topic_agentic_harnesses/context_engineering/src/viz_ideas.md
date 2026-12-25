# Visuals: The context window (lesson 6, 2026-12-25)

| Figure | Section | Kind | Why |
|---|---|---|---|
| two readings of one file | start | static bars against the limit | the problem, seen |
| the window before reply 4, opened | 1 | static, real text | who put what there, how long each part is |
| 30 windows, one column each | 2 | animation, 30 steps | the jump at reply 17 and what it costs after |
| blocks from the cache | 3 | animation, 4 steps | the hand count, drawn |
| a clock at the front, at the end, none | 4 | buttons | one changed line and what it does to every reply |
| fifteen full windows | 6 | static bars | results fill them |
| other code in front | 7 | static bars with ranges | our test |
| three limits on a result | 8 | static bars with ranges | our test |

Not drawn: the price table (a table is enough); a simulator of our own (the older one stands in Advanced, B2).
The figures below belong to the older page and stand in Advanced B0 to B11; the repository map (A5) came from other_coding_harnesses.

# Visualisations: built and rejected

What the text needs to be understood: what fills one request and in what order; why order decides the cache bill; how big tool outputs become small; what compaction does to a session and what it loses; what a skill costs against a memory file; what a subagent keeps out of the parent; how recall changes with length.

## Rebuild of 24 October 2026
- **Hero** (new, static annotated diagram): one request in assembly order with the cached-prefix bracket and the section number of each lever on the block it acts on; the stores outside the window to the side. The whiteboard picture the rest of the page elaborates.
- **Memory stepper** (new, section 8): one changing fact through four stores, session by session, real stored text from the recordings, then the question and each store's answer; dashed outlines show the end state so step 0 already shows the whole picture. Chosen over the absorbed page's three separate animations (Mem0 before/after, Graphiti edge timeline, Letta stepper) because one shared input compares the four write policies directly.
- **Moved inline:** the cache simulator, the compaction session viewer, summaries and answers (closed), the needle grid (now SVG).
- **Converted to SVG:** every HTML bar chart.
- **Not carried:** the LOCOMO dispute dot-plot animation (a static table with runner and date says the same, and the dispute is not this page's subject) and the Memory lab's per-answer matrix (interface over data kept in `memory_layers/recordings/`).

## Built before the rebuild (score out of 10 for teaching value, real data, interactivity)
1. **Compaction call by call, before/after (Reading s4, Compaction lab)**: 9. One column per real model call, to scale, play/pause/step/scrub/speed, captions from the recording (user message, tools, compaction event); toggle between a compacted session and the uncompacted control of the same task, and the automatic big-history pair. The mechanism replaced (unbounded growth) against the one that replaced it (summary and restart) on the same task, which is the DeepSeek MLA before/after pattern this knowledge base asks for. Starts at the last call under reduced motion.
2. **Cache simulator (Cache lab)**: 9. The documented rules (order, breakpoints, 20-position lookback, minimum length, lifetimes, prices) applied block by block to a session you configure; animated call by call with the request drawn as blocks coloured read, written or fresh; cumulative cost with and without caching. Checked against the eleven recorded one-call runs: the read boundary reproduces by construction for the static run and independently for the three others.
3. **Recorded cache placement (Reading s2)**: 8. Eleven real calls as stacked bars with their input-side cost: the clearest single picture of "volatile last".
4. **Tool-output policies on one log (Reading s3)**: 8. Measured tokens on a log scale with a dot for whether the five relevant lines survived.
5. **Window budget switcher (Reading s1)**: 7. Six recorded `/context` breakdowns as one stacked bar each.
6. **Skill against CLAUDE.md (Reading s5)** and **subagent isolation (Reading s6)**: 7 each. Simple bars of measured startup context and of main window, subagent window and total processed.
7. **Needle grids (Needle lab)**: 7. Graded cells per task, depth or seed, and length, click for the reply; two models.
8. **Summaries verbatim with fact chips (Compaction lab)**: 8. The text the next model call is told to continue from, with the three headings that matter highlighted.

## Rejected
- A re-implementation of the parent's budget model or startup-context bars: the Trace and context lab owns them; linked instead.
- A toy compaction animation with an illustrative window: the parent already has one; this page forced real compactions instead.
- A heatmap of needle depth against length in the classic Kamradt style for Haiku: all green at these lengths, so it would say nothing; the grid keeps tracking seeds, where the failures are.
- A token-by-token tokenizer view: interesting (the same log is 228K tokens to Haiku 4.5 and 305K to Sonnet 5.5) but not central; one sentence carries it.
- A live cost calculator for compaction: one measured table says more than a model with guessed inputs.

## Data and formulas
- Input-side cost: fresh x $1 + 1-hour write x $2 + read x $0.10 per million tokens (Haiku 4.5 list prices, FACTS.md, platform.claude.com pricing read 5 Oct 2026).
- Hidden compaction call (automatic run): session `modelUsage` input minus the sum of the streamed calls before the first result record.
- Policy token counts: input tokens of a one-call Haiku session with the text as prompt minus the same with a one-character prompt (529).

## What the methodology lacked here
Recorded agent sessions are paths, not samples: a before/after on "the same input" means the same task, not the same trajectory. Every pairing here says so on the chart.

## The 2026-11-06 pass (3D stages, renderer v2)
- **Built in 3D**: Fig. 1 the window as a tray of layers (the hero), Fig. 2 the cached prefix and what invalidates it, Fig. 3 compaction call by call, Fig. 4 a subagent's separate window. Each is spatial in the sense the skill means: segments of one request in order, rows of calls against a cache, windows side by side.
- **Tried and changed**: the hero first stood the request up as a column against a 200K-tall window; at to-scale heights the first three steps were flat slabs and the full window a thin pole in a wide card. Laid flat as a tray, the 200K window runs across the card and the close view shows the startup layers.
- **Kept 2D**: budget switcher, policy bars (log), skills bars, needle grid, memory timeline, the two widgets (cache simulator, session replay): numbers on axes or reader-driven runs.
- **Not built**: a 3D memory-layer stage (four stores as lanes over twelve sessions): the content is a timeline of validity windows, which reads best flat.
