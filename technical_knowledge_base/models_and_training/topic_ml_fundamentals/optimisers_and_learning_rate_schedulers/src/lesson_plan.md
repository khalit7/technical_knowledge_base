# Lesson 9 (Optimisers and learning-rate schedules: a step for every weight): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 9). Numbers: `out/*.json`, written by `compute.py`; `check_numbers.py` checks the page against them. Needs lesson 8 (a signal through many layers, "a step small next to the weights") and Math 10 (step limit, ravine, momentum), each in a clause.

## Opening
Lesson 7's network, eight hidden layers of 32 ReLU units, written in PyTorch the ordinary way. Four passes over the inbox. Plain gradient descent, seven step sizes from 0.01 to 10, 32 runs each: at best 1 run in 32 (2 of 224 in all; five of the seven step sizes 0), not "no run", learns. Adam learns in all 32 at each step size from 0.001 to 0.03. The slopes of the last table are 3,700 times those of the first. Which step size do you give such a network?

## Sections: question / instance / idea / wrong idea / figure
1. **One step size for all weights**: two weights, both at 0, both wanting 2; clue a on in every message, clue b in 1 of 100, so slopes -2 and -0.02. Step 0.5: a needs 7 steps, b 919. Step 50: b needs 7, a explodes. Best compromise 1.9 to 2: b still over 200. Measured: slopes table by table, plain steps. Wrong: more passes will do (they do: 40 passes, some step sizes). Figure: slopes by layer (log).
2. **Momentum**: sum = 0.9 sum + slope. -2, -1.5 give -2, -3.3. b's sum is a hundredth of a's: smooth, not equal. The same two weights with momentum: 87 steps instead of 231. PyTorch's sum, ten times smaller step.
3. **Adam**: average of slopes m, of their squares v, correct both for starting at 0, divide. Three steps for a and b, every number. Both move 0.5, 0.4913, 0.4717. Why correct: without it the first step is 3.16 times too long; the same 3.16 for a weight that wakes after a long silence. Check yourself: slopes 2, -2. Epsilon and the twenty-layer network. Figure: stepper, plain beside Adam.
4. **AdamW**: decay in one line; two weights at 1, slopes of size 10 and 0: 0.001 and 0.1 when the pull goes through the division, 0.01 each when it does not. On the inbox a tie.
5. **Learning rate**: sweep over factors of 3 on a validation set; the curve for five optimisers and two starts. From He's start all learn and the best ones are close. Too small and too large on the loss curve. Aside: range test.
6. **Batch noise**: four messages, one weight, slopes 2, 1, 0, -3 at the best place. A constant step never settles. Two cures: more messages (square root) and smaller steps. Batch size: what people do. Figure: three walks.
7. **Learning-rate schedule**: down at the end (constant against cosine, 32 pairs), up at the start (LayerNorm network at 0.01: 11 against 24 of 32; a smaller step does it better; the cause is open, see README). Evidence from RAdam and Gilmer. Figures: the shape; constant against decayed.
8. **Muon**: a table of slopes = strong pattern + weak pattern. Adam's first step loses the weak one, Muon gives both the same strength. Who uses it; Wen et al.: 1.3 to 1.4 times at 0.1B, 1.1 at 1.2B; tuning the step alone 2 times.

**Build it**: Adam in NumPy equal to PyTorch's; the full loop with AdamW, warmup, cosine, clipping; the schedule forgotten. **Close**: ideas, slogan, what people take today, terms, what is missing (lesson 10), interview.

## Letters
m, v (Math 10's velocity was also called v there: say so), nothing else. Step size and "learning rate" are the same. 0.9 and 0.999 are called beta 1 and beta 2 by the code.

## Advanced
The old Reading tab, whole, with its ids; headings A0 to A9 keep the old numbers. Corrected: O1, O2, O3, Wen et al. v3, saddles, L2 = decay for plain SGD, Muon's users in December 2026, what torch.optim has.

## Order
The brief put warmup before AdamW; here warmup and decay stand together in section 7, because both are the schedule, and batch size stands with batch noise, because both are about the same noise.
