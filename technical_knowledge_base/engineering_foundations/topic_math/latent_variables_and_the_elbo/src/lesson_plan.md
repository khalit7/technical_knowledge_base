# Lesson 20 (Latent variables and the ELBO): the plan

Course plan: `../../src/course.md` (row 20); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` or `out/numbers.json`; `check_numbers.py` checks the page against both.
The reader has lessons 0 to 5, 7, 8, 12, 13, 14, 16 and 19. Jensen's inequality is not taught in any summary, so the ELBO comes from the product rule; Jensen stays in Advanced.

## Opening
Four recordings, eight words each, no moods written down. With the moods we could count, with the tables we could find the moods. The letters switch.

## Sections: question / instance / wrong idea / figure
1. **Latent variable**: one "sat", two ways, 1/8 + 3/8. Wrong: a mixture is an average table ("sat sat": 0.3125 against 0.25). Box of areas.
2. **Posterior**: 1/4, 3/4; ratios 1, 3, 9, 3. Trap: 1/2 is prior and evidence. Breaks for 20 hidden numbers. Belief bar.
3. **EM**: 81 to 16, weighted counts, rounds. Wrong: EM finds the truth. Guesses and tables.
4. **ELBO**: guess 1/2: -0.837, gap 0.144 = KL; why divide by the guess (importance sampling), why ln first; four lines. Wrong: the ELBO is ln of the evidence. Curve with a free guess.
5. **Two parts of the ELBO**: the KL to the prior beside the KL to the posterior; -0.562 - 0.131. Wrong: this KL should be 0. Two curves.
6. **Why EM climbs**: gap closed, bound lifted; -32.732, -32.421, -32.134. Staircase.
7. **Continuous latent variable**: N(0, 1), N(z, 1/4), x = 1.5; ln of a normal height, once, before any drawing; strips, posterior N(1.2, 0.2) from one slope, 5 x (z - 1.2), then the two pulls; a guess by drawing. Wrong: one best z is enough. Bells.
8. **Multivariate Gaussian**: covariance matrix as the cloud's shape; KL 0.818 + 0.932. Wrong: narrower is better. Clouds.
9. **VAE loss**: reconstruction minus KL, -1.546 - 0.657; amortised guess; weight on the KL; 784. Flow of one step.
**Build it**: the bound, EM, EM on 19,791 stories, the small Gaussian by gradient ascent. **Summary**, **what is missing** (fix the guess, take small steps: lesson 21), **interview**.

## Letters
p model, q guess, x seen, z hidden, μ and σ² the guess's mean and variance, ε standard normal noise, β the weight on the KL. N(mean, variance) always.
