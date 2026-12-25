# Lesson 15, Fast attention: plan (2026-12-24)

**Question:** one function, which kernel runs? **Slogan:** "Same answer, different kernel." **Wider** lesson: a reader in a hurry may skip it.
**Before:** lesson 7 (attention in the small GPT), lesson 13 (what a step keeps), lesson 14 (16-bit numbers). **Next:** lesson 16, torch.compile.
**Puzzle:** the same call on the same numbers, the same rule once as `is_causal=True` and once as a mask tensor: another kernel runs, without a message. The verdict (slower? larger?) follows the measurement.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | The table of shares grows with the square | 2 windows, 8 heads, 4,096 places: 537 MB for each block | bars, 1,024 to 8,192 places |
| 2 | scaled_dot_product_attention: no table | place 1 of lesson 7: 2.03, 4.11, total 6.14, one place at a time; back again from 6.14 | stepper A: one row, a piece at a time |
| 3 | Which kernel ran? | the profiler's operator name; `sdpa_kernel` turns the choice into an error | the names |
| 4 | What the choice depends on | table from our runs: type, mask tensor, dropout, sizes | three doors, one after the other; the layout trap |
| 5 | What the choice costs | the same rule: kernel changed, then mask added | bars of time and memory |
| 6 | A mask without the price | a window filled up at the end: the mask changes nothing at the real places | the rule of a filled-up window |
| 7 | FlexAttention | 16 places, texts of 10 and 6, tiles of 4: 8 empty, 7 mixed, 1 full | stepper B: the tiles |

**Traps to defuse:** "SDPA is one kernel"; "a mask tensor changes only the answer"; "linear memory means linear time"; "padding needs a mask"; `True` in a mask means "may be seen".
**Added after review 1:** why flash takes no mask (its function has no argument for one), the lost shortcut (a row without any rule), one shared 16-bit table, the layout trap, other texts in every window, the old block mask.
**Added after review 2:** the layout rule is about the last dimension only (lesson 7's `transpose(1, 2)` is fine), checkpointing and `sdpa_kernel`, the compiled `create_block_mask`, a `varlen_attn` program, cuDNN for calls with a mask, the shortcut that shows only with enough windows.
**Not here:** how FlashAttention works inside (CUDA, Writing kernels), attention as an idea (lesson 7, architecture lesson 2), what `torch.compile` does (16), packing of training data (Storage and loading).
**Advanced:** order and reasons in PyTorch's words, cuDNN, plug-in versions, varlen, FlexAttention's second function and its limits, the old measurements from an Apple M1 Pro.
