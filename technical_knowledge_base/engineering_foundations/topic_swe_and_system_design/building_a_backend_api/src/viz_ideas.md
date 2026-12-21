# Lesson 1: visuals, built and rejected (2026-12-20)

Built (all 2D, drawn from `window.API` or the world's `SWWD`):
- Opening and summary: the world's system diagram, the wall marked on the client-to-app arrow; the summary's version highlights the app box.
- Section 1: one request's stages, each with its early answer (a static diagram: the order is the point).
- Section 2: stepper over the first ten requests of one run (setup, one thread, forty threads), the world's request timeline; the staircase is the concept.
- Section 3: the loop's thread against three overlapping waits, drawn from the rule and labelled so (no run records the loop's ticks).
- Section 4: health-check latency during three runs, log scale; shows the loop itself stuck.
- Section 5: requests a second with CPU work, the one-core holding rule as a dashed line.
- Section 6: streamed against whole reply on one axis.
- Section 7: the image's layers as one bar.
- Section 8: stepper over five stop variants (the sixth, sh -c with one command, is in the text and table).

Rejected:
- The old page's five 3D stages: depth carried no information here.
- A live load slider re-running the queue: lesson 5 owns that explorer.
- An animated event loop: the change is not the point; the static overlap says it.

- Review round 1 (2026-12-20): built `api-srvfig`, a static drawing of how the server is built (one uvicorn process, its event loop, async def on the loop, def on up to 40 pool threads), beside section 2. A new figure for the six shutdown variants was not built: the `sx-api-shut` stepper already draws five of them as timelines (the sixth, the single-command shell, behaves like the shell wrapper and is in the table).
