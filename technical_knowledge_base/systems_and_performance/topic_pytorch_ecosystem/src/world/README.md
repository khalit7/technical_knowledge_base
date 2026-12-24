# The running world of the PyTorch course

Every lesson author reads this first. The plan is [../course.md](../course.md). This folder holds the texts, the training script in seven stages, the failures, the canonical numbers and the shared drawings. Quote numbers from `numbers.json`, never from memory or from an old page.

## The story
**One training script learns to guess the next character of Alice in Wonderland.** It starts as a table of scores that fits on paper (3 characters, 9 numbers), becomes the same table for a real page (43 characters, 1,849 numbers), then a small GPT (3,186,944 numbers), and ends on two GPUs. The task never changes; each lesson opens one more line of the script, and most lessons open with that script going wrong.

## The texts
| Text | Where | Characters | Different ones | Used by |
|---|---|---|---|---|
| by hand | `by_hand.py`: `seehesees` ("see he sees", without the spaces) | 9, so 8 pairs | 3: e, h, s = 0, 1, 2 | every lesson |
| the first page | `../model/data.txt`, unchanged; `ptw.first_page()` | 1,329 | 43 | stages 0 to 3, the small GPT |
| the book | `book.txt`; `ptw.book()` gives (training, validation) | 143,064 = 128,757 + 14,307 (the last tenth) | 65 | stages 4 and 5, `stage6_gpt.py book` |

The book: Project Gutenberg eBook 11, https://www.gutenberg.org/cache/epub/11/pg11.txt, fetched 2026-12-24, sha256 `01b38ea4c710a84bc18d0bd41271a5a1a92b94e97b2812f4dece97d4a694725e`. Its licence line: "This eBook is for the use of anyone anywhere in the United States and most other parts of the world at no cost and with almost no restrictions whatsoever." Lewis Carroll, 1865, public domain. `make_book.py` keeps the story only (no licence text, no contents page, no "THE END"), writes curly quotes and long dashes in plain characters, drops the marks for italics, and puts each paragraph on one line. Result: sha256 `5d8ff993facb0fbf3e7fb546fc0fc4c8db6563ded8e135208db7624f634e3260`. **Its first 1,329 characters are exactly `data.txt`.** The original stays outside the repository, `~/kb_data/pytorch/world/download/`.

**Why the book is needed**: after 300 steps on the first page the small GPT has a loss of 0.5904 on that page and 3.5511 on later pages of the book (290 windows of the next 40,000 characters, those whose characters all occur on the first page), hardly better than knowing nothing (ln 43 = 3.7612). It learned the page by heart.

## By hand: the whole example
Everything is exact; `by_hand.py` works it out with fractions, `check_world.py` again with NumPy, by moving each score a little, and with autograd.

- Windows of 4 characters: x = `seeh`, `esee` = [[2, 0, 0, 1], [0, 2, 0, 0]]; y, one place later, = `eehe`, `sees` = [[0, 0, 1, 0], [2, 0, 0, 2]]. Batch 2, time 4, vocabulary 3: scores have shape (2, 4, 3).
- The table (row: the character now; column: the next one), written as exp(score) so that softmax gives plain fractions:

| row | exp(score) | score | probability | pairs in the text | slope of the mean loss | new score, step size 4 | new probability |
|---|---|---|---|---|---|---|---|
| e | 1, 6, 3 | 0, 1.7918, 1.0986 | 1/10, 3/5, 3/10 | 2, 1, 2 | -3/16, 1/4, -1/16 | 0.75, 0.7918, 1.3486 | 0.2589, 0.2700, 0.4711 |
| h | 2, 1, 2 | 0.6931, 0, 0.6931 | 2/5, 1/5, 2/5 | 1, 0, 0 | -3/40, 1/40, 1/20 | 0.9931, -0.1, 0.4931 | 0.5150, 0.1726, 0.3124 |
| s | 3, 4, 1 | 1.0986, 1.3863, 0 | 3/8, 1/2, 1/8 | 2, 0, 0 | -5/32, 1/8, 1/32 | 1.7236, 0.8863, -0.125 | 0.6288, 0.2722, 0.0990 |

