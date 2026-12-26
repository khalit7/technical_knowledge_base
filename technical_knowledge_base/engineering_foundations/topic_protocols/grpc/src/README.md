# Source of gRPC: calls between services

## Built as lesson 12 (new page, 2026-12-26)

The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Runs**: `sh lesson12/run.sh [names]` starts one container without a network and runs `lesson12/measure.py`: first, wire, curl, pieces, contracts, sizes, deadline, copies, errors, box, programs. Outputs: `lesson12/out/`.
- **Limits**: 270 ms and 430 ms, because at 250 (and 380) the limit falls on a piece and the model writes one or two by chance.
- **Copies**: the program waits until its connections are open. nginx on the front proxy's computer: `stream` per connection, `grpc_pass` per call.
- **The contract** says `copy` for the answering copy; the world's own file says `from`, which Python code cannot use as a name.
- **Figures**: `parts/51_js_h12_figs.js` (two animations, the live box, still figures). It adds model2 and model3 to the shared map's list of computers.
- **Build**: `lesson12/fill.py` writes `parts/40_js_h12_data.js` and fills `@@V@@`, `@@ROWS@@`, `@@OUT@@`, `@@CODE@@`. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Checks**: `lesson12/check_numbers.py`, `node lesson12/check_rule.mjs` (1,500 messages against the protobuf library), `node lesson12/check_lesson.mjs [folder]`, `terms.json`, `ledger.json`.
- **Ledger**: units 77 to 289, 405 to 421, 453 to 464, 491 and 492 of Service APIs, which keeps its full text in its Advanced tab; units from 1001 on are new here.
- **Round 1 (2026-12-26)**: the model's side in the main line of section 1, the call by hand moved into a closed box, the checker's function shown. Runs added: silence with a limit of 45 s, `round_robin` at a balancer's one address; nginx with `http2 on`.
- **Round 2 (2026-12-26)**: byte sums in the tables, limits of the third remedy, small wordings; no new runs. That remedy and the silence timer were run by the expert reviewer, not by `measure.py`.
- **Not measured**: Go and Java, TLS between the services, Kubernetes (read in its documentation), gRPC-Web.
