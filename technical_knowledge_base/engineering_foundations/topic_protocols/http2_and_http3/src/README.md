# Source of HTTP/2 and HTTP/3

## Lesson 9 (new page, 2026-12-26)

The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Runs**: `NAME=proto-l9-1 sh lesson9/run.sh [names]` starts one container without a network and runs `lesson9/measure.py`: puzzle, sizes, sky_health, three, crossed, credit, unread, own_client, open, agree, calls, last_lost, why_slower, one_answer, move. Outputs: `lesson9/out/`. `lesson9/hosts.sh` (needs the internet, one request each) wrote `out/hosts.txt`.
- **The puzzle**: `asker.py` warms its connections with a file of 100,000 bytes, so the careful start is over. Over HTTP/2 and HTTP/3 one other packet (window updates, confirmations) comes before the answers; the loss is counted from there. An HTTP/2 answer is two packets (216 bytes with headers and body, 83 with an empty last frame); the first is lost.
- **Forty questions** (`sizes`): over HTTP/2 the second half came one trip later even without a loss, because of the window in packets; so the live box ends at 20. With four questions there are too few later packets for HTTP/3's quick repair; so it begins at 8.
- **`calls`**: httpx over HTTP/2 is slower than over HTTP/1.1 for twenty at once. The series `2 wide` (initcwnd 100 at both ends) tests the reason: 492 ms instead of 649.
- **`why_slower`**: `first_alone.py` changes one line of httpcore (it waits for the server's settings before the second request); with that and 100 packets a new HTTP/2 connection needs 745 ms, HTTP/1.1 750. `pause.py`: with the model at 100 ms the third burst on one connection needs 191 ms, with 400 ms it stays at 649, because Linux starts carefully again after a silence of about 280 ms.
- **`last_lost`**: in one of the five HTTP/3 runs the packet dropped was not the answer (188 ms); the page gives the median.
- **`credit`** runs twice: with 16.8 million bytes of room for the connection, and with the usual 65,535. **`unread`**: httpx with an unread answer of 1 and 30 million bytes.
- **`own_client`** needs openai and anthropic, which are not in the image; `measure.py` says how to mount them.
- **`move`**: nginx with one worker. Only the outside address of the home router changes. The middle router is given the new hardware address beforehand; without that its own question added about 55 ms (216 instead of 161).
- **Not measured**: browsers; HTTP/3 under heavy losses; very fast lines (cited).
- **Figures**: `parts/51_js_h9_figs.js` (two animations, the live box, still figures); `parts/45_js_h9_rule.js` holds the box's rule without any page.
- **Build**: `lesson9/fill.py` writes `parts/40_js_h9_data.js` and fills `@@V@@`, `@@ROWS@@`, `@@OUT@@`, `@@CODE@@` from the runs. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Checks**: `lesson9/check_numbers.py`, `node lesson9/check_rule.mjs` (39 kinds of runs), `node lesson9/check_lesson.mjs [folder]`, `terms.json`, `ledger.json`.
- **Ledger**: units 148 to 224, 393 to 399 and 462 to 464 of the HTTP page, which keeps its full text in its Advanced tab.
- **Words**: "HTTP/2 stream" and "HTTP/2 frame" in full; "line" is the cable or a line of bytes, a row of the table of headers is an "entry".
