# Lesson 21, Your own operator: plan (2026-12-24)

**Question:** how do I give PyTorch an operator that it does not have, and how do I know that it is right? **Slogan:** "Register it, then check the slope and the contract."
**Before:** lessons 9 and 10; uses 3, 5 and 7. Opens Part 5. **Next:** lesson 22 (wider) or 23.
**Puzzle:** `x -> x * x` in the feed-forward part of the small GPT; one of two versions returns `g * x`. Both losses fall, opcheck says SUCCESS four times for both. Answer: gradcheck finds it; opcheck compares the wrong rule with itself.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | When you need one | squaring three ways: composed, NumPy refused, detached | table of the three reasons |
| 2 | A Function | 3 and 5, loss 10 x 9 + 4 x 25; back 60 and 40 | forward and back boxes with every number |
| 3 | gradcheck | 6 against 3; the half slopes in the GPT; the same mistake in the norm | parabola with two lines; dots of 16 trainings |
| 4 | Registering | `shop::square`, its schema, four slots, the rule | the row of slots before and after the rule |
| 5 | The fake kernel | shapes through the feed-forward part; the error without one | two columns of shapes, one stops |
| 6 | opcheck | a hidden write: 7.3891 for 2.7183; seven versions | table of who finds what |
| 7 | A kernel in C++ | bare: right loss, 16 of 52 without a slope | the listing, explained sign by sign beside it |
| 8 | Filling the row | nothing, kernel, fake kernel, rule: 4, 4, 1, 1 pieces and 16, 16, 16, 0 without a slope; why 4 | stepper: slots, pieces, lost slopes; the same as a table |

**Traps to defuse:** opcheck does not see a wrong slope (the old page said so in four places); a falling loss proves nothing; half a slope is hardly visible under AdamW in one place and costly in another, and the slopes of one batch do not predict which (a push on the size is left over and does its harm in the first 50 steps, `arms.py`, `early.py`; how is open); a mode sees the operators inside a Python function but not the function; a `custom_op` without a rule raises, a C++ operator without one only warns, a direct call says nothing; a model that compiles is not a model that learns; with the real compiler missing slopes can be all zero, not None, and the cache on disk keeps the old way back.
**Left to others:** fast kernels and kernels for the card (CUDA course), breaks (17), the compiler (16), subclasses and modes (22: A5 and A6 of the Advanced tab moved there), export (23), the chooser (25).
