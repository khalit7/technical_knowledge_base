# Source of When a connection breaks

Lesson 5 of the protocols course (new page, 2026-12-26). The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Runs**: `sh lesson5/run.sh [names]` starts one container without a network and runs `lesson5/measure.py` in it: puzzle, refused, silent, patience, reset, forgotten, too_big, full, killed, loose, off_httpx, old_key, routine, two_addresses. The outputs are kept in `lesson5/out/`. Each command on the laptop starts with an empty `tcp_metrics`.
- **Chosen, and said on the page**: the router's memory of 5 s, the line of 1,300 bytes, 2 seats, a program busy for 2.5 s, callers 0.2 s apart (all at the same instant gives another picture: Advanced, "The waiting room").
- **Where the world is not like a real network** (said on the page): its middle router knows every hardware address, so a server that is off would be silent for ever; `ask()` empties that table in `silent` and `routine`, and the router reports after about 3 s. The home router refuses packets from the middle of a conversation; `loose` shows plain Linux, which takes them up. `out/older_opening.txt` is the expert reviewer's run of the rule before Linux 6.5 (inside one computer, `tcp_syn_linear_timeouts` = 0; the world's own network may not change that setting), copied unchanged. `off_httpx` keeps httpx's text for a server that is off. `old_key` keeps the small first message with the old kind of key.
- **IPv6** exists in `two_addresses` only: one silent address given to the laptop by hand, the name in its hosts file.
- **Outputs are cut** by `fill.py` (`pingline()`, columns of `ss`, the traceback); the page says so in the opening.
- **Build**: `bash build.sh` writes `../index.html`. `lesson5/fill.py` writes `parts/40_js_br_data.js` and fills `@@OUT name@@`, `@@V name@@` and `@@FILE name@@`. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Figures**: `parts/51_js_br_figs.js` (two animations, seven still figures, the live box).
- **Checks**: `python3 lesson5/check_numbers.py` (text against the runs), `node lesson5/check_lesson.mjs [folder]` (animations, figures, live box, reduced motion), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Ledger**: units 75, 76, 89, 196 to 206, 215 to 265, 363, 458 and 474 of `networking_foundations`. Corrected here: Amazon's NAT gateway does carry 8,500 bytes; Linux sends opening messages again after about 1, 2, 3, 4, 5, 7, 11 s; a full waiting room on Linux lets in seats + 1 (the old recording was macOS). Units 207 to 214 stay in lesson 2.
- **Not measured here**: the macOS and Windows commands, Amazon's numbers, the two hours of keepalive, the 15 minutes of retransmission (manuals only).
- **Words**: a row of the router's table is an "entry"; the backlog is the "waiting room" ("queue" is what waits in a router).
