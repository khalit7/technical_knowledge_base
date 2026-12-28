// Memory that nobody wrote, and barriers in the arms of an if. Usage: ./unwritten <0 to 4>
// 0: x is reserved and never filled. 1: the kernel under test writes nothing, and y holds the answer of an earlier launch. 2: the same, with NaN in y first.
// 5: a barrier in one arm only, and later one for everybody. 3: two different barriers in the two arms of an if. 4: a barrier in one arm only.
#include <cstdio>
#include <cstdlib>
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
__global__ void two_barriers(float* y) {
  if (threadIdx.x % 2) { y[threadIdx.x] = 1; __syncthreads(); y[threadIdx.x] += 1; }
  else                 { y[threadIdx.x] = 2; __syncthreads(); y[threadIdx.x] += 2; }
}
__global__ void one_barrier(float* y) {
  y[threadIdx.x] = 1;
  if (threadIdx.x % 2) { __syncthreads(); y[threadIdx.x] += 1; }
}
__global__ void one_then_all(float* y) {
  int t = threadIdx.x;
  y[t] = 1;
  if (t % 2) { __syncthreads(); y[t] += 1; }
  y[t + 256] = y[t];
  __syncthreads();
  y[t] += y[(t + 1) % 256 + 256];
}
int main(int count, char** word) {
  int what = atoi(word[1]);
  const int n = 1024;
  float *cx, *cy, y[n], x[n];
  for (int i = 0; i < n; i++) x[i] = i * 0.5f;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  if (what == 1 || what == 2) {
    CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
    square<<<4, 256>>>(cx, cy, n);                         // an earlier launch fills y
    CHECK(cudaGetLastError());
    if (what == 2) CHECK(cudaMemset(cy, 0xff, n * sizeof(float)));
    square<<<4, 256>>>(cx, cy, 0);                         // the kernel under test: n is 0, so no thread writes
  }
  if (what == 0) square<<<4, 256>>>(cx, cy, n);            // nobody filled x on the card
  if (what == 3) two_barriers<<<1, 256>>>(cy);
  if (what == 5) one_then_all<<<1, 256>>>(cy);
  if (what == 4) one_barrier<<<1, 256>>>(cy);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
  int wrong = 0;
  for (int i = 0; i < n; i++) if (y[i] != x[i] * x[i]) wrong++;
  if (what < 3) printf("y[0] = %g, y[5] = %g, wrong: %d of %d\n", y[0], y[5], wrong, n); else printf("y[0] = %g, y[1] = %g\n", y[0], y[1]);
}
