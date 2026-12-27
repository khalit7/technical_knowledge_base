// Lessons 12 and 13: work on the rows of a matrix. In the fast kernels one warp takes one row: lane l holds the numbers l, l + 32, l + 64 ...
#pragma once
// the sum (or the largest) over the 32 lanes, in five rounds: distance 16, 8, 4, 2, 1. Every lane ends with the answer.
__device__ inline float warp_sum(float v) { for (int d = 16; d > 0; d /= 2) v += __shfl_xor_sync(0xffffffff, v, d); return v; }
__device__ inline float warp_max(float v) { for (int d = 16; d > 0; d /= 2) v = fmaxf(v, __shfl_xor_sync(0xffffffff, v, d)); return v; }
