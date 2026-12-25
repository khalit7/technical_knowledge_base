# Plan of lesson 16: torch.compile: what does it turn Python into?

**Slogan:** Read once, guard it, run it fused.
**Puzzle:** one line, `model = torch.compile(model)`; the first step takes seconds, the losses stay the same. What did the first call do, and is it worth it?
**World:** `line(x)` (times 3, plus 1, by 2) on x = [1, 2, 3, 4], followed through sections 1 to 4; the small GPT for the puzzle, the way back and break-even.

| | core idea | example | visual |
|---|---|---|---|
| 1 | Eager | three lines, 12 reads and 12 writes by hand | static: four rows of numbers |
| 2 | The compiled graph | our own backend prints the list; fake tensors; a print, a counter, self.k += 1 | stepper: Python left, list right |
| 3 | Guards | six calls of `scale`, four readings; fixed and open size; the short last batch on the card | stepper: versions against what fails |
| 4 | Fusion | one loop, 4 and 4; the generated C++ | stepper: eager loop by loop, fused number by number |
| 5 | The compiled way back | autograd's record of `line`, three nodes or one; kernels on the card | static: eager and compiled record side by side |
| 6 | Break-even | who saves what (eager, list only, compiled), then first call / time saved in each step | static: two lines that meet |
| 7 | Wrapped or in place | names in the state_dict; modes; losses kept under reduce-overhead | tables and programs |

**Counted here:** operations on the small GPT's compiled graph (59 function calls + 42 method calls = one graph of 101), kernels on the card. Never the number of guards.
**Not here:** graph breaks, recompiles, dynamic shapes, regional compilation, caches, debugging (17); export and AOTInductor (23); how a Triton kernel becomes machine code (CUDA course).
**Advanced:** the whole former Reading, A1 to A14, with corrections for 2.16.0; the units for 17 and 23 are held there until those lessons take them.
