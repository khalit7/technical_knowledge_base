# Lesson 4, nn.Module: plan (2026-12-24)

**Question:** how does PyTorch know which numbers belong to a model? **Slogan:** "If it is not registered, it does not exist."
**Before:** lesson 3, Autograd (slopes, the record, no_grad). **Next:** lesson 5, The training loop.
**Puzzle:** the world's `f03_plain_list.py`: two layers in a Python list. 2,112 of 4,907 numbers never change; loss 2.3205 against 2.0995 with a ModuleList; no error.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | The list of learned tensors | lesson 0's two tables in a list; one forgotten | table |
| 2 | Parameter and Module | TableModel, losses 1.3002 and 0.8886 as by hand | the line, the model, the loop |
| 3 | nn.Embedding and nn.Linear | 1, 2, 3 through a (2, 3) table: 17 and 22; the count 4,907 | Linear by hand |
| 4 | Registration | five ways to store; the rule: three places for notes; our own small Module in a closed block; the puzzle answered | stepper, six steps |
| 5 | .to on a module | tensor and module to float64; the list model fails; optimiser after the move | none |
| 6 | Buffers | mean of the places so far: 2, 6, 1, 11 to 2, 4, 3, 5 | table of means |
| 7 | train() and eval() | dropout on eight ones; four combinations with no_grad | table |
| 8 | state_dict | seven names; reload 2.3834 to 3.1389; a renamed attribute | trained and loaded model |
| 9 | Tied weights | 2,795 to 1,419; slopes -0.0171 and -0.0286 add up | two names, one table |

**Traps to defuse:** nn.Module does not learn; a loss that falls proves nothing; Linear stores (out, in); a layer added after the optimiser; eval is not no_grad; "All keys matched" compares only what is registered; strict=False leaves random numbers.
**Not here:** initialisation, normalisation, dropout as subjects (ML fundamentals); saving and resuming a run (5); the GPT (7); hooks on slopes (10).
