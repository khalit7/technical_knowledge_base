# Source of Packets and addresses

Lesson 1 of the protocols course (new page, 2026-12-26). The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Runs**: `sh lesson1/run.sh [names]` starts one container without a network and runs `lesson1/measure.py` in it: puzzle, label, next_step, seeing, circle, no_promise, translation, routine, lines. The outputs are kept in `lesson1/out/`. `lesson1/homes.py` adds Ana's phone, Ben's laptop and Ben's router to the course's network without changing it.
- **Do not repeat no_promise or translation without changing the text**: the order of the answers and the number 44125 differ from run to run, and the page quotes them.
- **Chosen, and said on the page**: the bad line of section 6 (15% lost, 15% doubled, 40 +- 25 ms, only on the way back) was tried with several seeds until one run showed a loss, a double and an overtaking.
- **The circle of section 5**: address translation in Ben's router is switched off for the run (with it the packet crosses the long line 4 times and nobody reports), and redirects are dropped (without that: the same result). The first ping gets no "Time to live exceeded": Linux waits about a second between two such reports to one receiver, and each redirect restarts this wait, even one that the filter then drops; the redirect itself is not counted against the limit (`nstat`: IcmpOutRateLimitHost 1, IcmpOutTimeExcds 0, IcmpOutRedirects 6; found by the expert review, repeated 2026-12-26). `measure.py` sends a few pings first. The same limit gives single stars in traceroute; without a circle the first report comes at once.
- **Outputs are cut** by `cut()`, `clean()` and `arp()` in `fill.py`; the page says so in the opening.
- **Build**: `bash build.sh` writes `../index.html`. `lesson1/fill.py` writes `parts/40_js_pk_data.js` and fills `@@OUT name@@` and `@@V name@@` from the runs. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Figures**: `parts/51_js_pk_figs.js` (three animations, seven still figures, the live box, the range checker in Advanced). `parts/45_js_pk_route.js` holds the longest match without any page.
- **Checks**: `lesson1/check_numbers.py` (text against the runs), `node lesson1/check_route.mjs` (the live box against `ip route get`: 9 examples and 200 random tables), `node lesson1/check_lesson.mjs [folder]` (animations, figures, live box, reduced motion), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Ledger**: units 19 to 43 and 215 to 218 of `networking_foundations`; units 220 to 240 belong to lesson 5.
- **Not measured here**: IPv6 (specifications only) and the macOS and Windows commands (manuals only).
- **Words**: "line" is a cable or a line of output; a row of a table is an "entry"; what waits in a router is a "queue".
