#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void fill(float* x, int n) {                   // 0, 0.5, 1, ... 499.5, and again from 0
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) x[i] = (i % 1000) * 0.5f;
}

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}

// the time on the processor's clock, in microseconds
double now() {
  return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

// the middle one of the last 21 of 121 times: the first 100 are for warming up
double middle(double* t) {
  std::sort(t + 100, t + 121);
  return t[110];
}

int main() {
  const int n = 268435456;                                // 1,048,576 thread blocks of 256; x and y take 1.07 GB each
  float *cx, *cy;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  fill<<<n / 256, 256>>>(cx, n);
  CHECK(cudaGetLastError());

  double wrong[121], waited[121], events[121];

  for (int k = 0; k < 121; k++) {                         // the stopwatch at the processor
    CHECK(cudaDeviceSynchronize());                       // the queue is empty
    double start = now();
    square<<<n / 256, 256>>>(cx, cy, n);
    wrong[k] = now() - start;                             // WRONG: the kernel is still running
    CHECK(cudaGetLastError());
    CHECK(cudaDeviceSynchronize());
    waited[k] = now() - start;                            // right: the kernel is done
  }

  cudaEvent_t a, b;                                       // two events on the card
  CHECK(cudaEventCreate(&a));
  CHECK(cudaEventCreate(&b));
  for (int k = 0; k < 121; k++) {
    CHECK(cudaEventRecord(a));
    square<<<n / 256, 256>>>(cx, cy, n);
    CHECK(cudaGetLastError());
    CHECK(cudaEventRecord(b));
    CHECK(cudaEventSynchronize(b));                       // wait until the card has passed b
    float ms;
    CHECK(cudaEventElapsedTime(&ms, a, b));               // from a to b, in milliseconds
    events[k] = ms * 1000;
  }

  float few[6];
  CHECK(cudaMemcpy(few, cy, 6 * sizeof(float), cudaMemcpyDeviceToHost));
  printf("2.5 squared: %g\n", few[5]);
  printf("stopwatch around the launch: %.1f us\n", middle(wrong));
  printf("stopwatch, launch and wait:  %.0f us\n", middle(waited));
  printf("two events on the card:      %.0f us\n", middle(events));
  CHECK(cudaEventDestroy(a));
  CHECK(cudaEventDestroy(b));
  CHECK(cudaFree(cx));
  CHECK(cudaFree(cy));
}
