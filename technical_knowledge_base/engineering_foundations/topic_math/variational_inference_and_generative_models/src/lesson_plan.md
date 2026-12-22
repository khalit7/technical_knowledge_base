# Lesson 21 (The maths of diffusion and flows): the plan

Course plan: `../../src/course.md` (row 21); a wider lesson, the last of Part 7 and of the numbered lessons. Numbers: `out/numbers.json` (`compute.py`); `check_numbers.py` checks the page against it.

## The one number, and why this one
A pause is -5 (2/3) or 10 (1/3), in hundredths of a second from the toddler's average pause: mean 0, two hills, so that a generator has something to make (a single Gaussian would only turn one bell into another). Because only two clean numbers exist, the best guess, the score, both walks and the bound are exact sums of two terms. It is not the mood (the world's moods are 1/2 each). Words are discrete, so the noise goes on a number: said once.
Noise is added without shrinking, x = clean + sd × noise. DDPM's shrink is one division (section 1), checked in `compute.py` (`ddim_same`).

## Sections: question / instance / wrong idea / figure
1. **Noising process**: 10 with noise -0.6 at sd 8 is 5.2; sd 4 to 8 adds the variance 48. Wrong: sds add. Two bars that melt.
2. **Best noise guess**: 1.275 or -0.6, shares 0.5151 and 0.4849, average 0.3658, clean 2.274. The average rule. Wrong: the network finds the noise that was added.
3. **Score**: one hill 0.6 ÷ 8, two hills by the same shares, -0.0457; Tweedie. Slogan. Wrong: it points at the nearest pause.
4. **Sampler (DDIM)**: 5.2, 3.737, 3.978, 9.883; shares by number of steps; the border argument. Wrong: every number returns to where it came from.
5. **KL of one step**: a table of four places at level 4, best at 8.8; true step N(8.8, 12) against the model's N(3.005, 12), KL 1.399 = 1.5 × 0.9328. Wrong: good training brings the KLs to 0.
6. **Diffusion ELBO**: the chain x_0, x_4, x_8; q turned around with x_0 known; the ELBO in one line, one chain by hand (10, 8.8, 5.2: -0.005, -0.031, -1.399), the averages in one sentence (-1.92, floor 0.146 against 0.283); the top 0.78 against 0.012. Weights dropped by choice; the whole bound in an aside.
7. **Guidance**: a yawn; g = 3 gives -1.0607; 0.902 against 0.931. ln (p^g): the formula has a power. Not exact above size 1: a table of clean guesses, 13.69 against 9.43 at 5.2, 1.87 against 5.49 at -5; then 0.119 (power of the average) against 0.213 (average of the powers). In an aside: the slopes, the ratio 0.56; the border at level 8 stands at -2.41 against -4.48.
8. **Flow matching**: same border argument, other roads; 6.275 and -10.6, average -1.908. Wrong: straight roads, so one step. Change of variables in an aside.
**Build it** (exact, walk, trained network), **summary**, **Part 7 recap** with one problem, **interview**.

## Every number, one job
-5, 10 the pauses; 2/3, 1/3 how often; 8 the noise sd, 64 its variance (also the sd of the first level: said where the ladder starts); 5.2 the noisy number; 1.275, -0.6 the candidates; 1.5 only the weight of section 5; 12 only the variance of the step back.

## Letters
p model, q noising process, x₀ clean, x₈ the number at noise sd 8, σ any noise sd, ε the noise (sd 1), ε̂ the guess, g the size of the guidance, t the time on a straight road (section 8 only). z stays the hidden cause and is not used in formulas here.
