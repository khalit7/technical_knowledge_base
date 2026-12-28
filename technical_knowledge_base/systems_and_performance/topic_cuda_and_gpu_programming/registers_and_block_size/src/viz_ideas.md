# Visuals of Registers and thread block size

Used: the five times as bars; one read and one calculation to scale; one SM on paper with 1, 4, 9 and 12 warps (animation, 4 steps); three bars of room with thread blocks in them; time against warps; the matmul under register limits as bars; start and work against the size of the thread block (both scales double); 100 threads in the room of 128; the calculator with its limits and a sweep of all sizes.

Not used: 3D (depth would carry nothing); the register file animation of the root page (the bars of room show the same with this card's numbers).

Added after review 1: `rb-patch` (section 3), a static picture of `matmul_patch`: the 128 x 128 results of one thread block with the rows of A and the columns of B that it needs, and the patch of one thread enlarged (8 numbers of a, 8 of b, 64 sums). `rb-curve` now marks both 13 (by hand) and 16 (in practice).
Added after review 2: `rb-round` (section 4), one round of one warp as a bar, on paper and for the squares, and the round of the memory filled by 13 warps.
