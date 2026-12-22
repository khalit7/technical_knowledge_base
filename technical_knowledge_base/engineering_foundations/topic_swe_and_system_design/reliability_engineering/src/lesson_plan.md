# Lesson 11 plan: Failure and defences: timeouts, retries and overload

Course plan row 11 (`../../src/course.md`). Question: how does one slow dependency take down the whole app, and how do you stop it?
Slogan: "A retry is extra load at the worst moment."
Prerequisites: lesson 10 (partitions, clocks and consensus) and lesson 5 (Little's law, utilisation). Next: lesson 12 (observability).
SLO window: 30 days, once for the course (lesson 5 says "over 30 days"; the published burn-rate thresholds and the 43 minutes are for 30 days). Cost: the number of weekends varies.

## World
One app, two faults. A: the model answers 20 s late, one copy at its share of the busy hour (28 messages, 111 reads a second); used in sections 1, 2, 5, 6. B: the database is slow, reads only; used in sections 3 (the world's run f), 4 (the storm) and 6. Sections 7 and 8: three copies with a checking platform; arithmetic on lesson 6's volumes.

## Sections (question / worked instance / wrong idea or limit)
1. Cascading failure: why do requests that never touch the model fail too? Little's law on open files, 1,024. Wrong: slow is better than down.
2. Timeouts and deadlines: how long should the app wait? The same run with 2 s; choosing the number; what a timeout does not limit (stream, attempts, the far end).
3. Retries: when does trying again help, and what does it cost? 40, 100, 150 reads a second; layers multiply; three rules.
4. Metastable failure and the retry budget: why does the failure outlive its cause? The storm; trigger and loop; less work ends it; what backoff and jitter do not do.
5. The circuit breaker: why keep calling something that is broken? Three states; its price after recovery.
6. Load shedding: what should the app refuse? A limit per kind; where to put it; order; degradation.
7. Health checks and careful releases: the check that restarts everything; rolling, canary, rollback.
8. SLOs and the error budget: how much failure is allowed? 300,000 messages in 30 days; the lesson's events priced.
Summary: what this app gets, in order, with costs; ideas; puzzle; terms; the model as a dependency (aside); next: lesson 12.

## Advanced
A1 runs; A2 to A15 and A17 to A19 the earlier version in its order (its six 3D stages as numbered text); A16 AWS, October 2025. The Resilience lab stays a tab.
