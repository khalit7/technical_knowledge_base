SWE lesson 4, fix list round 4 (lead, 2026-12-21). Inputs: l4/coldread_v4.md, l4/checker_v4.md (when written), l4/expert_v4.md. Apply in place, rebuild, rerun every check, update src/README.md, reading_time.txt and src/review/*_r4.md. Report under 300 words.

FINAL DECISION on section 1's paragraph after the skeleton (it has moved every round): replace it with a table of the three failure points, and keep only two main-line sentences around it. Columns: where the cut happens (before the first token; mid whole reply; mid stream after the 200); what the user gets today (500; 500; a broken stream after 200); refunded? and why not (wrong error type: httpx's RemoteProtocolError is not in the except list; outside the try; outside the try); which test shows it (13; 12; 11). Sentence before: the refund covers only the try around the first token. Sentence after: so fix A must reach three places at step 0, and at step 10 it is one move plus one widened error list (section 4). The httpx hierarchy detail (TransportError, not OSError, not ConnectionError) goes into the table's "why" cell plus one closed "Why does a cut slip past?" aside. Turn.events, MODEL_ERRORS and step 3 are not named here. Sections 2, 4 and 5 refer back to this table by name. This structure is final: later rounds may fix words inside it, not move it.

A. Errors (expert).
1. Scientist aside: "starting at 1% and raising it over 4 days of fixes, then 100% for 24 hours" (blog.github.com/engineering/move-fast/, 2015-12-15).
2. Section 5: Depends is one way to inject; "passing the client in as an argument, built once in the wiring module, is another; this app's test seam is configuration (MODEL_URL points at the stub), not injection" (step10.py builds ModelClient in the lifespan and Turn reads state["model"]).
3. Section 5: TransportError covers "connection and protocol failures (including a bad URL scheme or a malformed request of ours), but no plain Python bug such as TypeError". Say in a clause what that costs after fix A (those are refunded as model unavailable).
4. l4-fixmap: label by line counts only (+30 / -6 at step 0; +7 / -6 at step 10), not "4 places"; or make the places count match the table above (3 at step 0).

B. Consistency (cold read).
5. Section 4 "a reply cut after its first token is the one way out that reaches neither": false next to the table (a cut before the first token is charged too: test 13, fixed by the TransportError line). Rewrite: two ways out reach neither save nor cancel: an error the except list does not name, and anything after the try; fix A closes both.
6. Section 2's table "Tests 11 to 14 expect 503": test 11 cannot get a 503 (the 200 went out with the first token); say what each expects after the fix (11: an error event in the stream; 12 to 14: 503 or whatever the tests pin), matching section 4.
7. "Four bugs" for the one-jump rewrite in section 1: say "fails 4 of the 14 tests" so it does not clash with the app's four bugs.
8. Section 3 "checks that JSON against the model's fields": "against the request body's schema (the Pydantic model's fields)".
9. Step 9 or 10: say once which step made fix A cheap (the reply read in one place: step 9) and what step 10 added (one owner, Turn, so the refund is one call); make the summary agree.
10. Section 4's diff: put the notation legend before the diff, not after; say whether fix B's two lines sit inside the try at step 0 (so the raised error reaches the refund).
11. Small: "Yes can be right" in section 6 (fix the typo or rephrase); explain ", _", S.cost_per_message and "the model call's defences" in section 1 and its Check aside, or remove them.
12. Section 5 ports and adapters: show one concrete port in a clause (for example the model client's interface the core calls, with the stub and the real client as two adapters) so "the core imports nothing that names a technology" answers how the core reaches the database or the model.

Hold the Reading near 39 + 8: the table replaces a paragraph; pay for any growth with cuts.

C. From the checker (added after it reported).
13. Section 2: make plain that tests 11 to 14 pin two bugs (the cut reply, at three moments: tests 11 to 13; the stall: test 14), not four.
14. "84 lines" for the touched part of the file against the handler's 83: say what each counts, or use one.
15. Section 4's table: the "13 of 13" counts beside 14 tests: label the column (13 tests run in both shapes; test 04 left out at step 0, as the note says) right in the header.
