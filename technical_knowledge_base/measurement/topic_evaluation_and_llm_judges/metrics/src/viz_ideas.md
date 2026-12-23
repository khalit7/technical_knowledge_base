# Visual ideas: lesson 3 (Metrics)

Built (Reading tab, each beside the idea it shows):
- Opening: rise in all three and word use over SFT and DPO, bars with 95% intervals; the two verdicts labelled.
- Section 1: normalisation table on three guest answers; dot strip of the all-three rate under strict, rule and lenient word matches (gold stories against robin checkpoints).
- Section 2: token F1 by hand as word chips (shared words green); guest base against Instruct under four metrics.
- Section 3: 100 checkpoints, all three against word use, with the cube curve; p^L curves for answers of 1, 3 and 10 tokens (a calculation).
- Section 4: first sentences of request 0 as word chips against the gold sentence; ROUGE-L against the right and a wrong gold story along the chain, with the judge's counts.
- Section 5: six graders, right answers found and wrong answers passed.
- Section 6: pass@k and pass^k against k for three checkpoints; requests by number of passing answers out of 4.

Not built, worth considering:
- A matcher threshold slider (found against passed as the threshold moves); left out because choosing the threshold on the same 400 answers fits the grader to its test. Needs a held-out half.
- A stepper for the pass@k estimator: four answers, all pairs drawn, the failing pairs crossed out.
- Edit distance as an alignment grid on "zoroastrian" against "zoroastrianism".
