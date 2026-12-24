# Lesson 22, Tensor subclasses and modes: plan (2026-12-24)

**Question:** how can a tensor behave differently while the model's code stays as it is? **Slogan:** "Catch the call before the kernel."
**Before:** lesson 21 (Your own operator); uses lessons 3 and 9. **Next:** lesson 23, Shipping a model. A wider lesson, said at the top.
**Puzzle:** a weight in int8, 8 bytes instead of 32, stops `nn.Linear`: "Float and Char". Answer: a class that looks like float32 outside and answers `t` and `addmm`.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | Two doors | one F.linear and its backward under both modes | stepper: stops on the left, what each door saw on the right |
| 2 | Eight bits and a scale | 0.624, -1.27, 0.307, 0.052 by hand; the product with whole numbers | ruler with marks one scale apart |
| 3 | Wrapper subclass | the empty shell, its keys, first caught call | shell with two tables inside |
| 4 | Four operators | built in the order of its errors; the small layer; the small GPT | where the scale stands; stepper with every number; bytes as bars |
| 5 | Refuse loudly | quiet fallback under SGD: loss falls, weight stands still | where the write went |
| 6 | Mode | mode and tensor together; what is asleep in each | which call is caught by whom |
| 7 | Counting FLOPs | 8, then 1,616,248,832 = 3,156,736 x 512; own operator: 0 | bars by operator; three counts |
| 8 | In PyTorch | table; FakeTensor run on a 40 GB layer | table |

**Traps to defuse:** `.nbytes` of the shell describes the outside; no speed is gained; "four operators" holds while autograd is awake, `inference_mode` sends `linear` whole; a tensor's method is not asleep as a mode is; `nn.Parameter` is a subclass of `torch.Tensor` and still uses neither door; torchao's weight is not built exactly like ours (upper door, other scale, zero point); our counter counts multiplications, PyTorch's multiplications and additions.
**Changed from the brief:** the recorder in twelve lines is the counter of section 7, because lesson 9 already has a recorder; the class has a fifth answer, `linear`, for `inference_mode`.
**Not here:** own operators and their checks (21), times of modes (Advanced), kernels that read int8 (23 and the quantisation page).
