# Lesson 20, DTensor: plan (2026-12-24)

**Question:** can several cards share the multiplication of one layer, and who moves what? **Slogan:** "Say where it lives; PyTorch moves it."
**Before:** lesson 19 (parts, all-gather, reduce-scatter, mesh). WIDER: can be skipped on a first reading. Closes Part 4. **Next:** lesson 21, Your own operator.
**Puzzle:** one Linear, cut by rows in one run and by columns in the other. Both right; one needs a message in the forward pass. Which, and why?
**One example everywhere:** weight [[1, 2, 3, 4], [3, 1, 2, -3]], x [2, 1, -1, 3], results [13, -4]; parts of the sum [4, 7] and [9, -11].

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | Two ways to cut a matmul | the example by hand | stepper A: whole, by results, by inputs, added |
| 2 | Shard, Replicate, Partial | the same tensors, named | three rows, two ranks |
| 3 | DTensor | make.py: made, looked at, put together | what each rank knows, what it holds |
| 4 | The operation decides | ops.py: 0, 0, 0, 1, 1 messages; 7 and -11 | stepper B: relu on parts of a sum |
| 5 | redistribute | move.py; a table of changes on (8, 64, 256) | the four changes as pictures |
| 6 | The way back | slopes 1 and 2 of the results; 7, 4, 7, -2 with both cuts; table: whole or slices before and after | stepper D: the slopes of the inputs |
| 7 | Two layers cut to fit | the small GPT's MLP, the good order and its reverse (the other two closed) | stepper C: one pass through the MLP |
| 8 | What FSDP2 has to do with it | fsdp_parts.py; both on a 2 by 2 mesh | stepper E: the square of ranks, then a quarter of the weight each |

**Traps to defuse:** a Partial has the full shape and looks like a result, `.item()` on it is silently wrong; `from_local` believes what it is told; ranks that share a layer read the SAME batch, unlike DDP; ColwiseParallel is Shard(0) of `.weight`; "one message per cut" holds only where slices may stay slices; the cheapest change is the cheapest of those considered; whole copies stay equal only from equal starts; making a DTensor sends rank 0's numbers.
**Not here:** tensor, pipeline and context parallelism as ideas and their cost (Model parallelism), finding a hang (18), FSDP2 (19), how a tensor subclass is built (22).
**Advanced:** from lesson 18's page: A5 to A8 and A10, and the Mesh explorer. **Part 4 closes** with a table and one combined problem (mend.py: three mistakes, one from each lesson).
