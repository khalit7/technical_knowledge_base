# Lesson plan: lesson 9, "Registers and thread block size"

Question: how many threads should run at once? Slogan: "Enough waiting threads to hide the wait." Needs lesson 8. Plan written 28 December 2026.

Puzzle: one kernel (268,435,456 squares, `square_all`), five launch shapes, all answers right, times 11 times apart. The largest thread block is not the fastest, and the shape with the most thread blocks is among the slow ones.

One core idea per heading, one calculation in the main line of each:
1. **The wait.** `wait.cu`: a chain of reads, each needs the one before. About 325 ns, 960 ticks for a read, against 1.5 ns for a turn of v * a + 0.5f.
2. **Hide the wait.** Paper: one read sent per cycle, the answer 8 cycles later; 1, 4, 9, 12 warps (animation). Then the card: twice the warps, half the time, up to a point.
3. **Room on an SM.** Threads 1,536, registers 65,536 (defined here: this page owns the word), shared memory 102,400 bytes. Three divisions for the squares; then matmul_patch in words and a picture (8 x 8 results for each thread), its loops, its three divisions; the smallest wins. Check yourself: 4 x 4.
4. **Occupancy.** Warps there / 48. The curve is flat from 16 warps on. By hand: wait / time of the memory for one round of a warp = at least 13 warps; in practice about 16, because the wait grows (counter).
5. **Registers.** The compiler decides, `-Xptxas -v`, `-maxrregcount`; the cap table; spill. Fair table (review 1): a larger tile alone does not help, several results do.
6. **Starting thread blocks.** 2.18 for each ns up to 768 threads; explains the fifth shape. When only one fits (768 against 800 threads): lesson 6's bill.
7. **Choosing a shape.** Multiple of 32 (100 against 96 and 128), start at 256, three questions, measure.
Then Try it, Summary, Interview.

Left out of the main line: launch bounds, waves and the tail, CUDA's suggestion, allocation units, kernels that only calculate, limited room for lesson 8's tiles, other cards (Advanced). The last 10 % between 170 large thread blocks and a million small ones: likely uneven ends of fixed shares, a large part and not proven to be all.

Tabs: Reading; Launch calculator (one tool in place of three: the planner of programming_model, sim-s4 and cmp-7occ of the root page); Advanced; Further reading.
