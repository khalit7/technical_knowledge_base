# Lesson 9, The dispatcher: plan (2026-12-24)

**Question:** how does one line, `a + b`, find the code that adds? **Slogan:** "One name, many kernels, one table for each operator."
**Before:** lessons 3 and 8. **Next:** lesson 10, Inside autograd.
**Puzzle:** `torch.softmax` of the same three numbers as float32, as int64 and as a sparse tensor: one result, two errors of the same kind. For int64 a kernel was found and refused; for the sparse tensor the slot of `aten::_softmax` is empty.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | Kernel | 19 kernels behind `aten::add.Tensor` | one name, three kernels |
| 2 | Dispatch key | keys of five tensors; int64 and the mark are not among them | keys as labels, four tensors |
| 3 | Dispatch table | 3 operators by 4 keys, three look-ups | the row of `_softmax`, two look-ups |
| 4 | Redispatch | a + b and w + b, six steps; fallthrough is not empty; inference_mode by switch and by tensor; the stops of a failing call | stepper, both calls side by side |
| 5 | Composite operator | linear, cross_entropy taken apart with a mode; the key Python and one rule about what is asleep; one softmax followed through both tables, then under inference_mode | what you call, what runs; stepper, two tables |
| 6 | Empty slots, stand-ins | five sources in order, each with the keys it is meant for; 3,129 operators counted at 3 keys | three stacked bars |
| 7 | The two errors | the recorded stops of both calls, both repairs, a third message | where each call ends |
| 8 | Watching every call | small GPT: 137 = 89 + 45 + 3, 290 backward (a mode adds 5 `detach` to each: 142, 295); float64 found | bars by operator |

**Traps to defuse:** `AutogradCPU` does not mean "wants slopes"; `requires_grad` and `no_grad` do not change the route; the number type is not a key; a filled slot does not promise that the call works; the list in the long message is not a list of usable devices; what a mode sees depends on the grad switch.
**Not here:** own operators (21), modes that change behaviour (22), what the note holds (10), autocast (14), times (11).
**Changed from the brief:** the "wants slopes" key does not exist (run); the second error is softmax on a sparse tensor, so both come from one line; the call followed is an addition, as lesson 8 promised; `TORCH_SHOW_DISPATCH_TRACE` prints nothing in the release build, so the stops come from the C++ stack trace of a failing call.
**Terms, in order:** see `terms.json`.
