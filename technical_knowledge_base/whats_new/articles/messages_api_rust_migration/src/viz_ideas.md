# Visual ideas: Migrating our Messages API to Rust

Scored as `visuals/choosing.md` says (0 to 2 each; reproduces a figure and computable inputs count double), minus build cost.

| id | Idea | Score | Decision |
|---|---|---|---|
| A-mr.1 | Hero: tests 98% against inputs matched 24% / 6.5% / 99.6%, printed points by period | 12 | Built (Reading top). Only printed values; no curve. |
| A-mr.2 | Request path, partial against full port, crossings numbered (Figure 2 redrawn) | 8 | Built, static (section 1). A toggle would show two end states the static two columns already show. |
| A-mr.3 | One shadowed request, six steps: copy, input checkpoints, first difference, model once and replay, output checkpoints, record | 11 | Built, RD.anim with step list (section 3). |
| A-mr.4 | Fingerprint toy: real json.dumps against a buggy port, records grouped, bugs toggled | 13 | Built (section 4), the live ingredient; checked against recompute.py on all 8 combinations. |
| A-mr.5 | The web-search bug through the three nested loops | 10 | Built, RD.anim with step list (section 5). |
| A-mr.6 | Efficiency small multiples (CPU, memory, TTFT) | 3 | Rejected: three single numbers with no axis values; a table carries them with the podcast's figures and each reading's scope. |
| A-mr.7 | Changes merged per two weeks (Figure 16) | 3 | Rejected: bar heights are unprinted except in the alt text's rough values; one sentence carries them. |
| A-mr.8 | 20 binary options slider (combinations and days of tests) | 4 | Rejected: one formula, stated inline (2^20 s = 12.1 days, calculated). |
| A-mr.9 | Match curve redrawn as a time series | 2 | Rejected: would mean reading the curve by eye. |