- Probability of the character that came, for the 8 positions: 3/8, 1/10, 3/5, 2/5, 3/10, 3/8, 1/10, 3/10. Losses: 0.9808, 2.3026, 0.5108, 0.9163, 1.2040, 0.9808, 2.3026, 1.2040. **Mean 1.3002**, worse than knowing nothing (ln 3 = 1.0986). **After one step 0.8886.**
- One slope on paper, row e: the row is used 5 times; (5 x probability - pairs) / 8 = (5 x 1/10 - 2) / 8 = -3/16. Every row of slopes sums to 0. backward twice without clearing: -3/8, 1/2, -1/8.
- One position alone, 'e' then 'h' (for `PTW.graph`): score 1.7918, exp 6 of 10, share 0.6, loss 0.5108; slopes back: share -1.6667, exp -0.0667, score -0.4 (= 0.6 - 1). This is the slope of one position's loss; the table's 1/4 is the mean over all 8.
- Two ranks, one window each: slopes of row e are -1/5, 1/20, 3/20 on rank 0 and -7/40, 9/20, -11/40 on rank 1; their mean is the row above.
- Bytes: `grid` = [[10, 20, 30], [40, 50, 60]], float32, 24 bytes. Strides (3, 1) in elements, (12, 4) in bytes. Transposed: shape (3, 2), strides (1, 3), same bytes, read 10, 40, 20, 50, 30, 60. Element [1, 2] is 60: place 1 x 3 + 2 = 5, byte 20. The bytes of 10.0 are `00 00 20 41` (low byte first).
- Broadcast: 1 to 8 as (8,) minus 1 to 8 as (8, 1) is (8, 8); the mean of the squares is 10.5, right is 0.

The nine slopes, the five probabilities in use and the three sizes all differ. What repeats must repeat: equal pairs have equal losses. Do not put these side by side: ln 3 = 1.0986 as the loss of knowing nothing and as a score in rows e and s; vocabulary 3 and the 3 columns of `grid`; the 24 scores of the batch and the 24 bytes of `grid`; row h's 2/5 twice.

**PyTorch gives strides in elements, NumPy in bytes** (checked): say it wherever both appear.

## The seven stages
`stages/`, each file runnable, its first line says what it adds. Losses are means per character. Batch 8, windows of 64.

| File | Adds | Text | Loss |
|---|---|---|---|
| `stage0_numpy.py` | the table, slopes by hand, NumPy only; the step is `table -= 10 * slope` | first page | step 0: 3.7612 (= ln 43), step 1: 3.6592, step 100: 2.4028, step 299: 2.1250 |
| `stage1_tensors.py` | tensors | first page | the same |
| `stage2_autograd.py` | `backward()` | first page | the same |
| `stage3_module.py` | `nn.Module`, `TableModel` | first page | the same |
| `stage4_loop.py` | AdamW (0.03), validation, saving, exact resume | book, 4,225 parameters | step 0: 4.1744 (= ln 65), step 999: 2.3784; validation 2.3565 after 1,000 steps |
| `stage5_loader.py` | `Dataset`, `DataLoader`, 2 workers | book | the same as stage 4 (to the last bit when `use_deterministic_algorithms(True)` is on, `check_world.py`) |
| `stage6_gpt.py` | the small GPT of `../model` | first page | 3.8014, 3.1879, 2.0393, 0.5463 (steps 0, 1, 100, 299), 3,186,944 parameters, 12,747,776 bytes |
| `stage6_gpt.py book` | the same with 65 characters | book, 3,192,576 parameters | validation 4.2122 before, 2.1824 after 300 steps, 1.8765 after 600 |

