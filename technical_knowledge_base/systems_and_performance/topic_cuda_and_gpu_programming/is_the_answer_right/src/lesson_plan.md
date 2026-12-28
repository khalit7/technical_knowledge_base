# Lesson 5: Is the answer right?

- **Question**: how do you know that a kernel is correct? **Slogan**: "Compare, check the memory, then make it fast." Prerequisite: lesson 4. Closes part 1.
- **Puzzle**: 384 right squares, and the first number of `bias` changed from 0.25 to 36,864; no error; the memory checker says 0 errors. Answer (sections 5 and 9): `i <= n` writes one place past the end, into the next array; `--padding` finds it.

| section | one idea | worked with | visual | tempting wrong idea |
|---|---|---|---|---|
| 1 Reference | one whole program, a test in five steps; NaN in the output first | 1,000 squares; a refused launch that passes | the launch tested twice | "0 wrong, so it is right" |
| 2 Limit | between rounding and the smallest mistake | 100,000,000 and 3 and 3; sum of 1,000 losses; whole numbers as the cure | animation A; live box | one limit for every size |
| 3 Inputs | sizes beside the thread block, special values | three wrong sums at eight sizes; ReLU of NaN; `close_enough` and the 12 pairs that test it | table of 32 runs; the total that stands still | testing at 256 and 512; "larger than the limit" as the test |
| 4 Again | other numbers each time | four threads on paper, one row for each launch; no barrier: 13 of 20 right, then 0 of 20 | two rows of 20 launches | |
| 5 Memory checker | an address against all arrays; padding; PyTorch's pool | the puzzle | animation B | "0 errors" = clean |
| 6 Helpers | racecheck needs no wrong result; initcheck | 256 zeros without a barrier; a copy forgotten | six mistakes, four tests | one tool finds all |
| 7 Looking inside | printf, assert, launch blocking | thread 384; three launches | two rows of time | assert in place of the if |
| 8 Same twice | order of additions; setting; other cards | five operations, 20 runs; GPT three times | one colour per answer | deterministic = correct |
| 9 Routine | compare, memory, speed | the test with NaN behind the end (whole `main` in a box); the lines that change for a sum, tried on seven broken kernels; table symptom, first check | | "it passed, so it is proved" |

- **Then**: part 1 in one minute; the colleague's sum (three mistakes, closed); summary; four interview questions.
- **Handed over by the PyTorch course**: other random numbers on the card, other numbers with another SM count, deterministic operations and their price (section 8, Advanced); one reference for all devices, 16 bits, gradcheck (Advanced; gradcheck is taught in lesson 20).
- **Left to others**: honest timing (6), profilers (10), slopes of an own operator (20), streams (21). The old page profiling_and_correctness keeps its section 5; lesson 6 decides.
