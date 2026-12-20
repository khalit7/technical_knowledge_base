# Lesson 3 figures

| Section | Figure | Kind | Why this kind |
|---|---|---|---|
| Opening | The desk card (world `deskCard`) | static card | the running world's fixed facts |
| 1 Batched decoding | Decode step against B with memory and arithmetic floors (world `latencyLoad`, linear y) | plot | the flat-then-rising shape and where the floors cross is the point |
| 2, 3, 4 | One input, three schedules (12 illustrative requests on 4 slots; toggle static, dynamic, continuous) | static Gantt with a mode toggle | the schedule's structure (finished rows, waiting, refills) is the point; the toggle gives the before/after; each section opens on its own mode |
| 5 Trade-off | Throughput against users; first token, time per token and typical gap against users (world `latencyLoad`) | two plots | the knee and the queue jump |
| 6 Compute roof | TFLOP/s performed per level, split prompt/answer, against the 220.7 line | bar chart | how close to the roof, and that prompts are most of it |
| 7 Cap | 512 users: running and waiting at cap 256 and cap 512, cache line at 292 | bars to scale | queue versus overflow |
| Summary | One request at 1, 64 and 512 users (world `requestTimeline`) | timeline | what the lesson changed in a request's life |

Not done (ideas): an animated step-by-step version of the schedule (judged unnecessary: the structure, not the motion, carries it); Orca's x1 to x4 figure in Advanced (text only now).
