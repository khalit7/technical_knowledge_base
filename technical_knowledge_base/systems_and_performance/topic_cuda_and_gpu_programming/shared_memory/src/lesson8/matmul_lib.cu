// The page's kernels as a library for Python: torch_matmul.py times them and PyTorch by the same method.
#define main plain_main
#include "matmul_plain.cu"
#undef main
#undef CHECK
#define main tiled_main
#include "matmul_tiled.cu"
#undef main
extern "C" int launch(int tiled, const float* A, const float* B, float* C, int rows, int inner, int cols, void* stream) {
  dim3 grid(cols / 16, rows / 16), block(16, 16); cudaStream_t s = (cudaStream_t)stream;
  if (tiled) matmul_tiled<<<grid, block, 0, s>>>(A, B, C, rows, inner, cols); else matmul<<<grid, block, 0, s>>>(A, B, C, rows, inner, cols);
  return cudaGetLastError();
}
