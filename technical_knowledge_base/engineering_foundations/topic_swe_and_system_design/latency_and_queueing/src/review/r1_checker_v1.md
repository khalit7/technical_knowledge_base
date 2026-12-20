# Checker, lesson 5 text v1, against the reader's EXPLAIN BACK answers

## Opening
Correct and complete for the question and table. Skipped: the 1.6x/2.2x and one-eighth/2.7x ratios; the setup. Added: nothing.

## 1. Percentiles
Correct and complete. Skipped: the clustering caveat (1 - 0.99^n overstates users hit); why the mean exceeds the median; p99.9. Added: nothing.

## 2. Utilisation
Mostly correct. Wrong: "planning from it overloads the server". The lesson says the 4.19 ms plan "keeps the core 99.7% busy, at the edge of the 100% row": near saturation, not over. Skipped: the 100% row (p50 242 ms, p99 649 ms, repeats differing by 70%); the "Tempting, but wrong" idle-moments argument.

## 3. Queueing delay and the knee
Partly complete. Correct: latency = wait + service + 0.45 ms; p99 doubling then 2.7x; knee between 80% and 90%; 1 - rho as spare time; Kendall naming.
- Loose: "M/M/1, W = S / (1 - rho), p99 = 4.6 W" is offered as the doubled wait, but W is time in the system, not the wait. The wait doubles; W is a different quantity.
- Skipped: the worked 80% case (8.8 ms wait, 13.6 ms predicted, 14.7 measured); the factor values (1, 2.33, 4, 9, 19); the 2.3x rise from 90% to 95%; the p50 figures; M/D/1's fit (within 4% at 70% and 80%, measured higher at 90% and 95%); that the app sits near the lower, M/D/1 line.
- Added: nothing.

## 4. Arrival variability
Correct. Minor: p50 "5.2 ms up to 95%" (table: 5.1 at 95%); "at least as bursty as Poisson" is stronger than the lesson's "often burstier still". Skipped: why the even p99 still grows (own-time p99 6.6 ms against a 4.88 ms gap); the 80% examples (2S, 4S, 10S); the cures; the counter-example (even 95% beats random 70%).

## 5. Little's law
Correct. Skipped: the stable-system condition (only implied by "any stable system"); the 19.55/s row (49.3 against 49.8); the knee-run count of 2.7; the run (a) check (63.8 against 64); the 2,520-reply sizing. Added: nothing.

## 6. Pooling
Correct on the story: split against shared, the 0.23 ms round trip, 18.3 against 48.4 ms, 0.75S against 4S. Skipped: Erlang C's 59.6%; the capacities (914, 868) and equal-rate comparison; the 2.6x ratio and its 2.1 to 3.2 range; the eight-server example (0.88S at 90% against 2.33S at 70%); the policies (random, round-robin, fewest outstanding); the "Tempting, but wrong" box. The reader omits that the round-trip cost is inferred, not measured.

## Sections where the lesson itself is probably unclear
1. **Section 3's figure step list.** M/D/1 and M/M/1 lines come before the notation, the factor and how the lines were computed; the reader could not say why the factor explains the p99.
2. **Mean wait against p99.** The lesson calls rho/(1-rho) "the whole story of the knee", but it is a mean-wait factor: it grows 4x from 50% to 80% while the p99 grows 2.2x. The summary's puzzle table repeats the mismatch. The reader's W-versus-wait slip suggests the notation is easy to confuse.
3. **Section 5's run (a).** Its 3,712 reads/s clashes with the 227.7 capacity because run (a)'s setup (no knob) is never given.
4. **Section 6.** The switch from the measured M/D app to M/M/c for 0.75S and 59.6% is unexplained; round-robin is undefined; the figure's fifth point has no table row; why 59.6% waiting still gives a five-fold drop in wait is not read out.
5. **Opening setup.** The knob and "one at a time" (why the event loop does not overlap reads) are used before they are explained.
6. **Section 2's 4.19 ms sentence** is hard to parse, and the 0.2 ms (inside S) and 0.45 ms (outside it) overheads are never separated.
