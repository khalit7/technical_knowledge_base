# Lesson 5 expert review v2 (round 2: changes only)

Scripts: (outside the repo) (md4_v2.py, md4_many.py, round-1 M/D/1); no Docker.

## Errors

1. **Section 2:** "about 0.45 ms of network and client time (... so it also holds the timer's missing 0.1 ms)".
   - The 0.1 ms is inside S, so this lists it as outside S.
   - Outside S is the one-at-a-time client time minus S: 4.82 - 4.39 = 0.42 ms on means (0.25 on p50s; knee.json).
   - The 0.45 offset works only by coincidence. **Fix:** "about 0.4 ms: a lone read's client time (4.8 ms) minus S".
   - The 5.2 ms no-wait read checks: 4.64 + 0.56 lag.
2. **Section 3:** "near 100% ... it keeps pace or more (factor 4.75 times, measured p99 6.2 times)".
   - Exact M/D/1 p99 grows only 4.0 times from 80% to 95% (50.3 to 202.2).
   - "Or more" is the measurement's excess over theory. **Fix:** "theory nearly keeps pace (4.0 times); the measurement grows faster".
   - The stated reason ("adds the service time") is incomplete. The wait's own p99 grows 3.1 times from 50% to 80%, because the share of reads that wait at all rises.

## Doubtful but defensible

- **M/D/4 at 824, "the four gave 55.1 to 56.5":** my 16 seeds × 4M give 53.8 to 59.2, mean 55.8 (SE 0.4).
  - The line is sound; the range understates per-seed noise.
  - "7% below" is confirmed.
- **A9, "with the lag removed the p50s are 4.81 and 4.64":** that is the p50 minus the *mean* lag.
  - The lag at 30% is wide (p50 1.0, p90 1.9).
  - On means 4.92 against 4.82, so about 0.1 ms remains. Say "about".
- **4.28 against 4.39:** the timer is one at a time, S saturated. The uvicorn 0.1 ms is inferred, not measured.
- **Kingman:** "worse than any c_a it can express" is too strong; "can be far worse".

## Attribution of the exact M/D/1 formula

- Wikipedia (M/D/c) credits the distribution to Erlang (1909), citing Franx, "A simple solution for the M/D/c waiting time distribution", *Operations Research Letters* 29(5):221-229, 2001.
- It credits the c-server form to Crommelin, *P.O. Electr. Engrs. J.* 25:41-50, 1932.
- I could not open Erlang or Franx. From memory, unverified, Erlang's delay result is in his 1917 paper.
- **Safe wording:** "known since Erlang; see Franx (2001)". Iversen and Staalhagen (*Electronics Letters* 35(25), 1999) note its instability near rho = 1, which the page's high-precision decimals handle.

## Checked and correct

- **Computations:**
  - md_exact.py, run: 13.15 to 202.22, the same as my mpmath evaluation. "Simulation 2 to 4% high": correct.
  - 13.6 + 0.58 = 14.2 ms, against 14.7 measured.
  - The ratios 2.2, 4.75 and 6.2.
  - Timer means 4.27 to 4.33 ms; 222/s means 97.5% busy; 39 against 19.
- **Section 6:** split 2 to 17% above its line, shared 14 to 23% above; 824 repeats spread 27%; Erlang C 59.6%; the 607/s point; round-robin c_a^2 = 1/4.
- **A9 and Kingman:** A9's 1.04 against 0.57 ms; Kingman's "ratio tends to 1".
