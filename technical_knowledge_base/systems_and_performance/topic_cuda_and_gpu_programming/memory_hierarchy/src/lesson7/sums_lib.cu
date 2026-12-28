// The three kernels of puzzle.cu as a library for Python: torch_sums.py times them and PyTorch's sum by the same method.
#define main puzzle_main
#include "puzzle.cu"
#undef main
extern "C" int launch_sum(int way, const float* x, float* out, int rows, int cols, void* stream) {
  cudaStream_t s = (cudaStream_t)stream;
  if (way == 0) sum_columns<<<(cols + 255) / 256, 256, 0, s>>>(x, out, rows, cols);
  if (way == 1) sum_rows<<<(rows + 255) / 256, 256, 0, s>>>(x, out, rows, cols);
  if (way == 2) sum_rows_together<<<rows, 256, 0, s>>>(x, out, rows, cols);
  return cudaGetLastError();
}
