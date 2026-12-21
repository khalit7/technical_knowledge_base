# Expert review, round 5 (lesson 4): changes since round 4

## Errors

1. Step 10: "what it adds for fix A is one owner, so the refund is one call". The summary repeats it ("since step 10 the refund is one call"). In fact the refund has been one call since step 6: `cancel_turn()` is in step6.py to step9.py, and the page's own step 6 says so. At step 9 the try that refunds sits in the handler, while the token loop sits in `reply_events()`, so fix A there is more than one move. What step 10 adds is that the refunding try and the token loop sit in one method, `Turn.events`. Fix: say that, in step 10 and in the summary.

2. Step 9: "tokens, then done or error". There is no error event at step 9: its `Event` docstring and `reply_events` yield only token and done. The error event comes at step 10. Fix: drop "or error".

3. Section 5: "This app's test seam for the model is configuration ..., not injection". This is too strong. Every lifespan builds `ModelClient(..., transport=getattr(app.state, "model_transport", None))`. Lesson 3's `test_model_call.py` and the world's `tests/test_app.py` inject `httpx.ASGITransport` through it. That is "the seam" in lesson 3, and it is the in-process stand-in that the interview box says hid the cut reply. Fix: "this lesson's tests use configuration (MODEL_URL at the stub); the app also accepts an injected HTTP transport (lesson 3's stand-in); Turn gets no client passed in: it reads state["model"]".

4. Section 5: "when the model's connection breaks part way ... a 500 (tests 12 and 13)". Test 13 is the cut before the first token (the table). Fix: "breaks, part way or before the first token".

## Doubtful
- "also retried and refunded": these errors are retried only when the model_retries knob is on, and it is 0 by default. Fix: add "when retries are on".
- Fixmap caption: it says "between the separate pieces", but one dashed line is drawn per hunk header, including one at the top.

## Checked, correct
- Table: 500, 500, and a broken stream with the key still claimed, for tests 13, 12 and 11. This matches l4_steps.json (step10 "before"). The aside's httpx hierarchy holds on 0.28.1.
- TransportError covers UnsupportedProtocol (bad scheme, run), LocalProtocolError, ConnectError, ReadTimeout and ProxyError. It does not cover InvalidURL, DecodingError or TooManyRedirects. (expert_l4/r5_httpx.py).
- Scientist matches the post: "1%", "After 4 days of iterating ... 100% ... for 24 hours", "tens of millions", "roughly 5 days of part-time work" (Martí, 2015-12-15).
- Fixmap labels +30/-6 and +7/-6, recounted.
- Fix B sits inside the first-token try in both shapes, so its error reaches the refund.
- tests_v3 match the page: 11 expects an error event, a refund and a retry that gets 200; 12 to 14 expect 503 and a refund.
- Rewrite: 4 of 14 fail. Step 0 with the fixes: 9, then 12, then 13 of 13.
- Region 84 lines (the decorator and the 83-line handler), 156 at step 10.
- `R.call`, the port signature, `cost_per_message` and the knobs all match the source.
- The diff legend now comes before the diff, and "The answer can be yes" fixes the typo.
