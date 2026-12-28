# Visuals of FlashAttention, step by step

Used: Q, K, V, the table and the result drawn to scale; bytes of the four kernels; shares of the whole row against shares of each piece; online softmax over three pieces in 6 steps; old weights before and after the factor; one turn of the kernel in 6 steps with the places of thread 5; one score of lane 5 through both products, with the names of the code; two orders of eight thread blocks on four places; times of four kernels with the least time; the tiles of a causal head with a thread block picker; what the warps wait for.

Not used: 3D (nothing here has a depth that carries information); a chart of time against length (three lengths, a table says it); a timeline of the versions (four rows).
