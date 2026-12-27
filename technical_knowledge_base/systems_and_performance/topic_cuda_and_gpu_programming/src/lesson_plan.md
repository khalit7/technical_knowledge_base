# Lesson 0 (Topic: cuda-and-gpu-programming, the course root): the plan

2026-12-27. Course plan: `course.md` (row 0); world: `world/README.md`. Numbers: `lesson0/out/` (`bash lesson0/run.sh`), `world/runs/s00_square.txt`, `s06_limits*.txt`, `f02`, `f04`, `s10`.

Question: what does a graphics card do that a processor does not? Slogan: say what one thread does; launch a million. Needs Python and a little PyTorch.
Puzzle: a million squares: loop 58 µs, card 4.45, card with both copies 447. When does the card win?

1. **Independent steps**: squares against a running total.
2. **Many slow workers**: one chain on one core (106 µs), one thread (152), 261,120 threads (847).
3. **Kernel**: the loop's body in a Python twin, then in CUDA C++, four signs, the rest closed; thread block in one sentence; threads 6 and 11.
4. **Launch**: `<<<3, 4>>>`, stepped figure; no promised order, looked at with 10 and 1,000,000 threads.
5. **Two memories**: 202 + 16 + 244 µs.
6. **When the card wins**: ten numbers; a million with copies; a million that stay. After about eight operations the card is ahead (by hand from the ninth, measured from the eighth). Cost model everywhere: 443 µs once, 4.45 for each operation. A launch alone (`empty.cu`): 2.4 µs with 391 and with 2,000 thread blocks, 4.3 with 3,907, 6.3 with 8,000; with 1 or 10 between 1.3 and 2.4 (not stable).
7. **PyTorch's kernels**: one line, one kernel; 65 + 136 + 15 = 216 in a training step.
8. **Wrong, slow, crashed**: one layer of the GPT with the lessons that write it; three failures from our runs.
Then summary with a decision table, four interview questions, the course map.

Asides: the computer; sixteen cores by hand; why 16 and not 4.45; a faster copy; the kernel's own limit; the whole program.
