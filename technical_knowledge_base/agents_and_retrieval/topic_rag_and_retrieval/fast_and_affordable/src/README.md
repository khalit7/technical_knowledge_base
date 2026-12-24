# Keeping it fast and affordable: source

`bash build.sh` writes `../index.html` from `parts/`, the course's world scripts (`../../src/world/world_*.js`) and `build_data.py` (the figures' data, the code of section 3 with its real output, the load table of A8, the calculator's prices, the reading time). This is a **lesson** (lesson 20 of the RAG course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`; old units: `ledger.json`.

- **Reading**: `20_read_a` (start), `b` (1, 2), `c` (3), `d` (4), `e` (5), `f` (6), `g` (7), `h` (8), `i` (summary). Ids and classes `fa-*`, CSS `03_fa_css.html`, figures `51_fa_figs.js`. **Advanced**: `30_tab_adv` (A1 to A8). **Cost calculator**: `32_tab_cost.html`, `60_prd_cost.js` (from lesson 19's page, prices of 24 December 2026).
- **Runs** (`runs/`, plan and dated additions in `PLAN.md`): `prompts.py` (the prompts of parts B and C), `timed.py` (one request at a time), `load.py` (many at once), `gpu.sh` (one hold of a card: starts vLLM, runs, stops it), `cache.py` and `read_by_hand.json` (the answer cache), `tokens.py`, `cut_check.py`, `count.py` (all counts: `out/numbers.json`), `bill.py` (the code on the page). The answers and times of every request are not in the repo.
- **Prices**: `inputs/prices.json`, each with its page and the day.
- **Checks**: `check_numbers.py` (the text against the runs), `check_page.mjs <shots folder>`.

## 2026-12-24, first build
- **Setting of every time**: Ryzen 9 9950X (4 threads for the search), one RTX 5090, vLLM 0.35.0 with bfloat16. Other jobs ran on the machine's processor (load average 3 to 7 of 32); the card was ours alone.
- **Two passes of part A** agree to 0.003 s in the mean, with the same 300 answers.
- **Lists**: reranking ten texts at a time changes the first three (or their order) for 25 claims against lesson 8's batches of at most 64. Section 1 uses the new lists, section 4 lesson 8's lists in every row, with its own base run.
- **Load test run twice**: the first program did everything in one process; the second uses three and reads the server's own times. Same result, so the slowness under load is the card's, not the program's. Only the second is on the page.
- **Against expectation**: reranking six claims together gains nothing; the cascade is slower and no better; a prompt with six solved examples gives fewer right answers (214) than the short prompt (223), which the page does not discuss, since it is not its question.
- **BANKING77**: 13,083 questions, 60 exact repeats, CC BY 4.0, commit 57ec275d; sha256 of train.csv b06e26ac..., test.csv d12d6e3b.... 100 hits read by the author, an AI model.
- **Not supported by an independent study**: that live signs (thumbs, asking again, "Unable" rate) predict bad answers. The page says so.
- **Old material**: sections 7 to 10, 12, part of 1, and three labs of `rag_in_production`, condensed in A1 to A3 and A5 to A7 and the calculator. The latency waterfall and the cache lab are replaced by the figures of sections 1 and 6; both still work in lesson 19's Advanced tab (A7, A8). The rest of the old numbers came to A2, A3, A5 and A6 on 2026-12-24.

## 2026-12-24, review round 1
- Added to `count.py`: the range of the long prompt against the short one (section 5), of the contradicted claims with the short answer (section 4), of the 95th percentile when the requests are drawn again (section 2, claims with a shared abstract together), and the time saved by two searches side by side. All other numbers came out as before.
- Reused tokens are multiples of 64 in every request; the fixed text ends at token 2,184 (24 of the chat format, 2,160 of its own).
- Dollars of hosted models are in wren's tokens; Claude made about 1.6 times as many in lesson 16. The page says so in section 3.

## 2026-12-24, review round 2
- **Section 6's numbers** now come from the replay in which only misses are stored, as the definition says (`cache.py`, `misses_only`, all limits): 224 hits and 125 opposites on SciFact, 2,490 hits at the bank. The older replay (every question stored: 225 and 2,802) stays in `out/cache.json`; the hits read by hand were drawn from it.
- **GroundedCache** was quoted wrongly: 1.04 and 1.07 are speed-ups (its tables 5 and 6: 1.053 s against 1.093, 1.058 against 1.128), not longer times. The paper gives no times for its parts.
- **Section 7**: the load figure has a third state, a drawing of what memory and computing units do in one step; its widths are not measured.
