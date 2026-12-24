# Lesson plan: Shipping a model: export and torchao (lesson 23)

**Place.** Part 5, after 22 (Tensor subclasses and modes), prerequisite 16 (torch.compile). Core lesson. Folder `shipping_a_model`.
**Question.** How does a model run without the Python that made it, in fewer bytes, and how do we know that it still gives the same answers?
**Running model.** Lesson 7's small GPT (65 characters, 3,192,576 numbers, 12,770,304 bytes), trained 600 steps on the book, judged on the book's validation text.
**Puzzle.** The compiled package gives the right scores for a batch and, without an error, wrong ones for the same numbers stored column by column: loss 1.92 and 4.63.

| Section | Core idea | Instance | Visual |
|---|---|---|---|
| 1 | Three files: weights, exported program, compiled package | bytes and needs of the small GPT | what is inside each file and what must come from outside |
| 2 | torch.export: one whole recording, or an error | an `if` on the largest id | stepper: Python runs once, the recording grows |
| 3 | Sizes that may change must be named | 8 by 64, then 1 to 64 by 1 to 64 | the square of allowed sizes |
| 4 | The compiled package trusts the layout | 2 by 3 table by hand, then the puzzle | stepper: the walk through the storage, with and without strides |
| 5 | A scale for each group | four numbers in 8 bits, eight in 4 bits | eight numbers before and after, one scale and two |
| 6 | quantize_ and what it leaves out | float32, 8 and 4 bits: bytes, loss, distance | bytes, kept part apart |
| 7 | Fewer bytes are not less time | one layer; a fixed cost and a cost for each row | bars of times |
| 8 | Compare before you ship | the 8-bit package, ten inputs, a note beside the file | the order of the checks |

**Not here.** Number formats and the quality of methods (Quantization and precision for deployment), serving (Fewer bytes: quantization for serving), the compiler's insides (16, 17), an operator of your own (21), subclasses (22).
**Slogan.** Freeze the graph; shrink the numbers; compare the answers.
