SWE lesson 4, fix list round 5 (lead, 2026-12-21). Inputs: l4/coldread_v5.md, l4/checker_v5.md, l4/expert_v5.md. Apply in place, rebuild, rerun every check, update src/README.md, reading_time.txt and src/review/*_r5.md. Report under 300 words. Two of the expert's errors come from my round-4 wording (items 1 and 3): the expert is right.

A. Errors (expert).
1. Step 10 and the summary: the refund has been one call since step 6 (cancel_turn). What step 10 adds for fix A: the refunding try and the token loop sit in one method, Turn.events; at step 9 the try is in the handler and the loop in reply_events(), so fix A there would be more than one move. Say exactly that at step 10, in the summary, and wherever step 9 against step 10 is discussed.
2. Step 9: drop "or error": at step 9 the events are token and done only; the error event arrives at step 10.
3. Section 5: replace "test seam is configuration, not injection" with: this lesson's tests use configuration (MODEL_URL at the stub); the app also accepts an injected HTTP transport (app.state.model_transport, lesson 3's in-process stand-in, the one the interview box says hid the cut reply); Turn gets no client passed in, it reads state["model"]. Make the section's opening list of DI seams consistent with this.
4. Section 5: "connection breaks, part way or before the first token ... 500 (tests 12 and 13)".
5. Expert's doubtful: "retried" only when the model_retries knob is on (0 by default): say "refunded (and retried, if retries are on)". Fix the fixmap caption to describe the dashed lines as drawn (one per hunk header).

B. The reader's single change (s4 and s5 at 3).
6. Show Turn at step 10 as a short commented skeleton (12 to 18 lines, real names), the way section 1 shows the step 0 handler: open (claim, spend), events (the try around R.call for the first token whose except calls cancel; the token loop after it), save, cancel; and the 12-line handler calling it. Place it at step 10 in section 3 (so step 10 is concrete), and let section 4's fix A diff refer to it: "these five lines move up into the try". Section 5's state["model"] point refers to it too. Pay for it by cutting prose at step 10 that the skeleton now shows.

C. Reader stops and open questions.
7. Where we are: the fixes table cell "+7 / -6: one new line, one changed, 5 moved": add "(section 4 shows them)".
8. Section 2: the stream's status cannot change once sent: one clause (HTTP sends the status line first; after the first byte of the body it is fixed; lesson 1's streaming if it said so, link).
9. Section 3, the rewrite's slips: the outbox event and the cache invalidation must appear first among the handler's concerns or in the step 0 skeleton (a comment line each), so their absence in the rewrite means something.
10. Section 3: "Pydantic model" (the class FastAPI checks a request body against, lesson 1 if it named it) and "schema" (here: the request body's expected fields, not the database tables of lesson 2): one clause each.
11. Section 5 ports and adapters: order it as one line each: the ideal (the core imports no technology; adapters plug into ports), what this app does (rules in the wiring module), the verdict for step 10 (a fair trade at this size, and what would change it). No other content change: this paragraph has moved for four rounds; this order is final.
12. One clause each, where they arise, for the open questions that have quick truthful answers from the code: is the +30 fair (the no-helper rule is the step 0 code as written; with a helper it would be about N lines: say if measured, else say so); is the refactor worth it (one fix is not the payoff; every later change to the turn is, and the refactor also removed the three copies); retries without a key (a client retry without a key is a new message and is charged again: that is what the key is for); a reply cut part way is not stored today (the table); fix B relies on first_token returning "" on no token (bug 4, world suggestion); a misconfiguration refunded as model unavailable is seen in the metrics/logs (say which, or say it would be hidden: the cost of widening). User disconnects mid-stream: leave unless the code answers it in one line.
13. Misconceptions to head off with a clause each where they arise: low complexity is not good design by itself; characterization tests pin behaviour, not correctness; step 8 is a behaviour change, not a refactoring (the page says on purpose: make sure it says "not a refactoring"); deep module is not one big class; the problem in section 7 is not AI-specific (any test that mocks the failure away).

Hold the Reading near 40 + 9: item 6 costs about a minute; pay with cuts.

D. From the checker (added after it reported).
14. The rewrite's third slip (a replay charged): make the main line and the aside agree: the suite does run that path but test 08 fails first on its header check, which masks it; do not say "no test covers" for it.
15. The 100 ms deadline refunds but a cut does not: say in the failure table's "why" or the aside that asyncio.TimeoutError is in the except list and the cut's error is not.
16. What a retry gets back after a streamed reply was stored (the replay of the stored reply, as a whole body or a stream: say which, from the code).
