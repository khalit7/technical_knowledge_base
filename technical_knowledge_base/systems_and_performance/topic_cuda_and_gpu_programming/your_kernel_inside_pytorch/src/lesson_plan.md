# Lesson plan: lesson 20, Your kernel inside the GPT

Prerequisites: lesson 13 (the joined softmax), PyTorch lesson 21 (Your own operator). Lesson 21 of this course is not a prerequisite: a stream is defined here. Slogan: "Right stream, right shape, right slope." Closes part 4.

**Puzzle.** A right kernel, two failures: PyTorch's own next line is blamed ("invalid resource handle"), and, once that is cured, a few of 200 rounds give the square of the round before. Solved in sections 3 and 4, answered again in the summary.

| Section | One idea | Shown with |
|---|---|---|
| 1 | Four steps from x * x to a started kernel | debugger stack, 4 animated steps, who does what |
| 2 | The bridge: tensor to pointer and size | first.cu (wrong on purpose) in three parts, three tensors it cannot take |
| 3 | One CUDA runtime for both | which version each function asks for, before and after |
| 4 | The right stream | round k in 5 steps, every 17th round, 200 rounds with and without |
| 5 | A template | square for float and double; the refusal of int64 |
| 6 | The way back, and its test in float32 | square's rule on one number first (ctx), then one row by hand, second kernel (listing closed), one call followed from Python to the kernel and back, the rule forgotten, rounding against two mistakes |
| 7 | In the GPT | losses over 300 training steps, times and limits, small attention |
| 8 | torch.compile | fake kernel, times compiled, why the job counts agree, where part of the processor time goes |
| Part 4 | Recap and one combined problem | an operator with three mistakes |

Boundary: a fast attention is lesson 16, Triton 18, what the compiler writes 19, two streams on purpose 21.

Changed from the course plan: the smallest attention kernel stands in for lesson 16's (not written yet), forward only, for writing text. Training uses the softmax.
