# Lesson 2 (Vectors: length, angle and similarity): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 2); world: `../../src/world/README.md`. By-hand numbers: the world's `numbers.json` (`vectors.*`); the rest: `out/numbers.json`, written by `compute.py`. `check_numbers.py` checks the page against both.

## Opening
- Last lesson: scores become probabilities and a loss. It started from the scores (2, 1, 0).
- The puzzle: the grown model was never told what a cat is, yet its lists of 32 numbers for cat and dog are close (0.827) and those for cat and sat are not (0.076). What does close mean for lists of numbers, and why does it make a good score?
- 7 core ideas: vector; dot product; length (norm); cosine similarity; unit vectors; projection; near-orthogonality.

## Decisions
- Words: probability (not share), score, table (not matrix) for W and E. Lesson 1 is named without a link until it is published.
- **The shadow has one place.** Section 4 defines it as a length (how much of x lies along a line); section 6 turns it into a vector and studies what is left over. It does not move.
- The two definitions of the dot product are joined with Pythagoras only (aside in section 4); the law of cosines version is on Advanced.
- "No closer than a random pair", seed 0, for 0.076 (other seeds: -0.055 to 0.265). Never "unrelated".
- The 1/sqrt(d) rule carries two conditions: at least about ten dimensions, and random directions. A trained table is read against its own average pair (0.109 over all 1,999,000 pairs; the world's spread over the 500 commonest words is not used).
- Causes: that close words are treated alike is measured (swap run); that alike next words made them close is said as likely, in an aside, with the measured next-word counts.

## Sections: question / instance / idea / formula / wrong idea / figure
1. **Vector**: x = (2, 1) as list and arrow; cat, dog, cat head to tail; 3x; -x; a - b. Wrong: only two or three dimensions make sense. Figure: stepper on the plane.
2. **Dot product**: 2, 1, 0 again, then x = (1, 2) with sat = -3: the sign. Slogan. Then the same sum on 32 numbers (1.2977 and 0.1885). Wrong: a * b in NumPy is not a dot product. Figures: two steppers.
3. **Length**: Pythagoras, 2.236; x . x = 5; distance; three dimensions by doing it twice; L1 and max in a few lines. Wrong: lengths add up; len(x). Figure: static triangle.
4. **Cosine similarity**: the shadow, the fraction 0.894, 0.447, 0, then the formula; the table of angles; cat and dog 0.827. Wrong: 0.827 is not 83% alike. Figure: stepper.
5. **Unit vectors**: should length count? x doubled: scores double, probabilities sharpen, cosines stay. cat's neighbours by dot product (hey, sara, lila, itself fifth) and by cosine. Figure: bars.
6. **Projection**: one number c for "c cats and c dogs": 1, 2, 1.5; the error is perpendicular; c = 3/2. Wrong: dividing by the length and not by v . v. Figure: stepper.
- **Build it**: cosine and nearest words in NumPy, checked with PyTorch; what closeness buys (swap cat for dog at cat's length: 2.828 to 2.887; for sat: 3.200). Wrong: close means the same meaning (big and small 0.788, cat and cats 0.391). Figure: nearest words, ten buttons.
7. **Near-orthogonality**: the draw at 3, 32, 768 dimensions. Figure: three histograms.

## Closing
Summary, terms, interview questions; what is missing: 2,000 dot products at once, lesson 3 (matrices).

## Advanced
Law of cosines; what makes a length a norm, the three unit shapes and L1's corners; distance against cosine; other ways to write a dot product; GPT-2's cosines and centring; how the numbers were made.

## Terms, in order of definition
vector, entry, dimension, arrow, scalar; dot product; length, norm, distance; shadow, cosine similarity, theta, orthogonal; unit vector, normalise, embedding; projection, error; random direction, near-orthogonal.
