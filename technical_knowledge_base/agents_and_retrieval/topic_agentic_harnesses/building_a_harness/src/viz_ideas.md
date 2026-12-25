# Visualisation ideas: The loop (lesson 2)

## The lesson (December 2026)
1. **Six laps of one run** (section 1, animation, `lp-lap-card`): the list of messages grows, the bar shows what was read for the newest reply. Real texts.
2. **One set of runs, any limit** (section 4, slider, `lp-cut-fig`): how 230 tries end at 1 to 60 calls. The reader sees green stop growing while the wrong "done" goes on.
3. **Tokens against calls** (section 6, bars, `lp-tok-fig`).
4. Real texts as cards (start, 2, 3) and as lists of calls (5, 7, 8), written into the HTML by `build_lesson.py`.

Rejected: a diagram of the loop as a circle (the code is shorter than the circle and says who does what); a simulated circle in section 5 (a real one exists); an animation of the person's stop (a list shows it).

The rest of this file is about the older page, now in Advanced. Its items 1 to 6 moved to lesson 1.

What the text needs: (1) what a tool call physically is, below the API; (2) why the turn must end at the action, before/after on the same input; (3) when a batch of calls is safe to run concurrently; (4) what streaming and an interrupt look like in time; (5) whether error wording matters; (6) how edit formats compare on the same edits, and how much the applier matters; (7) when a loop should stop, with real runs.

## Built (score out of 10: teaches / real data / not done elsewhere)
1. **One tool call end to end, in tokens** (Reading 1, animation, 9/10/9). Seven stages on real tokens of a recorded turn (request JSON, rendered system turn with tools, prompt, generated call, end-of-turn token, parsed tool_calls, results as a user turn). Toggle "boundary ignored" replays a recorded continuation past `<|im_end|>`: a before/after on the same input. Inspiration: the DeepSeek MLA explainer's step controller (this knowledge base) (RD.anim).
2. **Token view tab** (8/10/9). All 1,531 tokens of the fifth request, coloured by kind, with the four earlier request ends marked and a stacked bar per call; click a token for its id. Shows the re-tokenisation quirk (three newlines merged) found while building it.
3. **Boundary bars** (Reading 2, 9/10/8): share of samples that invented an observation, text protocol with and without a stop sequence and the native template continued past the end-of-turn token.
4. **Parallel-call bars** (Reading 3, 6/10/8): replies with one, two, three calls per model, from 22 parent recordings and 16 local runs.
5. **Streamed run on a time axis** (Reading 4, 8/10/10): message bars, tool-argument streaming segments, result dots; shows Claude Code executing the first Edit before the second finished streaming.
6. **Interrupt transcript table** (Reading 4, 7/10/10): what the CLI wrote after `client.interrupt()`.
7. **Error-wording bars** (Reading 5, 7/9/10): recovered of 13 failures with terse, native and instructive messages, plus one case shown three ways.
8. (Since 2026-12-25 on lesson 4.) **Edit bench matrix with before/after retry toggle and cell replay** (tab, 9/10/9): 13 edits x 5 formats per model, colour by correct / applied-but-wrong / refused, dashed where the retry repaired it; click for reply and every applier's verdict. Summary bars per model; appliers table (git apply vs --recount vs Aider).
9. **Stop lab** (tab, 9/10/10): same-seed pair animation (careful vs verify), replay of turn caps, budgets and a repeat detector over the 16 runs, run table with turn-by-turn detail, Claude Code limit cards.

## Rejected
- A sequence diagram of the agent loop: the parent root has the loop diagram and the Loop lab animation.
- Re-drawing the Anthropic and OpenAI request shapes: the parent's Loop lab already shows one recorded turn in both.
- A latency chart of the local model: wall times were dominated by other agents' load on the shared server; tokens are shown instead.
- A cost-per-format chart in dollars: the local model has no price and the Claude costs are API-price equivalents; output tokens per reply are shown instead.
- An interactive applier (type a diff, watch it apply): would need git and Aider in the browser; the bench's recorded verdicts carry the same lesson.

## What the methodology lacked
- A rule for shared infrastructure: when the measuring machine is loaded by other jobs, report tokens, not seconds, and state any loss of determinism.

## 2026-10-24 rebuild
Built: hero loop (static annotated, sections linked); SWE-agent Table 3 as bars (published, one choice changed at a time); planning diagram (illustrative structure); execution-environment spectrum (structure); prompt tokens per call by kind (measured, moved from the token tab); first-attempt correct per format for three models (dot plot: the ranking flip that makes "measure on your model" concrete). Existing bars redrawn as SVG.
Moved: token tab to a closed block in section 1; Stop lab inline in section 10.
Rejected: a "same edit, five formats" viewer in Reading (the bench tab already shows every reply by cell); a cost-in-dollars chart (local model has no price); a latency chart (shared server).

## 2026-11-06 pass (split layout, renderer v2 stages)
Built in 3D: Fig. 1 hero (one turn of the loop: the prompt of run careful_s1 as a column of tokens by kind flowing into the model as a glass plate, the end-of-turn token as a glass boundary, parse, a gate, the workspace with the two reads running side by side, results arcing back as the column grows through all five calls, then the verifier); Fig. 2 an edit applied to a file five ways (illustrative twelve-line file, bench counts); Fig. 3 the sixteen stop-rule runs as a field of turns (height = prompt tokens read, colour = tests after the turn; nudges, the cap of five as a glass wall).
Kept 2D: the token-by-token wire animation (a sequence of tokens is text), every bar chart and the dot plot (numbers on an axis), the stream timeline (a time axis), the interrupt transcript and all tables (text), the planning and environment diagrams (flat structure that reads fully in 2D), the pair stepper and the replay widget (reader-driven), the bench matrix (a table of cells).
Rejected: the context growth as a separate 3D stage in section 11 (Fig. 1 step 7 already grows the same column; section 11 keeps the exact numbers as bars); a 3D bench matrix (a heatmap reads best flat).
