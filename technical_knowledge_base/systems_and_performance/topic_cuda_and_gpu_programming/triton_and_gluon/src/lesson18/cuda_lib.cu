// CUDA kernels for Python, so that they are timed by the same method as the Triton ones: lesson 1's square, lesson 12's softmax
#define main page_main
#include "../../../writing_kernels/src/lesson12/softmax.cu"
#undef main
__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}
extern "C" void run_square(const float* x, float* y, int n) { square<<<(n + 255) / 256, 256>>>(x, y, n); }
extern "C" void run_softmax(const float* x, float* y, int rows) { softmax<<<(rows + 7) / 8, 256>>>(x, y, rows); }
