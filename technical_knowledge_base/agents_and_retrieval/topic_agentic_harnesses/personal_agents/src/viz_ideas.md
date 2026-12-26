# Visualisation ideas: Personal agents (child of Topic: agentic-harnesses)

Built 2026-10-06. Scores: teaching value / data honesty / cost to build, each out of 5.

## Built
1. **One day, two shapes** (Reading 1; 5/4/5). The same six events met by an invoked harness and by a resident agent, two lanes on a time axis, step by step with counters (handled on arrival, runs with nobody watching, waiting, never handled). Illustrative schedule, labelled as such; it teaches the "invoked vs resident" idea before any detail. Before/after on the same input.
2. **The same correction, four ways** (Reading 4; 5/5/4). Real recordings: steer vs follow-up x gate on vs off on one request plus one mid-run correction, Haiku (3 runs for the no-gate cells) and Sonnet; chips per action coloured by class, the incoming message placed where the harness delivered it, outcomes at the end (sent, held, drafted). The strongest piece of evidence on the page: follow-up without a gate sent the booking in 4 of 4 runs, steer in 0 of 6.
3. **Who decides to look** (Reading 5; 5/5/5). Bars: four history configurations x model, graded right/wrong, every answer listed with what the gateway retrieved. Shows "the model never searches" and "retrieval missed the deciding line" as real failure modes.
4. **Old page, claim by claim** (Reading 10; 4/5/5). Filterable table from src/old_claims.json.
5. **A day, replayed** (tab; 5/5/3). Step player over the two recorded days: model text, action, class, gate decision, and the fake world's state (calendar, approval queue, sent, drafts, staged memory, refused, undo log) as it changes.
6. **Gate designer** (tab; 4/4/4). Policy grid (class x trigger origin) applied to all 64 proposed non-read actions; counters for irreversible actions done unasked, known-wrong actions executed, approvals asked, refused. Presets; "This page's gate" reproduces all 45 recorded gate-on decisions (src/check.py). Distinct from Agent security's gate tabs, which are about shell-command rules.

## Rejected
- Star-history chart for OpenClaw and Hermes: no primary dated series (GitHub API gives only the current count; growth claims unconfirmed). Rejected as unsourceable.
- OpenRouter token-volume chart: only rolling windows; one day's ranking quoted in prose instead.
- CVE timeline chart: ~680 OpenClaw keyword hits in NVD include noise and the count is not a measure of risk; a dated table of the incidents that teach something was chosen instead.
- Running the real OpenClaw or Hermes Agent to record their prompts and tool lists: the session's permission policy refused installing them (untrusted code from the internet). Would be the best next addition, with fake accounts only.
- Local model (Qwen3-4B on mlx-lm) runs of the same scenarios: the shared server's generation thread died while batched with other agents' long prompts (HTTP 404 "generation thread died"); not restarted (not ours). Recorded with Claude only.
- Animated injection examples: out of scope (defensive and conceptual only; Agent security owns the threat model).

## What the methodology lacked
Nothing for a page about a product category with no published benchmark; the "build a toy that completes something published" rule became "build a small agent and record the mechanisms the docs describe" (steering, memory tiers, gating), with every recorded claim checked by src/check.py.

## Rebuild of 2026-10-24
Built: **hero** (static annotated diagram of the resident agent, drawn at measured width); **one page, two ways** (stepper over real headless-Chrome captures of a fake booking form: screenshot with click overlay against the accessibility tree; a cookie banner shifts the layout 49 px and the remembered point lands on the wrong slot); **long horizons** (one-slider derived curve P = p^n, illustrative, labelled). Moved inline: the Gate designer (section 6).
Rejected: a computer-use benchmark chart (Agentic benchmarks owns OSWorld and draws it); a photo or vendor screenshot of a computer-use product (licence unclear, and the real capture of a page made for this page teaches the mechanism better); an animated injection example (Agent security owns it).

## 2026-11-19 visual pass (3D step fixes)
- Fig. 1 (`40_js_sc_hero.js`): close-up steps left large faded blocks cropped at the card's edges. Parts a step is not about now recede to .18 (was .24) and parts outside the close view to .02 (was .07).
- Fig. 7 (`43_js_sc_gate.js`): the same at steps 4 and 5 (the read column and the gate cut by the left edge). A column must sit fully inside the close view to stay as a faded reference, else it almost vanishes; the gate keeps its looser test so it stays at steps 2 and 3. The last step (all decisions) now uses the full view with every column at .85, a summary instead of a pale close-up. Step count and list text unchanged.

## Lesson 19 (2026-12-25)
Built: 48 wake-ups of a recorded day as a strip (twice: nothing kept, own notes); the cost of a quiet day with three controls; two doors, two locks; the trade as bars; the form as picture and tree with tokens for a look; **a notice between look and click** (the one animation, 5 steps); formula against runs by length; a held order as a time line; the gate's table, printed by the program.
Rejected: a 3D day (depth would carry nothing); a drawing of an attack (scope); star counts of the products over time (no dated series).
