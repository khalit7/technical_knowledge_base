# Lesson 10, Inside autograd: the plan (2026-12-24)

**Question**: what does backward walk through? **World**: the three-character table; one place of it ('e' now, 'h' next) for the record; f07 for the puzzle. **Slogan**: Forward writes the list; backward reads it in reverse.

**Opening**: two in-place lines stand side by side. `total += 1e-9` is harmless, `part /= total` stops backward with "modified by an inplace operation". How can PyTorch know that somebody touched a number, and why does it only sometimes care?

| # | Core idea | The worked instance | Figure |
|---|---|---|---|
| 1 | The node | `grad_fn` and `next_functions` of the one-place example, printed; `part` is used twice | the record, node by node |
| 2 | Saved tensors | 1,000 numbers: +, ×, ln, exp keep 0, 8,000, 4,000, 4,000 bytes; the reason from a small move; kept = the same memory, not a copy | the same record with what each node keeps |
| 3 | The order of the way back | waiting counts by hand; −0.1667 + 0.1 = −0.0667 at exp | stepper a |
| 4 | The version counter | the puzzle line by line; which write is noticed (six operations); who shares the counter; the `.data` trap (−0.25, −0.125, −0.25 belong to the program without the division) | stepper b |
| 5 | The second backward | two losses with a shared part (right); a model with a memory (wrong: 7, 10, 13 ... 28 nodes) | nodes per step |
| 6 | A rule of your own | OwnExp with save_for_backward, gradcheck True; RoundPass, gradcheck says no, and is right | the staircase and the line |
| 7 | Hooks and anomaly mode | the first nan of −Σ p ln p at p = 0 | none (output) |

**Then**: in a real training script (two losses and one update between them; ReLU(inplace=True)); one problem for lessons 8, 9 and 10 (the look back at Part 2 is in lesson 11); summary; interview.

**Kept short on purpose**: checkpointing (one clause; lesson 13), operators with a kernel (lesson 21), no_grad (lesson 3).

**Promises paid**: lesson 3: the record itself, the second backward and retain_graph, a rule of your own checked with gradcheck. Lesson 4: hooks on slopes. Math, matrix calculus: engine order, version counters, retain_graph, hooks.

**Advanced**: the old section A3 of lesson 8's page, whole, with the CPU records made again on 2.16.0: one block's record (3D), the engine explorer, the 14-case version lab, a GELU of one's own, grad modes, saved-tensor hooks and checkpointing, the order of hooks, create_graph, anomaly mode, the C++.

**Words**: node, keep / saved tensor, waiting count (the engine's "dependencies"), ready, counter (version), hook. "Slope" for one number of the gradient. "The record" is the autograd graph.
