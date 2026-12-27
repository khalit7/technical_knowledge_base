// Lesson 5: a kernel that writes past the end of its array. CUDA reports nothing; the neighbour's numbers change. Two ways to notice, and the cure.
#include "../kit.h"

// WRONG on purpose: the check "if (i < n)" is missing
__global__ void square_wrong(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; y[i] = x[i] * x[i]; }
__global__ void square(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * x[i]; }

int main() {
  const int n = 1000, blocks = 4;                                // 4 x 256 = 1,024 threads for 1,000 numbers
  auto x = numbers(1024, 1, 1, 2); std::vector<float> want(n); for (int i = 0; i < n; i++) want[i] = x[i] * x[i];
  float *cx = to_card(x), *both = on_card<float>(2 * n), *y = both, *neighbour = both + n;   // two arrays, one after the other
  for (bool wrong : {true, false}) {
    CHECK(cudaMemset(both, 0, 2 * n * 4));
    if (wrong) square_wrong<<<blocks, 256>>>(cx, y, n); else square<<<blocks, 256>>>(cx, y, n);
    cudaError_t launch = cudaGetLastError(), after = cudaDeviceSynchronize();
    int changed = 0; for (float v : to_host(neighbour, n)) changed += v != 0;
    printf("%s: launch says \"%s\", waiting says \"%s\"\n  largest difference of y %.3g, changed numbers in the neighbour %d\n", wrong ? "without the check" : "with the check", cudaGetErrorString(launch), cudaGetErrorString(after), largest_difference(to_host(y, n), want), changed);
  }
}
