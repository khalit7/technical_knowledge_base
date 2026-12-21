# Lesson 5 figures

| Section | Figure | Kind | Why this kind |
|---|---|---|---|
| Opening | The desk card (world `deskCard`) | static card | the running world's fixed facts |
| 1 The generation stall | Six chat streams' tokens around one 12,040-token document, chunking off (world `tokenGaps`) | measured timeline | the freeze is a gap in time; every stream shows the same gap |
| 2 Chunked prefill | The same window, chunking on at 2,048 | measured timeline, same scale | before/after: the one freeze becomes six rising stutters |
| 3 Budget trade-off | Longest gap, p99 gap and the document's first token against the budget (world `latencyLoad`, log axes) | plot | two curves moving at different rates is the point; the p99 drop at 4,096 shows rarity, not size |
| 4 Open and closed loops | Every request of a closed loop: send time against first token | scatter | the lockstep waves are visible only per request |
| 6 Queueing and the knee | First-token and TPOT percentiles against offered Poisson load, the target line | plot | the knee's position against the target |
| 7 Little's law | Measured L against lambda times W per rate | table and plot | agreement per rate is the check |
| 8 Goodput | Served against good requests per second by rate | plot | where the two lines part is the goodput point |
| 9 Coordinated omission | Closed against open loop around a 3 s pause, every request | two scatters on one axis | the missing requests are seen as an empty band |
| 10 Warm-up | First requests after a start | small table | a few numbers; no shape to show |
| Summary | One request on the desk, idle, at the target load and past the knee (world `requestTimeline`) | timeline | what the lesson changed in a request's life |

Not done (ideas): an animated step-by-step of the scheduler filling one budget (lesson 6 owns the loop; the static timelines carry the effect); a live slider for the budget (only six measured points, the table is clearer).
