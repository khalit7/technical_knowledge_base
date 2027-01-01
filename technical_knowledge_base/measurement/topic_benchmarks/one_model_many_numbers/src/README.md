# How this page is built

## Built as lesson 2 (1 January 2027)
- **Parts**: `parts/20_read_a.html` (start, sections 1 to 4), `_b` (5 to 8), `_c` (9, 10, Where it stands, summary, recap of part 1, interview); `31_tab_adv.html` (Advanced: the dense sections of the front page's "What a number leaves out", rearranged, plus all twelve runs of GPT-6 Astra on ARC-AGI-3 and our run in full); `33_tab_same.html` with `34_js_same_*.js` (the tool "Same model, many numbers", copied from the front page); `39_tab_more.html`; `51_js_mn_figs.js` (all drawings of the lesson).
- **Data**: `lesson2/make_data.py` writes `parts/40_js_mn_data.js` from `../../src/world/runs` (our small model) and `lesson2/inputs/` (rows cut out of two public boards by `lesson2/extract.py`, and the counts read on MathArena's page, all 1 January 2027). `lesson2/votes.py` is the printed program; `lesson2/fill.py` puts it and its real output into the page.
- **Checks**: `python3 -B lesson2/check_numbers.py` (works the numbers out again, finds them on the page, cuts the printed program out and runs it), `node lesson2/check_lesson.mjs` (figures at 1400, 920 and 390 px), `python3 html_utils/term_order.py`, `ledger.py check`, `verify_layout.mjs`; for the tool `same/check_ui.mjs` and `same/check_calc.py`.
- **The tool**: readings of 4 October 2026. Added on 1 January 2027: the case ArXivMath and dated notes to the two ARC-AGI-3 cases. The notes about errors of an older page were turned into plain facts.
- **Weekly update**: today's scores stand only in the table "Where it stands" (`20_read_c.html`, `#mn-now`); the sentence below it (two models, no trend) belongs to it.
- **Ledger**: `mk_ledger.py` takes units 53 to 95, 115 to 122 and 304 to 323 of the front page's ledger. The units about indices (107 to 114, 394 and later) stay with the front page.
- **Length**: 29 minutes (the limit), 5 more in closed asides.

## Choices
- The 62.7 and 98.6% are published as "only the harness differs"; the page says that the two programs differ in two things (keeping the thinking, and how a long past is shortened).
- ArXivMath was chosen for "who ran it" because the makers publish every answer, so the cause can be seen and not guessed: all 22 refused answers say that the message was blocked, 20 name a safety check (read 1 January 2027). The fair neighbour of MathArena's 55.1% is Anthropic's run with tools (96.4%), not the one without (92.9%): MathArena runs Claude Code with Python and SageMath, without internet.
- Every real pair names, under its table, what else differs and how tries are counted, "not stated" where unknown (rule R11). "Full" is kept for a saturated test; a whole set is "all of them".
- The order of the two programs on Terminal-Bench 2.0 and 2.1 is not claimed: both gaps are about the size of chance (arithmetic in Advanced, A5). The safe fact is the 12.1 points.
- "With thinking" against "without" on our small model also differs in limit and sampling. The page says so and draws no conclusion about thinking.
