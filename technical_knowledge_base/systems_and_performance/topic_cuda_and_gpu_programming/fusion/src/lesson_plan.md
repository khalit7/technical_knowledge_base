# Lesson plan: lesson 13, Fusion: one kernel instead of three

Prerequisite: lesson 12 (softmax as a kernel, warp shuffles); the bill of lesson 6. Slogan: "Do not send it to memory and back." Next: lesson 14, the matmul.

**Puzzle.** Three kernels at 87 to 90 % of their limits take 1,972 µs, one kernel doing all three 570. Solved in section 4, answered again in the summary.

**Changed from the course plan.** Size got a section of its own: small tables gain through launches, large ones through bytes, and in between the joined chain fits into the L2 cache (4.6 times faster, more than its bytes). "Two passes anyway" became "hold the row or read it again", because the runs say that reading again wins only when the row is far too long for the registers (16,384 scores, not yet 8,192).

| Section | One idea | Shown with |
|---|---|---|
| 1 | A middle result is written only to be read again | 4 x 4 scores, 7 steps, 90 numbers; then the bill in bytes |
| 2 | The number stays in its register | row 2 in one warp, 6 steps, 26 numbers |
| 3 | How three bodies become one | the four kernels; thread 5 of thread block 2; results compared |
| 4 | Bytes and time fall together | counters, times, the limit of the chain |
| 5 | Launches or bytes, by size | eight sizes, empty launches, warm counters |
| 6 | Who has the number that I need | sum of a row against sum of everything, wrong kernel shown |
| 7 | When joining hurts | two users, with two bills; row too long to hold; result needed later |
| 8 | Who joins in PyTorch | line by line, torch.compile, our kernel |
| Try it | Count a chain | live box against measured chains |

Boundary: attention in one kernel is lesson 16, torch.compile lesson 19, own kernels from PyTorch lesson 20.
