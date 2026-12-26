# Source of Why a fast line can be slow

## Lesson 3 (new page, 2026-12-26)

The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Runs**: `NAME=proto-l3-1 sh lesson3/run.sh [names]` starts one container without a network and runs `lesson3/measure.py`: puzzle, two_speeds, small_start, shared, sizes, small_pieces, big_file, fast_line, fast_longer, routine, rooms, who_sets_it, with_curl, word_pieces, four_parts, used_again, loss_twelve, loss_long, fast_memory. Outputs: `lesson3/out/`. Every run empties Linux's memory of earlier connections first (`ip tcp_metrics flush`).
- **The puzzle's setting** is `SO_RCVBUF` = 60000 in the client, one visible line of code; the offered window then stays at 65,535 because the factor of window scaling is 1. The series `sizes` holds the window by the world's own means (6.44 s against 6.41).
- **Chosen by us**: the queue of section 6 (room for about 133 packets; in all other runs it is so long that nothing overflows; the page says both).
- **Settled in review round 1**: a reused connection sends 65 of 70 packets at first because the server's memory for sending has not grown yet (`used_again`, with `send_more.py`: all 70); one connection at 1 Gbit/s levels off at 36 MB/s because of the 4 MB for sending (`fast_memory`: with 32 MB the laptop's window is next); the full stop arrives at 320 ms on a connection that stays open, at 280 if the server closes it (`word_pieces`). The keys `pieces` in `small_pieces.json` and the runs in `small_start.json` are older and not on the page.
- **`loss_twelve`** gives the 1-in-1,000 times of the page (`big_file.json` holds five older ones each); `loss_long` the long download of Advanced.
- **Round 2**: `four.sh` with `four_parts` (nginx, once as it comes, once with `limit_rate`) is the reader's own test in the routine; the older `with_curl` is no longer on the page. The word-piece table holds for a new connection; after earlier questions the laptop delays its confirmation too (`word_pieces`, "after three questions"). The moments of section 6 are read from `shared.json` and checked by `check_numbers.py`: a new run needs new text.
- **Not measured**: BBR (the kernel here has only reno and cubic).
- **Figures**: `parts/51_js_fl_figs.js` (one animation, ten still figures, the live box); `parts/45_js_fl_rule.js` holds the box's rule without any page, the same as `lesson3/rule.py`.
- **Build**: `lesson3/fill.py` writes `parts/40_js_fl_data.js` and fills `@@V@@`, `@@ROWS@@`, `@@OUT@@`, `@@CODE@@` from the runs. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Checks**: `lesson3/check_numbers.py`, `node lesson3/check_rule.mjs` (320 cases against rule.py, 5 against runs), `node lesson3/check_lesson.mjs [folder]`, `terms.json`, `ledger.json`.
- **Ledger**: 122 units of the old page "Networking foundations": 115 to 195, 307 to 335, 419 to 423, 459, 460, 464, 470 to 473; 55 stand here, 60 in lesson 2's Advanced tab, 7 are headings or pointers. Units 336 to 362 (GPU jobs) stay with lesson 2.
- **Words**: "burst" is what arrives in one trip; "window" is the receive or the congestion window; "line" is the cable, so a line of code is "the setting".
