# Lesson plan: lesson 8, Shared memory: fetch once, use often

Prerequisites: lesson 7 (pieces, L1 and L2 caches) and the barrier of lesson 4; both are re-defined in a clause. Slogan: "Fetch a tile, use it many times." Next: lesson 9, how many threads an SM should hold.

**Puzzle.** 4,096 cubed: the plain matmul is right and takes nine times as long as cuBLAS, 17 times the least time. Counted in section 2, partly cured in 5 to 7, answered in the summary; the rest is named as the subject of lessons 9 and 14.

**Changed from the course plan.** The plan expected tiles to read fewer bytes. The counters say no: tiles of 16 send 16 times fewer requests to the caches and save no bytes: one request already served the 16 threads of a warp that share a number of A, and the L1 cache served 7 of 8 warps for B. Bytes depend on the shape of the thread block. So "what it brings" became two sections (6 requests, 7 shape).

| Section | One idea | Shown with |
|---|---|---|
| 1 | One thread, one result | 4 x 7 times 7 x 6 on paper; the kernel; 0 wrong |
| 2 | How often is each number asked for | paper 336 for 70; GPT layer 268 million for 393,216; what the caches answer |
| 3 | A tile, and how large it may be | one SM with two tiles; the compiler's refusal; closed: dynamic shared memory |
| 4 | Tiles by hand | animation, 7 steps, every fetch and sum |
| 5 | Fetch, barrier, calculate, barrier | the thread r = 5, c = 3; each barrier removed |
| 6 | Tiles save requests, not bytes | the instructions of a warp for 16 steps of k, then counters and time, limit beside it |
| 7 | The shape decides the bytes | plain kernel in four shapes |
| 8 | Bank conflict | 4 banks by hand (animation); b[c][k] with 32 and 33 places |
| Try it | Count and launch | live box, every verdict checked against a launch |

Boundary: registers and occupancy are lesson 9, several results per thread lesson 14, tensor cores lesson 15.
