# Expert check of lesson 11's final polish

Script: `~/kb_data/swe/review_work/expert_l11/v4/shared.py`

## ERRORS

1. **S5: "if the model and the database shared one, a slow model would stop the reads."** Not with five in a row: 111 good reads a second fall between 28 timeouts and reset the count, the same flaw as the old example. I simulated the breaker's rules (400 runs of the slow 40 s): it never opened in 21% of runs, and the median run answered 90% of the reads. Counting the messages' own database work too: 50% and 100%.
   **Correction:** "if the model and the database shared one, a breaker opened by the model would refuse the reads too."

2. **S5: "a dependency that fails half of its calls may never fail five in a row".** At random, that takes 62 calls on average, about 2 s at 28 a second.
   **Correction:** "And a dependency that fails one call in ten gives five in a row only about once in 110,000 calls, so other breakers count the share."

## DOUBTFUL

- **S4, "The budget alone we did not run":** true of this storm only. Section 3's run (f) also tried a budget without backoff: 43% at 150 a second, against 14% (plain retries) and 66% (none). Better: "In this storm we did not run the budget alone."
- **S1, "took their core":** better "took the app's core".
- **S7, "checks it once":** "it" is unclear after the new clause: "checks the database once".

## CHECKED

- **S1, the opening's reads:** with the loop corrected, 100, 98 and 98% were answered during the fault, against 46, 51 and 53%.
- **S1, what ended it:** in the 130 s run the last 20 s of messages got replies only after the load stopped; the restarted runs recovered.
- **S1, loop steps 1 and 5:** true from the loop's start.
- **50 others:** 190 - 140 = 50; 112 + 50 = 162.
- **S2, the 49 s:** 20 for the model, about 2.5 for the reply, the rest in the starved app.
- **S5's aside:** the slow clean-up bracket matches my run.
- **S7:** right on Kubernetes; agrees with A12.
- **S8:** the timeout covers only the model call, after the database work (`main.py`); agrees with section 2.
- No other changed sentence contradicts an unchanged one.

Fix first (the two sentences in section 5)
