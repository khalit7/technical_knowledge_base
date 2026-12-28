# Lesson 12: Sums and softmax
Question: how do a million threads make one number? Slogan: "Halve it until one is left." Needs lessons 0 to 9. Opens part 3.

Opening: softmax straight from its formula, one thread per row, 2,097,152 rows of 64, one score of 100: a nan, and four times the time of torch.softmax.

| # | Core idea (heading) | Worked on | Wrong idea or check |
|---|---|---|---|
| 1 | Halving | 2 5 11 4 1 9 8 17: 57 in 3 rounds | "one place for everybody" is a queue |
| 2 | Shuffle | lane 5: 9, 14, 35, 57; five rounds in a warp | parts of a warp in an if |
| 3 | Three stages | thread 37; 134 million losses, thread blocks 524,288 down to 128 | the better part hides behind the queue |
| 4 | A row for each warp | 32 pieces or 4 | "one thread per row needs no talk, so it is best" |
| 5 | Softmax: largest, sum, divide | exp = 3, 8, 4, 5; minus the largest: 0.375, 1, 0.5, 0.625 | inf / inf; 0 / 0 at the other end |
| 6 | LayerNorm: mean, then spread | 2 4 10 20: mean 9, root 7 | mean of squares minus square of the mean |
| 7 | Right? | seven special rows against PyTorch | all -inf is nan by definition |
| 8 | How fast? | four changes, one at a time; PyTorch; Thrust and CUB | fewer reads did not save time |

Plan questions: why halving beats one place (1), which assignment reads neighbours (4), why subtract the largest (5), two loops or one (6), what helped (8), when to take the library (8).
To Advanced: the whole old Reading tab. Terms: `terms.json`.
