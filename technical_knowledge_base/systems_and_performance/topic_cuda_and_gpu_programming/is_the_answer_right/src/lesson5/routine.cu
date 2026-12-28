// Step 1 of the routine, ready to copy: many sizes, special values, 20 launches with other numbers, and the places behind the end. Usage: ./routine [0 right | 1 <= in place of < | 2 rounds down]
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cuda_runtime.h>
#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}
bool close_enough(float got, float want, float limit) {
  if (got == want) return true;                      // the same, also -inf and -inf
  if (isnan(got) && isnan(want)) return true;        // both NaN
  return isfinite(want) && fabsf(got - want) <= limit * fabsf(want);
}

int main() {
  const int most = 100000 + 256;                       // 256 places more than the largest size
  float *x = new float[most], *y = new float[most], *cx, *cy;
  CHECK(cudaMalloc(&cx, most * sizeof(float)));
  CHECK(cudaMalloc(&cy, most * sizeof(float)));
  for (int n : {0, 1, 255, 256, 257, 512, 1000, 100000}) {
    int wrong = 0;
    for (int launch = 0; launch < 20; launch++) {
      for (int i = 0; i < most; i++) x[i] = rand() % 1000 - 500;   // also negative
      if (launch == 0) { x[0] = NAN; x[1] = -INFINITY; }
      CHECK(cudaMemcpy(cx, x, most * sizeof(float), cudaMemcpyHostToDevice));
      CHECK(cudaMemset(cy, 0xff, most * sizeof(float)));
      if (n > 0) square<<<(n + 255) / 256, 256>>>(cx, cy, n);
      CHECK(cudaGetLastError());
      CHECK(cudaMemcpy(y, cy, most * sizeof(float), cudaMemcpyDeviceToHost));
      for (int i = 0; i < most; i++) {
        float want = i < n ? x[i] * x[i] : NAN;        // behind the end: still NaN
        if (!close_enough(y[i], want, 1e-5f)) wrong++;
      }
    }
    printf("n = %d: %d wrong\n", n, wrong);
  }
}