- NumPy by hand against PyTorch over 300 steps, largest difference of a slope: **1.3e-16 in float64, 5.1e-08 in float32** (the largest slope is 0.0395).
- A table can also be filled without training, by counting pairs. On the first page that gives 2.0862, the lowest loss any table can have on that text. On the book (counted on the training text, one added to every count): 2.3629 on the training and 2.3606 on the validation text. Stage 4's 2.3565 is a little lower: the counted table is a yardstick there, not a floor. The GPT, which sees more than one character, goes far below: 1.8765.
- The GPT's numbers on this computer agree with `../model/README.md` (Apple M1, torch 2.14.1): 3.8014, and 0.546 after 300 steps.
- The vocabulary of the book is 65 and the window 64: do not let a reader confuse them. In lesson 1 to 3 use 8, 64, 43.

## Failures
`failures/`, one script each. What each printed on 2.16.0+cu132 is in `failures/outputs.json` (`run_all.py`) and in `numbers.json`; the longest messages are only quoted there.

| Script | Lesson | What it prints |
|---|---|---|
| `f01_broadcast.py` | 2 | 10.5 instead of 0, no error. `F.mse_loss` warns: "Using a target size (torch.Size([8, 1])) that is different to the input size (torch.Size([8])). This will likely lead to incorrect results due to broadcasting. Please ensure they have the same size." |
| `f02_slopes_add_up.py` | 3 | loss at step 299: 4.1377, with clearing 2.1250. Steps 0 and 1 are still equal |
| `f03_plain_list.py` | 4 | the optimiser sees 2,795 of 4,907 parameters; layer 0 changes by 0.0000; the loss falls all the same, to 2.3205 (`ModuleList`: 2.0995). With only the list: "ValueError: optimizer got an empty parameter list" |
| `f04_resume.py` | 5 | everything saved: equal to the last bit. No optimiser: step 501 is 2.3272, not 2.3283. No random state: step 500 is 2.3109, not 2.3098, because the batches of steps 0 to 499 come again |
| `f05_view_after_transpose.py` | 8 | "RuntimeError: view size is not compatible with input tensor's size and stride (at least one dimension spans across two contiguous subspaces). Use .reshape(...) instead." |
| `f06_two_tensors_change.py` | 8 | `row = table[0]; row[1] = 0` changes the table; `table[[0]]` is a copy |
| `f07_inplace.py` | 10 | "RuntimeError: one of the variables needed for gradient computation has been modified by an inplace operation: [torch.FloatTensor [3, 3]], which is output 0 of Exp, is at version 1; expected version 0 instead. Hint: ..." |
| `f08_not_implemented.py` | 9 | two different causes. `NotImplementedError: "softmax_lastdim_kernel_impl" not implemented for 'Long'`: **the dispatcher did find the CPU kernel**, and the kernel itself refuses the dtype. "Could not run 'aten::sigmoid_' with arguments from the 'SparseCPU' backend.": the dispatcher found no kernel |
| `f09_timer_gpu.py` | 11 | a matmul "takes" 0.012 ms; with waiting 16.4 ms (GPU, see Run it) |
| `f10_fp16_slopes.py` | 14 | slopes that became zero: 676 of 1,806 in float16, 98 with the loss x 1024, 0 in bfloat16 |
| `f11_graph_break.py` | 17 | 1 graph without the print, 2 with it. Reason: "Unsupported Tensor.item() call with capture_scalar_outputs=False" |
| `f12_recompile.py` | 17 | a changing Python float: 2 compilations in 4 calls, not 4 (the second graph has it as an input, seen in its placeholders); a changing loop count: 8 in 12 calls, then "torch._dynamo hit config.recompile_limit (8)" |
| `ranks/two_ranks.py` | 18 | DDP on two ranks against one process, 300 steps, largest difference of a slope: 7.3e-17 in float64, 4.1e-08 in float32; the two copies are equal to the last bit |
| `ranks/hang.py` | 18 | rank 1 skips call 1; its call 2 answers rank 0's call 1 (**the sum is 31, wrong, no error**); then rank 0 waits: "RuntimeError: [unbound_buffer.cc:78] Timed out waiting 5000ms for recv operation to complete". The order of the two ranks' lines changes from run to run |

