# Source of Protocols: the map

## Built as lesson 22 (new page, 2026-12-26)

The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Runs**: `sh lesson22/run.sh` starts one container without a network and runs `lesson22/measure.py`: healthy, name, connection, key, request, permission, times. Outputs: `lesson22/out/`. Access tokens in them are cut to 15 characters.
- **Own programs in the world**: `service.py` (an app that can answer in one piece after a long time), `ask.py` (Ana's program), `ask_loud.py` (the same, printing its errors), `ask_stream.py` (reads events), `ask_final.py` (both). `cert.py` records the world's certificate for the atlas.
- **Friday**: 90 words, one per second; the front proxy waits 60 s, nginx's usual value.
- **Build**: `bash build.sh`. `lesson22/fill.py` writes `parts/40_js_h22_data.js` and fills `@@OUT@@`, `@@CODE@@`, `@L4@` (a link "lesson 4") and `@N4@` (a link "4"). Output is shortened by whole lines only. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Moved here from the topic root (2026-12-26)**: the Failure lab (`parts/32_*`, `fail/`) and the Protocol atlas (`parts/33_*`, `atlas/`). Their data parts are written by `fail/make_data.py` and `atlas/build_data.py`, by hand after a change. `parts/31_js_h22_lessons.js` holds the lessons' titles and addresses for both. The atlas's view of corrected old notes is no longer shown; `atlas/corrections.md` keeps it.
- **Private strings**: the labs' checks read `src/.private_patterns` (git-ignored) if it exists; see `private_patterns.py`.
- **Checks**: `python3 lesson22/check_numbers.py`, `node lesson22/check_lesson.mjs [folder]`, `python3 fail/check_embed.py`, `python3 atlas/check_embed.py`, `node atlas/at_check.mjs [folder]`, `terms.json`, `ledger.json`.
- **Ledger**: units 536 to 562 of the root's ledger; units from 1001 on are new here.
- **Not measured**: the problem at the end of Part 7 (by hand, as it says); numbers of other lessons are quoted with their lesson.
- **Reading time**: 33 minutes, plus 7 in closed boxes.
- **Round 1 (2026-12-26)**: all five days run again so that each verdict is reached from the laptop with the printed commands: the access token decoded and `date +%s`; the missing certificate put in with `openssl verify -untrusted` (the world's certificates carry no address of their issuer, so the file is copied from the world); the streamed command with `-m 120`; `-verify_hostname` (runs `wrong name`, `unknown: alone` in `key.json`); the errors printed by the program itself. The rule has its exception: a stop proves only that the steps before it gave an answer. Rarer rows moved into closed boxes; the recap table became a sentence. Atlas: a short WebRTC card, live voice in the chooser, refresh tokens rotated or bound, only `EventSource` reconnects by itself.
- **Wednesday's refusal** is a reset rule in the world's router; nginx still runs at the old address.
- **Round 2 (2026-12-26)**: under each output a line "Read:" with the fields that count, and each day says whether its cause is proven from the laptop (Monday's is not). `ask_final.py` holds both cures and ran on a good day and all five (`measure.py final`, `out/final.json`, with port 443 of another site and the depth at which `openssl verify` stops for an unknown root). Thursday has a drawing of its three certificates.
- **Round 3 (2026-12-26)**: the rule above the commands to copy sends a 504 or a cut answer to line 6; the printed block was run line by line on all five days, and the rule leads to the line that settles each. `ask_final.py` prints an error on a line of its own (`measure.py broken`, `out/broken.json`: the proxy stopped in the middle of an answer; `final` ran again).
