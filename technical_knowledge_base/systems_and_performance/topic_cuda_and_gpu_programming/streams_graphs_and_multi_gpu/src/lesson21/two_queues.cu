#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// stands in for a training step: long work on each number, and the number comes out as it went in
__global__ void work(const float* x, float* y, float a, int turns) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  float v = x[i];
  for (int k = 0; k < turns; k++) v = a - v;       // 17 - 1 = 16, 17 - 16 = 1, 17 - 1 = 16 ...
  y[i] = v;
}

// the time on the processor's clock, in microseconds
double now() {
  return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

int main() {
  const int n = 16777216;                          // numbers in a batch: 67,108,864 bytes
  const int batches = 8;
  const size_t bytes = n * sizeof(float);
  float *h[batches], *x[2], *y[batches];
  for (int b = 0; b < batches; b++) {              // on the processor: batch 1 is all 1, batch 2 all 2, ...
    CHECK(cudaMallocHost(&h[b], bytes));           // pinned memory (section 3)
    for (int i = 0; i < n; i++) h[b][i] = b + 1;
    CHECK(cudaMalloc(&y[b], bytes));               // on the card: a place for each result
  }
  for (int k = 0; k < 2; k++) {                    // on the card: two places for the batches
    CHECK(cudaMalloc(&x[k], bytes));
    CHECK(cudaMemset(x[k], 0, bytes));             // all zeros
  }

  cudaStream_t copies, kernels;
  CHECK(cudaStreamCreate(&copies));
  CHECK(cudaStreamCreate(&kernels));
  cudaEvent_t arrived[2], done[2];
  for (int k = 0; k < 2; k++) {
    CHECK(cudaEventCreate(&arrived[k]));
    CHECK(cudaEventCreate(&done[k]));
  }
  work<<<n / 256, 256, 0, kernels>>>(x[0], y[0], 17, 2);   // the first launch is slow: not timed
  CHECK(cudaGetLastError());
  CHECK(cudaDeviceSynchronize());

  double start = now();
  for (int b = 0; b < batches; b++) {
    int k = b % 2;                                 // the two places take turns: 0, 1, 0, 1, ...
    CHECK(cudaStreamWaitEvent(copies, done[k]));
    CHECK(cudaMemcpyAsync(x[k], h[b], bytes, cudaMemcpyHostToDevice, copies));
    CHECK(cudaEventRecord(arrived[k], copies));

    CHECK(cudaStreamWaitEvent(kernels, arrived[k]));
    work<<<n / 256, 256, 0, kernels>>>(x[k], y[b], 17, 8000);
    CHECK(cudaGetLastError());
    CHECK(cudaEventRecord(done[k], kernels));
  }
  CHECK(cudaDeviceSynchronize());
  double time = now() - start;

  float* r = new float[n];
  for (int b = 0; b < batches; b++) {              // the result of batch b must be b + 1 everywhere
    CHECK(cudaMemcpy(r, y[b], bytes, cudaMemcpyDeviceToHost));
    int wrong = 0;
    float other = 0;
    for (int i = 0; i < n; i++)
      if (r[i] != b + 1) { wrong++; other = r[i]; }
    if (wrong == 0) printf("batch %d: right\n", b + 1);
    else printf("batch %d: %d of %d numbers are wrong, for example %g\n", b + 1, wrong, n, other);
  }
  printf("time: %.0f us\n", time);
}
