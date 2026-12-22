# src: The maths of diffusion and flows (lesson 21)

Ids `df-` (Reading), `da-`, `vi-*`, stage `stg-diff` (Advanced; the anchors of the page's first version), shared classes `pz-`, storage key `diffusion-math-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths as `$...$` and printed code in the new parts (`page_text.py`), LaTeX in the Advanced parts (`tex2mathml.mjs`), links (`{{text|url}}`).
- **Numbers**: with `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4`: `compute.py` (Reading tab, `out/numbers.json`), `run_blocks.py` (the printed code of `build_it.py` with its real output, `out/blocks.json`, and five training seeds, `out/seeds.json`), `recompute.py` (Advanced tab, `inputs/numbers.json`, whose weights go to the stage).
- **Checks**: `check_numbers.py` (arithmetic chains, numbers, claims, the printed code rerun), `node src/check_stages.mjs [shots dir]` (seven steppers, the browser's guess, walks and speed against `compute.py`, the schedule widget, old anchors), `node src/check_js.mjs` (noise schedules against `recompute.py`), `terms.json` (`html_utils/term_order.py`), `make_ledger.py <old ledger>` with `rekey.json`.

## Rebuilt as lesson 21 (2026-12-22)
- **Example**: two pauses, -5 (2/3) and 10 (1/3), so that the best guess, the score, the walks and the bound are exact two-term sums. Noise without shrinking, x = clean + sd × noise; section 1 and D6 give the one division that links it to DDPM.
- **Left for lesson 20**: sections 1 to 4, the VAE half of 6, D1, mistakes 1 to 5, the ELBO widget, the optimiser, the bound by K, the gap split and three stages; section 5 is on lesson 19. Every old id is still here (`da-moved`), so old links open the Advanced tab.
- **Repaired**: D7 says that guidance is a rule of thumb once noise is present (0.943 against 0.707); D2 no longer says that autoregressive flows repair a two-humped posterior; D4 names both choices of the step's variance. D8 has the proofs of Theorem 2 and of the average velocity. log is written ln. The Monte Carlo numbers of D3 and D5 come from the shorter `recompute.py`, so their random draws changed.
- **Choices**: on a halving ladder all ELBO weights are 1.5, so the Reading tab only says that DDPM's differ much; D4 has them (0.600 at step 2 with the true step's variance, 0.27 with the other choice). The guidance table walks from level 2,000 in 6,000 steps, so its difference from the sharpened crowd is not a step error (at size 1 the walk gives 0.599 against 0.600). The network is measured with five seeds.
- **Ledger**: 593 units, ids kept.

### Review rounds and scores (reports in `review/`)
| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 | Round 6 |
|---|---|---|---|---|---|---|
| Opening | 5 |  |  |  |  |  |
| 1 Noising process | 5 |  |  |  |  |  |
| 2 Best noise guess | 4 | 5 |  |  |  |  |
| 3 Score | 4 | 4 |  |  |  |  |
| 4 Sampler | 3 | 3 | 4 |  |  |  |
| 5 KL of one step | (part of 5) | (part of 5) | 3 | 3 | 4 | 4 |
| 6 Diffusion ELBO | 2 | 2 | 3 | 3 | 3 | 3.5 |
| 7 Guidance | 3 | 3 | 3 | 3 | 3 | 3.5 |
| 8 Flow matching | 3 | 4 |  |  |  |  |
| Build it | 4 |  |  |  |  |  |
| Summary | 5 |  |  |  |  |  |
| Part 7 recap | 5 |  |  |  |  |  |
| Interview | 4 |  |  |  |  |  |

Expert, round 1: no wrong number in the example, nothing lost from D2 to D8; five wrong sentences (why the score at 5.2 points left; the last step's weight; walks ending at an example; where guided and sharpened slopes agree; L_0 called a KL) and six doubtful points, all taken.

Changes after round 1: section 5 sorts the ELBO on the smallest chain (x_0, x_4, x_8) before anything general, says why q is turned around with x_0 known, why the model may use the variance 12 and why 2.274 goes into its mean, and treats the two ends apart; section 4 says why levels may be subtracted and turns speeds into a count of crossings; section 6 goes from guesses to slopes and shows why guidance is not exact (0.4925 cubed = 0.119 against the average of the cubes, 0.213); section 7 restates the border argument for any road and has its step as a formula; Build it gives the network's error beside the lowest possible one (`out/loss.json`). To stay within 35 minutes, the shares behind 9.43 moved to a closed aside, and DDPM's level at step 500 left the Reading tab (it is in D3).

Round 2 read sections 2 to 7 (by their old numbers; the table uses the present ones). Expert, round 2: all five errors fixed, the arithmetic right, one wrong sentence (a VAE and a diffusion model do not both raise an ELBO: DDPM's weights are left out) and four doubtful points, all taken.

Changes after round 2: section 5 became two sections, the sorting (with the ELBO in one displayed line and a static figure of the chain) and the KL of one step (the two pulls solved in one line); section 4 has the border argument backwards in small steps and says that the guessed noise is taken away, not the real one; section 7 keeps one paragraph on why guidance is not exact and answers why it goes too far at 5.2 and still gives fewer long pauses: left of -0.67 (level 8) its clean guess is too low, so some starts are held back. Tested with the walk from level 2,000: the pushes that are too far left alone give 0.889 long, those too far right alone 0.938, both 0.902, the sharpened crowd 0.931 (`check_numbers.py`). Moved to closed asides: the ratio of the two powers, 9.43, the level 2,000, stretched against fresh noise.

Round 3 read sections 4 to 7. Expert, round 3: round 2's points all right, two small errors (a section number in D4; the place -0.67 holds at level 8 only) and three doubtful points, all taken.

Changes after round 3: section 5 splits the pair (x_4, x_8) in both orders and carries the pause 10 through the bound (-0.117, -0.781, -1.024, together -1.92); the last step is named as a choice between two pauses; section 6 says first that the KL is a squared distance, then uses the average rule, and says that exact networks are the same with any weights; section 7 compares the clean guesses of the sharpened crowd and of guidance at 5.2 and -5 (9.43 against 13.69, 5.49 against 1.87) and explains "too few" by the border at level 8 between the starts that end short and long (-4.48 against -2.41). Moved to closed asides: the argument with the powers, the reason for the KL of two normals, the general weight. Cut: DDPM's weights 0.600 and 0.0060 in the Reading tab (D4 keeps them).

Round 4 read the whole lesson once and reported on sections 5, 6 and 7: nothing wrong, but too much to take on trust at once. Expert, round 4: two wrong sentences (the floor 0.146 was set beside the toddler's 1/3, but it is a floor for this small model's own probability of a 10, 0.283; guidance is exact at size 0 too, not only at size 1) and two doubtful points, all taken.

Changes after round 4, by removing and replacing: section 5 opens by saying that the puzzle is answered, works one chain by hand (10, 8.8, 5.2: -0.005, -0.031, -1.399, together -1.44) and gives the averages in one sentence, with 0.146 against 0.283 (integrated in `check_numbers.py`); section 6 finds the true step from a table of four places before the slopes, and says once what training can and cannot lower; section 7 keeps the recipe, the aim, the table of sizes and the reason (0.119 against 0.213). The slope argument, the clean guesses, the border and the two kinds of errors are together in one closed aside.

Round 5 read the lesson once and reported on sections 5, 6 and 7. The ELBO's hand chain used numbers that the next section derived, and the guidance section used a power without saying where the formula has one. Expert, round 5: two sentences said too much (the model's step is the best possible one only with the variance 12; a network trained anew for a clue and a size could give the exact guess) and three small points, all taken.

Changes after round 5: the two ELBO sections changed places, so "KL of one step" is now section 5 and "Diffusion ELBO" section 6 (the table above uses the new numbers; the paragraphs on rounds 1 to 4 use the old ones). Section 5 writes both means beside each other and has the KL of two normals; section 6 has the weights that DDPM drops and the bound in numbers. Section 7 says in the main line that g times as far in ln is a power, why one place is not yet the reason (the ratio 0.56 becomes nearly 1 far out), why every number still ends at a pause, and why size 1 is not enough. The origin of the name "classifier-free" moved to the closed aside.

Round 6, the last, read the whole lesson and reported on sections 5, 6 and 7. Expert, round 6: no error, cleared for publishing; two of the three optional clauses taken. Sections 6 and 7 ended at 3.5 and were changed once more in the polish; no reader has scored them since.

Polish after round 6: section 7 shows the error of guidance in a table (right clean guesses 9.43 and 5.49, guided 13.69 and 1.87) and gives the reason in two sentences; the slopes, the ratio 0.56 and "one crowd" are in the closed box. Section 6 says how 0.283 is computed and why it is below 1/3 (0.331 with 100 levels from 64 to 2, in `check_numbers.py`), and which way round the KL stands. Section 5 names what the best mean makes smallest and the left side of the slope line, and says that 8.8 is the middle of a spread.

## History before the rebuild
The page was "Variational inference and generative-model maths" (built 2026-10, split layout and 3D stages 2026-11-07). Its measured MNIST VAE and two-moons runs moved to Autoencoders and VAEs and to Diffusion from zero on 2026-10-26; the rest of its notes are in the git history of this file.
