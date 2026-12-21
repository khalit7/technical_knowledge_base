# Lesson 4 (Code design), expert review v4 (round 4), 2026-12-21

Scope: fix_r3 items 1 to 15. Checked against src/lab, runs/l4_steps.json, the fixmap data, v3 chatapp, expert_l4/r4_check.py (httpx 0.28.1) and the GitHub post. No Docker used.

## Errors

1. GitHub aside: "1% of requests for 4 days, then 100% for 24 hours". The post starts at 1% and raises the share while iterating: "After 4 days of iterating on this process, we managed to get the experiment running for 100% of the requests, for 24 hours". Fix: "starting at 1% and raising it over 4 days of fixes, then 100% for 24 hours" (blog.github.com/engineering/move-fast/).
2. Section 5: "building the client from configuration is another [way to inject]". This contradicts the page's own definition (injection = receiving dependencies "instead of building them itself"). The lifespan builds ModelClient from MODEL_URL, and Turn reads the global state["model"] (step10.py lines 41 and 277). Fix: "passing the client in as an argument, built once in the wiring module, is another; this app's test seam is configuration (MODEL_URL points at the stub)".
3. Section 5: "TransportError ... failures of the connection only, not bugs in our own code". This claims too much. In httpx 0.28.1 it also includes UnsupportedProtocol (a misconfigured URL), LocalProtocolError (a malformed request we sent) and ProxyError. Fix A retries and refunds all of them. Fix: "connection and protocol failures (including a bad URL scheme or a malformed request of ours), but no plain Python bug such as TypeError".

## Doubtful but defensible

- l4-fixmap labels both columns "4 places in the file", but the table says "three places of the handler" for step 0. Step 10's moved loop counts as two places, which blurs the contrast. Label by line counts only.
- Section 5: "the rules, Turn at step 10, sit in the wiring module". The figure draws main.py; Turn is in step10.py. The parenthesis just covers it.

## Checked and correct

- The hunk-header reading (-208,5 +209,5 appears in the page's diff) is right. The except excerpt matches step10_fixA. The arithmetic 7 = 1+1+5 and 6 = 1+5 holds.
- main.py imports db, model_client, cache (lazily), metrics, telemetry, auth, config, timing and resilience. "Technology modules and plain helpers" holds.
- first_token's docstring supports the retry sentence. RemoteProtocolError's MRO is right. ConnectionError is an OSError and RemoteProtocolError is not.
- The skeleton comments match step 0. "5 places / 3 failure points" is used consistently in So far, Summary and core ideas.
- The fixmap bars come from the real diffs: +30/-6 and +7/-6, with the moved loop re-indented by 4. The table is now in plain words.
- Tests 06 and 07 send the same body whole and streamed. Steps 7 and 9 touch both branches. The aside keeps "which hides it".
- Step 2: +8/-3, model_policy outside the handler, 81 lines (runs).
- ModelClient is Timeout(None, connect=5.0), so it has no read timeout, and the "wait between bytes" definition is right.
- Items 12 to 15 are applied and accurate.
