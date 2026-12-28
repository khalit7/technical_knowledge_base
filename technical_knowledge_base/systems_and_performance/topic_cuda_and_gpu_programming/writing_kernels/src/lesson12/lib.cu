// The page's kernels as a library for Python: torch_compare.py times them and PyTorch's operations by the same method.
#define main softmax_main
#include "softmax.cu"
#undef main
#define main sum_main
#define warp_sum warp_sum2
#define smaller smaller2
#include "sum.cu"
#undef main
#undef warp_sum
#undef smaller
#define main ln_main
#define warp_sum warp_sum3
#include "layernorm.cu"
#undef main
#undef warp_sum
#include "kernels.h"
#define S cudaStream_t s = (cudaStream_t)stream
extern "C" int run_sum(const float* x, float* sum, int n, int blocks, void* stream) { S; add_losses<<<blocks, 256, 0, s>>>(x, sum, n); return cudaGetLastError(); }
extern "C" int run_softmax(int way, const float* x, float* y, int rows, void* stream) { S; if (way == 0) sm_formula<<<(rows + 255) / 256, 256, 0, s>>>(x, y, rows); else softmax<<<(rows + 7) / 8, 256, 0, s>>>(x, y, rows); return cudaGetLastError(); }
extern "C" int run_layernorm(const float* x, const float* scale, const float* shift, float* y, int rows, void* stream) { S; layernorm<<<(rows + 7) / 8, 256, 0, s>>>(x, scale, shift, y, rows); return cudaGetLastError(); }
