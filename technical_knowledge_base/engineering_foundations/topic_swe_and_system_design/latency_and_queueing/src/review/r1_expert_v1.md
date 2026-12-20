# Lesson 5 expert review v1

Scripts: (outside the repo) no Docker run.

## Errors

1. **Section 6 aside:** "lie on the dashed lines or above them ... within 1% at 781 ... for split and at 824 for shared".
   - The lines come from single-seed simulations, and their noise matches the claimed agreement.
   - Split, exact M/D/1: 68.8 and 102.1 ms (page: 70.1 and 107.6).
   - Shared M/D/4, four seeds of 4M: 29.2 and 55.5 ms (range 53.6 to 58.9; page: 27.8 and 51.9).
   - So shared at 824 (51.7 ms) sits about 7% *below* its line. **Fix:** use converged lines and drop both claims.
2. **Section 3 aside:** "For constant work (M/D/1) no such closed form exists ... within 3%".
   - An exact finite-sum CDF exists (Erlang/Crommelin; attribution from memory).
   - Its p99s: 13.15, 19.50, 33.33, 50.33, 101.0 and 202.2 ms. The page's 103.2 and 210.2 are 2% and 4% high.
   - The 3% gap in the mean is simulation noise. **Fix:** "no simple formula like 4.6W", with the exact values. Conclusions unchanged.
3. **Section 2:** "4.19 ms ... the other 0.2 ms is work the timer does not see", and "99.7% busy".
   - 4.19 ms is a p50, while S = 4.39 ms is a mean.
   - The timer's mean (app plus database, over the repeats) is 4.27 to 4.33 ms, so the unseen work is about 0.1 ms.
   - Planning on that mean, 0.95 ÷ 4.28 ms = 222 reads/s, which is 97.4% busy.
4. **Section 4:** "a slow read makes the next one or two wait" (meant to explain the even-arrival tail).
   - Lindley with even 4.88 ms gaps and service like the sequential check (p50 4.0 ms, p99 about 6.7 ms) gives p90 6.2 ms and p99 9.5 ms.
   - Measured at 90%: p90 16.2 ms and p99 22.8 ms. A tenth of reads waited over 10 ms, which takes stalls, not outliers of a few ms.
   - **Fix:** call it not explained.
5. **A9:** "A low-load oddity ... We did not measure why".
   - In knee.json, the generator's send lag at 30% with even gaps is 1.03 to 1.07 ms, against 0.56 to 0.59 ms at 50%. Latency minus that lag is 4.9 to 5.0 ms against 4.8.
   - Most of the oddity is therefore the generator.
   - Related: section 3's floor of 4.84 ms leaves out the mean send lag of about 0.6 ms, which every measured latency includes.
6. **Section 1:** "the target is a percentile, never a mean". SRE book chapter 4 itself gives "our average search request latency should be less than 100 milliseconds" (fetched). **Fix:** "usually a percentile".
7. **Section 4:** "Kingman's formula approximates ... any arrival pattern". It assumes independent, identically distributed gaps and service times, so correlated bursts such as retry storms fall outside it. In the aside, "tends to this value" should be "the ratio tends to 1", since the wait diverges.

## Doubtful but defensible

- **"core 14, nothing else on it":** a cpuset, not isolcpus.
- **"answers one read at a time":** the event loop interleaves reads, and the wait builds inside the app. At 95%, the database span of Server-Timing holds 51.7 of 55.8 ms.
- **p99.9 of 64.6 ms:** it rests on 5 reads (repeats 44.7 to 64.6), against the page's own "tens of thousands".
- **"Ratio 2.1 to 3.2":** it pairs values across repeats; within each repeat the ratio is 2.2 to 3.0.
- **Round-robin:** it gives each copy c_a² = 0.25, much better than random assignment.
- **Kingman:** the page's c-form equals Kingman's variance form only in heavy traffic.
- **100% row, "disagreed by 70%":** that is the p50 spread; the p99 spread is 19%.

## Checked and correct

- **Run numbers:** every table value against numbers.json and knee.json (medians, spreads, repeats, images and digests, Postgres 17.6, cpusets, run lengths).
- **Derived numbers:**
  - Rates, gaps, ρ and the ratios 2.2, 2.7 and 6.2.
  - The M/M/1 line, ρ ÷ (1 − ρ), and Kingman's 2S/4S/10S and 43.9 ms.
  - Fan-out percentages: 9.6, 63.4, 18.2 and 18.1.
  - Erlang C values and the A3 table.
  - The explorer's code.
- **Little's law:** all values. **Pool:** capacities, utilisations, the 2.6 ratio and the generator lag.
- **Code block:** run on the raw samples it outputs 10.9 and 8.7/36.4/64.6.
- **Quotes:**
  - Dean and Barroso, and Borg: read in the PDFs.
  - Stripe and SRE chapter 4: fetched.
  - Twitter: a secondary copy.
- **Theory:** the P-K derivation and the A1 formulas.