## Names
| Name | What, and what not to write |
|---|---|
| `e`, `h`, `s` | the three characters, always in quotes in the text ('e'). They are not variables |
| B, T, V | batch, time (characters in a window), vocabulary: sizes, in capitals. **C is the width of the model** in `../model/model.py` (256): never the number of characters |
| `x`, `y` | the characters now, the characters that come next |
| `table` | the scores to learn. Never "matrix W" |
| `scores` | rows looked up in the table, before softmax |
| `slope` | the array of slopes that stages 0 and 1 work out; PyTorch's name is `.grad` |
| `grid` | the (2, 3) tensor for bytes and strides |
| `guess`, `truth` | the two lists of the broadcast failure |
| `gen`, `opt` | the random generator, the optimiser |
| TableModel, the small GPT | the two models. The old pages say "tiny GPT" |

## Terms: one word, one meaning
| The course uses | Meaning | Mentioned once, then not used |
|---|---|---|
| tensor | a grid of numbers of one type, with any number of dimensions | array (NumPy's word), matrix only for two dimensions in matmul |
| element | one number of a tensor | entry, item (`.item()` is a method) |
| shape | the sizes of all dimensions, (2, 4, 3) | size (`.size()`) |
| dimension | one position in the shape, counted from 0; `dim=-1` is the last. **Not** the length of a vector: that is the *width* ("width 256") | axis; "256-dimensional" |
| number of dimensions | how many there are (`.ndim`) | rank of a tensor |
| dtype | the type of the elements; decides bytes per element | precision (lesson 14) |
| device | where the bytes are: `cpu`, `cuda:0` | |
| storage | the one row of bytes behind a tensor | buffer (for memory), data |
| stride | how many **elements** to go on in storage for one step in a dimension | NumPy's strides are bytes |
| view | a tensor that shares the storage of another | alias, slice (a slice is one way to get a view) |
| copy | a tensor with its own storage | clone (`.clone()`) |
| contiguous | read row by row, the elements lie one after another | |
| parameter | a tensor that is learned | weight (the everyday word: once in lesson 4) |
| buffer | a tensor that belongs to a module and is not learned | |
| slope | how much the loss rises when one number rises by 1, for very small changes | gradient, derivative: say at the definition that `.grad` and papers call it the gradient |
| score | the number before softmax | logit |
| loss | minus ln of the probability given to the character that came, mean over positions | cross-entropy (once, with `F.cross_entropy`) |
| step | one round of the loop: batch, forward, backward, update | iteration |
| step size | what a slope is multiplied by | learning rate (`lr`) |
| window | 64 characters in a row (4 by hand) | sequence, context |
| batch | the windows of one step | mini-batch |
| operator | one named operation, `aten::softmax` | op |
| kernel | the code of an operator for one backend (CPU, CUDA, SparseCPU ...), from lesson 9. The dispatcher picks it by backend; **the dtype is picked inside the kernel** | say "GPU kernel" for a program on the card |
| autograd graph, compiled graph | the list that forward writes for backward; what torch.compile hands to its compiler | never "the graph" alone from lesson 16 on |
| process | one running Python | worker only in lesson 6 (the DataLoader's) |
| rank | **the number of a process in a run on several**, from 0 | rank of a tensor, rank of a matrix |
| call | one collective operation that all ranks make together | collective (once, lesson 18) |

## Lesson by lesson
| Lesson | Use | What the world does not show |
|---|---|---|
| 0 | the by-hand table, stage 0 beside stages 1 and 2, `courseMap` | |
| 1 | x of shape (2, 4), dtype and bytes, `f08` as a first error | |
| 2 | `table[x]`, `f01`, `PTW.broadcast` with its three steps | matmul: the table model has none; take `attn` or `fc` of the small GPT |
| 3 | slopes by hand, `f02`, `PTW.graph` | |
| 4 | stage 3, `f03` | a buffer: `mask` in `../model/model.py` with `attn="manual"` |
| 5 | stage 4, `f04`, and the finding below | |
| 6 | stage 5 | a queue that runs empty: these windows are too cheap, make `__getitem__` slow on purpose and say so |
| 7 | stage 6, both texts; 0.59 against 3.55 | the reference model |
| 8 | `grid`, `f05`, `f06`, `PTW.bytes`; the real cases below | |
| 9 | `f08`, `ptw.count_ops` (small GPT: 142 operator calls in forward, 295 in backward; a whole step depends on what AdamW does in it: the first step also creates its memory, so count and say which step) | |
| 10 | `f07` | |
| 11 | `f09`, `PTW.lanes`, `gpu/` | out of memory with memory free |
| 12, 13 | the small GPT; `PTW.memory`; the memory of one step from `gpu/gpt_on_card.py` | a model that does not fit |
| 14 | `f10` | a real run lost to zero slopes: this one counts slopes only, on a table with large random scores, one window of 1,024 characters |
| 16, 17 | `f11`, `f12` with a backend that only counts graphs, so no compiler runs | speed |
| 18 | `ranks/`, the per-window slopes by hand | NCCL: gloo's messages differ |
| 19 to 25 | the small GPT, larger through `GPTConfig` | |

## Found out while building it
1. **Four CPU threads make a run not repeatable.** `table[x]` sends its slopes back through `index_put` (seen with `ptw.count_ops`), which adds them in any order: the same run twice differs after a few dozen steps (the table by up to about 5e-07). `torch.use_deterministic_algorithms(True)` or one thread makes it equal to the last bit; `F.embedding` was equal in 50 of 50 tries without it. PyTorch documents it (`torch.use_deterministic_algorithms`, "index_put with accumulate=True when called on a CPU"). An exact resume needs this line, not only the saved states. The printed 4 decimals did not move in 5 runs of stages 1, 2, 3, 5 and `f02`, `f03`, `f10` without it; only stage 4's own run, `f04` and the two checks set it, so say "to the last bit" only for those.
2. **`view` fails on ordinary slices**, not only after transpose: `y[:, 1:].view(-1)` and `y[rank::2].view(-1)` both raise the error of `f05`, and `model.py` calls `targets.view(-1)`. Cut whole windows, or add `.contiguous()`.
3. NumPy starts in float64, PyTorch in float32: the printed losses agree to 4 decimals, the slopes to about 5e-08.
4. With the same generator, `RandomSampler` draws the same places as stage 4's `torch.randint`, so stage 5 repeats stage 4 exactly. Seen on 2.16.0; not promised by the documentation.
5. **"not implemented for 'Long'" is not the dispatcher's error.** The C++ trace of `f08` (`TORCH_SHOW_CPP_STACKTRACES=1`) ends in SoftMaxKernel.cpp, below `wrapper_CPU__softmax`: the table was read, the CPU kernel ran, and its own look at the dtype failed. Lesson 9's plan ("followed to its cause") must end there. A missing kernel says "Could not run ... with arguments from the ... backend".
6. `fullgraph=True` names another cause than the ordinary run in `f11`: the `print` instead of the `.item()`. The message links to a page per cause.
7. The default timeout is 30 minutes, 10 for NCCL (`torch.distributed.constants`): a hang looks like nothing at all for that long.
8. A resumed run that forgets the random state can end with a *better* validation loss by luck (2.3532 against 2.3565): judge a resume by equality, not by the loss.

## Run it
`PY=~/kb_data/pytorch/venv/bin/python`; from this folder, `export PYTHONPATH=$PWD:$PWD/stages OMP_NUM_THREADS=4`.

| Command | Time (rough) |
|---|---|
| `$PY stages/stage0_numpy.py` ... `stage5_loader.py` | 1 to 5 s each |
| `$PY stages/stage6_gpt.py`, with `book` | 30 s, 70 s |
| `$PY failures/f01_broadcast.py` ...; all of them: `$PY failures/run_all.py` | 2 to 5 s each; 1 min |
| `PY=$PY sh ranks/run.sh ranks/two_ranks.py`, `ranks/hang.py` | 8 s, 13 s |
| `$PY measure.py`; `$PY build_numbers.py`; `$PY build_demo.py` | 2 min; 1 s; 1 s |
| `$PY check_world.py` | 5 s |
| `node check_draw.mjs [folder for screenshots]` | 30 s |
| **GPU: `PY=$PY sh gpu/run.sh pt-<your name>`**, then `$PY build_numbers.py` | under 1 min |

**On the GPU.** `gpu/run.sh` takes the lock "bench", runs `f09_timer_gpu.py` and `gpt_on_card.py` (losses beside the CPU's, memory of one step by kind) and gives the lock back. In your own script call `device = ptw.use_card()` **before the first CUDA call**: it refuses when this course does not hold the lock or when another process is on card 0. Run on 2026-12-24 on one RTX 5090, nobody else on it (`runs/gpu_timer.txt`, `runs/gpu_gpt.json`, `gpu` in `numbers.json`):

| What | Without waiting | With waiting |
|---|---|---|
| one matmul, 8192 x 8192, float32 (median of 10, rough) | 0.012 ms | 16.4 ms |
| one training step, batch 64, width 512 (median of 20, rough) | 2.49 ms | 7.86 ms |

The small GPT on the card has the CPU's losses to 4 decimals (3.8014, 3.1879, 2.0393, 1.3904, 0.5463). Its memory in MiB: parameters 12.16; after forward 45.4; after backward 24.32 (parameters and slopes: what backward needed is gone); between steps 36.48 (parameters and the optimiser's two numbers for each); highest point of one step 104.18; held by PyTorch 136. The other card was busy during the run.

**`ptw.py`**: `first_page()`, `book()`, `stage(name)`, `count_params(model)`, `count_bytes(tensors)` (shared storage once), `count_ops(fn)` (result, counts by operator, backward included), `time_ms(fn, device, repeats, waiting=True)` (median; `waiting=False` is the wrong timer of lesson 11), `use_card()`, `strangers()`, `scrub(text)` (error text without folders). `import ptw` also makes `stages/` and `../model` importable.

## The drawings
In the page's `src/build.sh`, with `WD` this folder (the root: `WD=world`, a lesson: `WD=../../src/world`):
```bash
echo '<script>'; cat "$WD/world_draw.js"; echo '</script>'
```
Then `PTW.draw(el, 'grid', {data: [[2, 0, 0, 1], [0, 2, 0, 0]], title: 'x, shape (2, 4)'})`. The options stand above each function; `demo.html` (not published) shows each one, its calls are in `build_demo.py`.

| Drawing | What |
|---|---|
| `strip`, `courseMap`, `place(lesson)` | as `DBW`: the databases root's `make_static.mjs` works with `PTW`; **5 + 1 cards**, lesson 25 alone in "Read last" |
| `grid` | a tensor with row and column names and marked cells; three levels become one grid per window; the middle of a wide one is left out |
| `bytes` | the storage as one row of bytes; the circles say in which order a shape and its strides read it |
| `broadcast` | a row against a column; `upTo: 0, 1, 2` for a stepper |
| `graph` | operations with values; `back: true` adds slopes and the way back. Boxes keep room for the slope in both states |
| `lanes` | Python and GPU, or one lane per rank; waiting is striped, a label that does not fit becomes a letter |
| `memory` | bars by kind: parameters, slopes, optimiser, kept for backward, other (always these colours) |

Titles, questions and slogans live once, in `PTW.COURSE`; `check_draw.mjs` compares them with course.md. The question and the "After it you can" line of each part were written here, course.md has none. `ptw-` would clash with the class `pt` that `make_static.mjs` looks for, so the classes start with `pyw-`.
