# Visual ideas: Choosing an agent design (December 2026)

Central question: what do you build first, what do you leave out, and how would you know?

## Built
1. **The whole agent on one picture** (section 1): a walk in eight steps, the ring window, model, gate, tools, result, then the end, the disk and what stands around many runs. The step list on the left carries the links to the lessons.
2. **Eight comparisons as arrows** (section 2): solved without the part (ring) and with it (arrow), each with its own grey band of equal batches. In points of 100. Rows of different batches are not ranked on one axis; an earlier version did that (24 dots, sorted) and was dropped after the review.
3. **Who chooses the next step** (section 3): one reply, fixed path, free loop, several agents, with solved tries.
4. **Six answers, one design** (section 4): a chooser that applies the rules of the table and nothing else.
5. **Model or harness** (section 6): spread of success and price, and the gain from managing old results at three sizes of window.

## Not built
- A 3D stage: nothing here has depth. A ranking of products: we did not compare them. A chart of prices for each part: equal runs differ by up to 15%, most bars would show nothing.

---

# The older page: visual ideas for Other coding harnesses (October 2026)

Central question: what does each open harness decide differently around the same loop, and what does each decision cost when a model goes wrong?

Scores out of 14 as in the methodology (teaches the mechanism, real data, interaction earns its place, phone-friendly).

## Built
1. **Action boundary, before/after on the same input (Reading section 1)** (13). Two recorded runs of mini-SWE-agent's text mode with Claude Haiku 4.5 through `claude -p`: reply passed through untouched vs cut after the first action block. Step through model calls side by side; action blocks and model-invented output highlighted; running counters (blocks written, replies refused, output tokens). Real recordings, no simulation. Khalid's preferred shape (same input, mechanism toggled, step controls).
2. **Every run as a bar (Reading section 8)** (10). Input tokens summed per run, coloured by outcome, click-through to the run.
3. **Run board + call strip + call inspector (tab Same task, every harness)** (12). The wire view of every run from the logging proxy or the claude -p adapter log: per call kind (main, subagent, title, commit message, history summary, condenser, compaction), tokens, the last message the model was answering, the reply, the tool calls; for adapter runs the text before and after the cut.
4. **First-request anatomy (same tab)** (11). System prompt, tool definitions and user content in characters as sent on the wire, per harness, with the tool table and the prompt text readable. Answers "what does a harness cost before the model does anything".
5. **Repo map lab (tab)** (12). Aider 0.86.2's own RepoMap on mini-SWE-agent v2.4.6's source: PageRank bars for three situations (nothing in chat, a file in chat, file plus message) animated as a before/after sequence, four token budgets with the real map text and which files made the cut.

## Added in the 2026-10-24 rebuild
6. **Hero: one loop, five choices, beside the shared-task outcome** (static SVG): the whiteboard picture of the page.
7. **How each run ended** (strips of classified calls from `derive_ends.py`): stop rules and loop guards on real data.
8. **Matcher ladders** (static): from nine fallbacks to none, and what the model is told on failure.
9. **Compaction: what survives** (static, to scale for Gemini CLI and opencode only).
10. **Containment grid** (static): isolation default against approval default, with headless moves.
11. **Where the loop runs** (static): terminal, cloud agent, hosted loop.
Moved inline: first-request anatomy and the repository map (now SVG); the run bars redrawn as SVG.

## Rejected
- **A 9-axis comparison matrix**: the parent topic's Harness atlas owns it; this page links it and goes deeper per harness.
- **"One fix, six edit formats" again**: the atlas has it; this page shows real edits from the recordings instead (SEARCH/REPLACE verbatim, Codex patch to the grammar).
- **A simulated matcher ladder (opencode's nine replacers vs Gemini's four vs Aider's)**: would need faithful ports of three codebases; a static, sourced description was judged enough. Candidate for later: run the real matchers offline (aider in Python, opencode via its TypeScript) on a set of drifted SEARCH strings.
- **Wall-clock comparisons**: the local MLX server was shared with other agents; seconds are shown per call but not ranked.
- **Star-count or release timeline charts**: they go stale in weeks and teach nothing about mechanisms.

## What the methodology lacked
A rule for runs on a weak model whose purpose is to expose harness behaviour rather than to rank: label them as demonstrations, show the mechanism that failed (refused reply, repeated call, prose instead of a tool call), and never aggregate them into a score.

## 2026-11-06 (split layout, renderer v2)
- Built: Fig. 1 runs as rows of call blocks (height prompt tokens); Fig. 2 matcher ladders as glass plates in depth; Fig. 3 approval plates and sandbox walls per harness, default against headless; Fig. 4 harness parts gliding between your side and the provider.
- First try of Fig. 2 ran the ladders left to right with plates facing sideways: seen from the front the plates were slivers. Turned 90 degrees so each tool is a column of plates facing the camera.
- Rejected as 3D: the first-request anatomy as towers of characters (one axis reads better flat), compaction (schematic), the run cost bars and the run-ending strips (the hero already shows calls in depth; the strips carry the end reasons and open a run on click).
