# How this page is built

`bash build.sh` joins `parts/` into `../index.html`. Lesson links are `[[L5#anchor|text]]`, others `{{text|url}}`; `[w:key]` is a sentence or number `worked.py` writes.

| Part | What |
|---|---|
| `parts/20_read_a` to `_e` | Reading: map, order and worked problem, engines, own cards or an API, misreadings |
| `parts/22_js_isz_data.js` | `window.ISZ`, written by `worked.py` from `prices.json`, the day's shape and the lessons' numbers (also `worked.json`) |
| `parts/23_js_isz_figs.js` | Figs. 1 to 3 |
| `parts/30_tab_adv.html` | Advanced: what the lessons did not take of the root's old map |
| `parts/31_*`, `sim/` | Serving simulator |
| `parts/32_*`, `bench/` | Engine bench (M1 Pro laptop, October 2026) |
| `parts/33_*`, `plan/` | Capacity planner |

## Checks
- `python3 numbers_check.py`: every number quoted from a lesson stands on that lesson's page and here; every anchor exists.
- `python3 root_units.py`: where each unit of the root's old tabs lives. `python3 make_ledger.py`: labels the ledger (delete `ledger.json`, `ledger.py init`, then this).
- `node check_figs.mjs`; `node bench/scripts/check_tab.mjs <index.html> <shots>`; `node sim/check/check_ui.mjs <index.html> light 1400`; `node plan/check_plan.mjs`; `python3 plan/check_embed.py`; `python3 sim/check/check_embed.py`; `python3 -I bench/check_data.py`; `python3 sim/check/dump_ref.py` then `node sim/check/check_core.mjs <its output>`.
- `verify_layout.mjs` reports the tool tabs' figures as outside a split: expected, they are tools.

## Expert round 2 (2026-12-22), applied
- SGLang's 87.5% needs its best-cached-first order (lpm); by default 45.9% (lesson 7, `out/l7.json` `ord_b96_*`). Opening and section 3 say so.
- Planner: the exchange of scores under tensor parallelism added (`plan/README.md`); the split's error is +3, +11, +7, +5% at 1, 16, 64, 256 users.
- "As installed" is now "by default": vLLM's fast kernels were rebuilt for this card (lesson 6).
- fp8 against the cheapest API inside the promise: "about level". Asked for 20 a second, the three runs sent 19.2, 19.4 and 20.6 (requests over the time to the last one sent; `runs/l13_fp8_open_r20.json`), so the gap is 3 to 6%.

## Taken from lesson 12: recheck after its fixes
`worked.py` reads its `src/out/l12.json` (`fill`), so the page follows the lesson's own printed numbers. After any change there: `python3 -B worked.py`,
`bash build.sh`, `python3 -B numbers_check.py` (every number below must also stand on lesson 12's built page; so must every anchor). Then read the sentences:
a number that moves a lot can make the words around it wrong.

| Where on this page | Number (2026-12-22, 16:39 build) | Key in `out/l12.json` |
|---|---|---|
| Section 1, row 11; Fig. 1 (69% and 19% to read, 3.63 times) | 31% and 81% of prompt tokens found | `rt_own_rr_hit`, `rt_own_cache_hit` |
| Section 1, row 11 | typical first token 401 ms and 57 ms | `rt_own_rr_p50`, `rt_own_cache_p50` |
| Section 1, row 11 | over repeats 364 ms to 3.9 s and 56 to 147 ms (not printed by the lesson) | `runs/fl_route.json` `own`, repeat 0 replaced by `runs/fl_route_first.json` |
| Section 1, row 11 | shared beginning: 44.0 s by cache alone, 108 ms by the score | `rt_sh_cache_p50`, `rt_sh_score_p50` |
| Section 2, after the formulas | 0.09, 0.13 and 0.38 dollars per million answer tokens; 1.39 dollars an hour | `bill_full`, `bill_knee`, `bill_day` |
| Section 4, following the day; Advanced, A1 | cold start 21 s to 35 s | `cs_mem_total`, `cs_first_total` |
| Advanced, A1 | 0.6 s from sleep | `cs_wake` |
| Section 5, GPU busy | 96% at 1.4 requests a second, "about a tenth" | `ut_low`, `ut_low_rate` |
| Section 5, GPU busy | p99 218 ms (asked for at 64 running), 12.7 s (at 5 waiting) | third cell of `rp_running_row`, `rp_waiting_row` |
| Section 5, polite stop | 29 of 29 cut, 0 of 29 drained | first cell of `st_term_row`, `st_drain_row` |
| Advanced, A1 | 8 adapters keep 88%, 32 on 8 places 47% | `lo_rows` |

By hand, not from the output: "64 running" and "5 waiting" (the rules' settings), "8 adapters" and "8 places"; section 2, order row 7 (one time in N, its section 2);
the reading time in Further reading (its `src/reading_time.txt`). Anchors used: `l12-rt`, `l12-sc`, `l12-cs`, `l12-as`, `l12-dr`, `l12-lo`, `l12-wa`.

## This page's own run: fp8 with random arrivals (2026-12-22)
`runs/l13_fp8_open.py`: lesson 8's fp8 server, lesson 5's arrivals (same seeds, rate x 60 requests, 3 repeats), promise 500 ms and 30 ms, both p99. Medians, from `runs/l13_fp8_open.json`; every request in `runs/l13_fp8_open_r<rate>.json`.

| Rate asked | Finished a second | First token p99, ms | Time per token p99, ms | Inside | Most running, waiting | Held |
|---|---|---|---|---|---|---|
| 12 | 11.8 | 89 | 10.3 | 100% | 42, 0 | 3 of 3 |
| 14 | 13.8 | 101 | 11.7 | 100% | 56, 0 | 3 of 3 |
| 16 | 15.9 | 122 | 14.8 | 100% | 80, 0 | 3 of 3 |
| 18 | 17.2 | 125 | 15.5 | 100% | 88, 0 | 3 of 3 |
| 20 | 18.8 | 165 | 18.5 | 100% | 111, 0 | 3 of 3 |
| 22 | 20.7 | 1,473 | 48.0 | 25% | 256, 25 | 0 of 3 |

- The page's rate is the nominal one, as lesson 5's 12 is (there 11.5 were finished a second): 20 held, 22 broke, nothing between was measured.
- At 22 the engine reached its cap of 256 running requests; time per token and first token both missed. The run does not say which came first.
- Cache: 351,232 tokens, lesson 8's start had 342,016 (same command; cause not looked for). 256 requests of 768 tokens need 196,608, so it did not bind.
- The estimate it replaced, 12 x 1.51 = 18.1, was about 10% low. `sim/fp8_open.py` had said 21, `plan/desk_check.py` 22.9.
- `worked.py` reads the JSON and writes every sentence and number that depends on it (`t` in `worked.json`, placed as `[w:key]`); after a new run: `plan/desk_check.py`, `plan/gen_data.py`, `worked.py`, `build.sh`.

## Estimated, not measured
- The day's shape is Wikipedia readers in one region, not LLM users.
- SGLang's 4,219 tokens a second at 256 users is in the course's `src/world/numbers.json`; no lesson prints it.
