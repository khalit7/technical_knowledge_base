# Visual ideas: lesson 5, Latency and queueing

Built (each chosen by what the concept is):
- Opening: the app's system diagram (world_draw `systemDiagram`) with this lesson's wall on the app. Static.
- Percentiles: a histogram of 4,740 measured reads with p50, mean, p99, p99.9 marked (static, real data); a fan-out widget (slider n, p99 or p99.9) for 1 - (1 - p)^n.
- Utilisation: a calculated timeline of twelve reads at 80% (world_draw `requestTimeline`), waits hatched.
- The knee: a six-step stepper over world_draw `latencyLoad` (measured p50, p99, then M/D/1 and M/M/1 dashed, then 100%); autoplays once in view; the change (lines appearing over the same axes) is the point.
- Arrival variability: two timelines at 90%, even against Poisson gaps, same average gap.
- Little's law: the model stub's own streams gauge over 40 s at two rates, with lambda x W dashed.
- Pooling: a small split/shared picture and the measured four-copy p99s with 4 x M/D/1 and M/D/4 dashed.
- Summary: the growing system diagram, four copies.
- Advanced: queue explorer (servers, variability, S) with the app's measured means; Erlang C table.

Not built, possible later:
- An animated queue (dots arriving, one core serving) at 50% against 80%, side by side, driven by the same seeded arrivals as the timelines. The timelines already show the same thing statically; an animation would add the feeling of time.
- The pool run's p50 next to its p99 (the data is in src/runs/l5_pool.json).
- A tail-latency CDF (log scale) for the histogram run, to show p99.9 better than the histogram does.
