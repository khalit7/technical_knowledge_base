# Checker v2: lesson 5 vs the reader's EXPLAIN BACK

Verdict: every explanation is correct against the lesson. Nothing is wrong and nothing is added. The gaps are skipped steps, plus a few loose spots in the lesson itself.

## Opening
Correct. The 1.6x load, 2.2x p99, an eighth and 2.7x all check out. Skipped: the setup (4 ms knob, reserved core, timing from the due moment). "Course world" and "run (b)" are never defined.

## 1 Percentiles
Correct and complete. The reader's sequential-calls question is fair, since "as slow as its slowest call" holds only for parallel calls.

## 2 Utilisation
Correct: 227.7 reads/s, S = 4.39 ms, 80% busy, 242 ms at 100%, and the timer's 0.1 ms gap turning "95%" into 97.5%. One slip:
- The reader calls the 0.45 ms and the 0.6 ms both "outside S", and drops that the 0.45 ms "also holds" the timer's 0.1 ms, which is inside S. The lesson's own heading says "outside S" too, so the lesson contradicts itself here.
- The reader's sum 4.39 + 0.45 + 0.6 = 5.44 ms, against the stated "about 5.2 ms", is the reader's own arithmetic. The mismatch is real (the 0.1 ms overlap, and a mean lag against a p50) and the lesson never reconciles it.

## 3 Queueing and the knee
Correct: W_q = ρ/(1 − ρ) × S/2, 8.8 ms at 80%, factors 1/4/9/19, M/D/1 against M/M/1 (about twice), the 4% match, knee between 80% and 90%. Skipped:
- M/M/1's W = S/(1 − ρ) and p99 = 4.6 W;
- that the factor sets the mean wait, not the p99 (the reader only says the p99 "follows roughly").

## 4 Arrival variability
Correct: the 4.88 ms gap against 4.39 ms of work, the 3.4 ms median random gap, Kingman and its special cases, 10S at c_s = 2. Skipped:
- that the even p99 still grows (9.7 to 26.1 ms), unexplained in the lesson;
- that Kingman is exact only near 100%.

## 5 Little's law
Correct and complete: 25.6 streams, 2.7 reads, 63.8 against 64 users, 2,520 replies, 2,500 connections against 100, averages only.

## 6 Pooling
Correct: 48.4 against 18.3 ms (2.6x), 59.6%, 4S falling to 0.75S, and the consequences. Skipped:
- the 0.23 ms round-trip cost of shared mode (868 against 914 reads/s);
- the "four copies are not a four-times-faster server" box.

## Where the lesson itself is probably unclear
1. "Course world", "run (b)" and (in section 5) "run (a)" are never defined; the reader was lost at both.
2. Section 2's two measurement paragraphs: the 0.45 ms overlaps S, "outside S" is wrong for it, the 5.2 ms does not add up, and they lean on forward references to sections 3 and 4.
3. Section 3's "p99 measures the spread of the waits... or more" has no reason behind it. "Memoryless" comes before its aside. The knee reads as universal until section 6 moves it.
4. Section 4: "two levers of the same size" is vague. The unexplained stall and "a reviewer's calculation" sit in the main line.
5. Section 5's run (a): why 64 users and sub-millisecond reads give 17.2 ms is left to inference.
6. Section 6's setup: the inferred round trip and two capacities come before the result. The Erlang C 59.6% and the W_q formula are given without derivation.
7. The growing-diagram caption says "now as four copies" and also "not a new block".
