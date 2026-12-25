# Lesson 17: When torch.compile does not help. Plan

**Problem.** A compiled model can be exactly as slow as before, and PyTorch may say nothing. **Slogan:** Count the breaks, count the recompiles, then measure in turns.

**Opening puzzle.** The small GPT with two additions in every block: an attention factor that grows (a Python float) and an alarm (`if x.isnan().any(): print(...)`). Compiled, a step is no faster, and two steps at the start take seconds. Which of the two costs more?
The alarm is an `if` with a print, not a plain print as in the brief: nothing appears on the screen, so the reader has no hint, and it is code that people really have.

**Needs** lesson 16 (compiled graph, fake tensors, guards, version, eager). Reused and defined again in a clause: NaN, guards, eager.

| # | Core idea | Worked example | Figure |
|---|---|---|---|
| 1 | Graph break; where it stands decides the loss | the by-hand table with a print (cut.py); the alarm nowhere, behind the loop, in the block: 1, 2, 8 runs | stepper of 6 steps; three lanes; what is left after a break |
| 2 | Finding it: explain, fullgraph=True | find.py, alarm.py on the puzzle's model | the levels of the message |
| 3 | Repairing it | print, .item() with if, NumPy, logger: counted before and after | lanes before and after, and a table |
| 4 | Recompile and its limit | four functions, 12 calls each (calls.py); a counter in the small GPT; the use of a number decides (rounds.py) | rows of 12 squares |
| 5 | Dynamic shapes, 0 and 1 | six window lengths, three settings | rows of 6 squares |
| 6 | Whole model or block by block; the cache folder | first step with 4 and 8 blocks; later steps at two sizes | bars |
| 7 | Count, count, measure | the puzzle, one cause at a time; 5.3 s once against about 0.6 ms in every step; all eight versions in one program | two lines that cross |

**Then** Part 3 in two sentences and one combined problem in a closed box; next is lesson 18, DDP.

**Left to others:** what a compiled graph and a guard are (16), DDP under compile (18), making an operator known to the compiler and the cache trap (21), torch.export (23), CUDA graphs (CUDA course).
