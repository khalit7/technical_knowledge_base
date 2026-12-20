# Checker v3: lesson 5 against the reader's EXPLAIN BACK answers

## Section by section

**Where we are (opening).** Correct and mostly complete. Nothing wrong or added. Skipped: reads are timed from the moment they were due, and the repeat spread (40 to 66% at 80% and above, "read as rough"). It skipped these because they are setup detail, not claims of the lesson.

**1 Percentiles.** Correct. The figures (4.5 to 72.6 ms, p50 8.7, mean 10.9, p99 36.4, 63% at n=100) match. Skipped: p99.9 needs tens of thousands of samples; "36% of reads were slower than the mean"; the independence caveat (slow reads cluster, so they hit fewer users); the aside on why you cannot average p99s. Added: nothing.

**2 Utilisation.** Correct on the main line. Skipped: the warning "Measure S with the core saturated, not from the app's own timer" (a timer-based plan for "95%" really runs at 97.5%); the mean gap between arrivals (5.49 ms); the fact that capacity is 1 ÷ S. It says the line "never settles" at capacity, and the lesson gives the reason only indirectly. Added: nothing.

**3 Queueing delay and the knee.** Correct. "Within 4% at 70 and 80%, above at 90 and 95%" matches. Skipped: the 100% case (p50 242 ms, p99 649 ms); "ρ ÷ (1 − ρ) is 2.33 at 70%"; the M/M/1 p99 values. Minor: "M/M/1 waits about twice as long" is repeated as in the lesson without saying which quantity, and the lesson does not say either (the mean wait is exactly 2 times; the p99 line is only about 2 times).

**4 Arrival variability.** Correct, with one small overstatement. "Real traffic is at least as bursty as Poisson" is stronger than the lesson, which says traffic is "close to Poisson over short windows ... often burstier still". Also says "p50 stays at 5.2 ms up to 95%" where the table shows 5.1 at 95% (trivial). Skipped: the coefficient of variation definition; even-arrival tail partly unexplained (22.8 ms vs about 9.5 ms in simulation); "same average load, same latency" is wrong (even 95% beats random 70%); Kingman is an estimate below high load.

**5 Little's law.** One real error: "matched λ × W exactly (25.6 ... 49.3 against 49.8)". The lesson says the mean "lands on" λ × W, and its own table shows 49.3 against 49.8, so "exactly" is wrong for row 2. Otherwise correct (2.7 reads, 3,712 × 17.2 ms = 63.8 against 64 users, no DB connection held across the 2.5 s call). Skipped: the law needs only a stable system and long-run averages; it says nothing about percentiles; size for the busiest minute; 1,000/s gives about 2,520 streams. Added: nothing.

**6 Pooling.** Correct. "2 to 2.6 times" fits the table (1.96 to 2.6). "59.6% against 80%" is right (an arrival waits only if all four are busy). Skipped: mean wait 0.75S against 4S; eight servers at 90% beat one at 70%; the pool costs 0.23 ms per read in shared mode; round robin builds smoother separate lines.

**Summary and puzzle table.** This is a description of contents, not a test of understanding. One slip: "the p99 grows faster than the load because ρ ÷ (1 − ρ) grows faster" blurs the lesson, which says the p99 grows less than the factor (2.2 times against 4) and follows it only roughly.

## Where the lesson itself is probably unclear

1. **Section 2: where the database time goes.** The reader could not say whether S is core time or handler time including the Postgres call. The lesson lists the fixed part as network, client and send lag only, so a read's database wait is placed nowhere. This is the strongest finding.
2. **Opening setup paragraph.** Pinned core, load generator, "due to arrive" timing, coordinated omission, runs (a) and (b), "course world": too many undefined notions before the first idea.
3. **Section 2 main line uses "the app's own timer" before introducing it** (it is named only in the aside). Why eight users saturate the core is also not said.
4. **Section 1: the cause of the spread** (same work, 4.5 to 72.6 ms) is not stated as waiting until the "Next" line.
5. **Section 3: the knee** has no computable definition. "Twice as long" for M/M/1 does not name its quantity. The knee's dependence on S is never stated.
6. **Section 4: the Twitter example** blurs a rate peak with gap-to-gap variability (c_a).
7. **Section 5: "inside the app" 2.7 reads** uses the 14.7 ms client-side latency, which includes about 1 ms outside the app. Headroom for the wandering count is not sized.
8. **Section 6: "whichever copy answers first"** should read "becomes free"; Erlang C is named, not shown.
9. **Summary: W and "p99 = 4.6W"** appear in the main line only there; they are defined in a closed aside. "Keep utilisation left of the knee" gives no operating number.
