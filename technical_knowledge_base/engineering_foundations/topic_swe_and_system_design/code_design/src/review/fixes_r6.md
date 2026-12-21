SWE lesson 4, FINAL POLISH (lead, 2026-12-21). After this the page is published (Khalid's rule: six rounds, a final polish, publish; his reading decides reworks). Inputs: l4/coldread_v6.md, l4/checker_v6.md (when written), l4/expert_v6.md. Apply in place, rebuild, rerun every check, update src/README.md (a "Final polish" section), reading_time.txt and src/review/*_r6.md. No structural moves: section 1's table, section 5's three-line order and the step 10 skeleton stay where they are. Report under 300 words.

A. Section 1's refund wording (the newcomer's single change). Use the same words in the table's lead-in, in "So far" and in the summary: "Only failure point 1 has a refund, and it refunds the errors it names (a model error, a deadline) but not a cut, whose httpx error is not in its list; points 2 and 3 have no refund at all because they sit after the try." Remove "refunded at none of the three points" and "only one refunds" wherever they read as a contradiction. Move the one-line reason RemoteProtocolError is not an OSError (it subclasses httpx's TransportError, which subclasses Exception) into the table's why cell; the aside keeps the detail. Do not point at test 10 from the table: say "the deadline (section 2)" or name it after section 2 introduces it; same for "the 14 tests" in section 1 (say "the tests of section 2").

B. Expert's six one-line edits.
1. "The five lines of the token loop in section 3's skeleton": the skeleton shows the loop in 3 lines: say "the token loop (five lines in the file, three in the skeleton)" or fix the count.
2. Add @classmethod above async def open(cls, ...) in the skeleton.
3. The deadline sentence for test 10: add that on Python 3.12 asyncio.TimeoutError is the built-in TimeoutError, an OSError, so OSError would catch it anyway.
4. "Nothing tells them apart from a real outage": "no status or metric tells them apart (only the class name in the 503 body does)".
5. "A test that needs no server at all": "a test with no database or network" (model_transport already removes the model server).
6. "Every test in this lesson goes through the three seams": "they swap the first two".

C. Newcomer's other points, one line each.
7. Step 10 skeleton: one comment line each for Event, prepend, anext, whole_reply, sse and turn.replay (or plain words); one sentence on why the handler reads the first event before choosing a 503 or a stream (a 503 is only possible before the 200 goes out).
8. Step 9 "would still be more than one move": name the two moves (the loop out of reply_events into the handler's try, or the try into reply_events) so the reader need not imagine the code.
9. Section 5: say plainly whether Turn reading state["model"] counts as injection (no: Turn reaches out to a global; the app injects at the client's construction, the transport hook); one clause on why ports and adapters want imports pointing inward (the rules can change or be tested without the technologies).
10. The charging box: tests 12 and 13 send no key, so they show the missing refund, not the stuck key: make the sentence say that (it may already partly say so; make it exact).
11. Section 4's table note: give test 04's reason in place ("test 04 changed at step 8, the 401-before-422 change") instead of sending the reader back.
12. The review nit that the error text names the exception class: add why it matters (it leaks internals to the client; or it is the only clue in an outage: pick the true one and say it).
13. Section 2: one clause on why the missing default deadline cannot be pinned by a test (there is no deadline to observe; a test can only show the call hangs until the client's own timeout, so it is pinned as a stall: test 14, or say what).
14. "lesson 2, section 1 introduced the key": keep, it is true of lesson 2's page.

D. Publishing prep (inside your folder only).
15. Make sure the page title is "Code design: changing code safely", the README's first line agrees, and src/README.md lists the lesson 3 anchors that changed (old section numbers to A-numbers) so the lead can fix lesson 3's links.

Hold the Reading near 41 + 10.

E. From the checker (added after it reported).
16. "A cut reply was a 500" (puzzle table, section 5, summary): not true of every cut: test 11's cut is a broken 200 stream; test 12 is a 500 because it sits after the try; test 13 is a 500 because its error is not in the except list. Replace with "a cut reply was never refunded (a 500, or a broken stream)", consistent with section 1's table.
17. Section 4: keep the rule ("a turn should end in save or cancel") apart from the state: say plainly that before fix A two ways out reach neither, and after fix A every way out does (or what remains: test 14 needs fix B).
