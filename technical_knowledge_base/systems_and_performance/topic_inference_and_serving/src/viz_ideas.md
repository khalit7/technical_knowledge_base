# Lesson 0 figures (Reading tab), chosen by what each concept is

The old map's figures (the 3D hero, the request lifecycle, prefill against decode) live on the Advanced tab; their notes are in `read/viz_ideas.md`.

1. **The request's trip** (section 1): a stepper over the world's `requestTimeline`, one step per part (setup, HTTP in, template and tokens, queue, prefill, decode steps, stream, done), zoomed to 95 ms for the short parts; the desk card above it. A stepper because the point is the order of the parts.
2. **From one message to 39 token ids** (section 2): static HTML, the message, the templated text with special tokens marked, and the 39 pieces with their ids. Static: nothing changes over time.
3. **The first 60 ms** (section 3) and **the whole request** (section 4): two static timelines, the desk against the naive server, same scale; the zoom shows prefill dominating the first token, the whole shows decode dominating the request.
4. **What the client receives** (section 5): the real SSE events (shortened) and a `tokenGaps` strip of all 359 arrival times.
5. **One token against its two floors** (section 6): horizontal bars, calculated arithmetic and memory floors against the two measured servers.
6. **A second user** (section 7): four timeline rows, naive A and B (B's queue drawn) against the desk's A and B.
7. **A static batch of 8** (section 8): eight rows from the run's own lengths, answer time against padding.
8. **More users** (section 9): `latencyLoad`, throughput against users on log scales, each point labelled with its time per token, the 256 cap marked.
9. **Summary**: the whole request once more, the recurring picture later lessons light up part by part.
