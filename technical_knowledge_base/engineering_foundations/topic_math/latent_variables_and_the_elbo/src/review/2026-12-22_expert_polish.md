# Expert check of the polish, lesson 20

**No error in a formula, sign or number. Nothing blocks publishing.**

## Small corrections

1. **Autoencoders page, both β sentences (repoint 48 and 51):** true, but "these bounds" refers to nothing there. Say: "every β of at least 1 trains on a bound of log p(x), and β = 1 on the tightest; below 1 nothing is guaranteed".
2. **Section 9, new aside:** "the decoder was never trained there". A normal guess reaches everywhere, so: "was hardly ever trained there".
3. **Calculus page (repoint 28):** its sentence derives the ELBO by Jensen, which is in lesson 20's section A3, not in section 4. Say "sections 4, 6 and A3".

## Checked and correct

- **Section 4:** "too low on average".
- **Section 7 (SymPy):** the chain rule line, −4(1.5 − z). Our bracket minus 2.5(z − 1.2)² is exactly 0.9, so the posterior is a normal with mean 1.2 and variance 0.2. "Two bells ... give a bell" holds up to a factor.
- **Section 8 (SymPy):** both written-out lines and their signs; averaged and subtracted, they give the KL formula.
- **Section 9, aside:** the two forces, and no guarantee against holes.
- **Build it:** −1.870 at step 10 is above −1.931; reaching the evidence does need the posterior's exact shape. All four blocks rerun, output identical.
- **Section 6:** the aside is complete after the move; "step 3" still points to the right list.
- **Cuts:** nothing cut is still needed in the summary, interview answers or figures.
- **OWNERS rows:** true; the five anchors that the links use exist; D2 to D8 match the variational page.
- `check_numbers.py`: 0 problems. No page errors.

Not done: links and reading times on the other pages not tested.
