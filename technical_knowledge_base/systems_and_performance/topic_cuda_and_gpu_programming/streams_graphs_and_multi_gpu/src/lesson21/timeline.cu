// Lesson 21, sections 3 and 4: two_queues.cu and the same in one queue, with an event before and after every copy and every kernel; 21 rounds, three program starts.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#define CHECK(call) do { if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); } } while (0)
__global__ void work(const float* x, float* y, float a, int turns) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  float v = x[i];
  for (int k = 0; k < turns; k++) v = a - v;
  y[i] = v;
}
double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
int main() {
  const int n = 16777216, batches = 8; const size_t bytes = 4L * n;
  float *h[batches], *x[2], *y[batches];
  for (int b = 0; b < batches; b++) { CHECK(cudaMallocHost(&h[b], bytes)); for (int i = 0; i < n; i++) h[b][i] = b + 1; CHECK(cudaMalloc(&y[b], bytes)); }
  for (int k = 0; k < 2; k++) CHECK(cudaMalloc(&x[k], bytes));
  cudaStream_t copies, kernels; CHECK(cudaStreamCreate(&copies)); CHECK(cudaStreamCreate(&kernels));
  cudaEvent_t arrived[2], done[2], zero, c0[batches], c1[batches], k0[batches], k1[batches]; CHECK(cudaEventCreate(&zero));
  for (int k = 0; k < 2; k++) { CHECK(cudaEventCreate(&arrived[k])); CHECK(cudaEventCreate(&done[k])); }
  for (int b = 0; b < batches; b++) { CHECK(cudaEventCreate(&c0[b])); CHECK(cudaEventCreate(&c1[b])); CHECK(cudaEventCreate(&k0[b])); CHECK(cudaEventCreate(&k1[b])); }
  auto run = [&](int queues, int turns, bool marks) {
    cudaStream_t c = queues == 1 ? kernels : copies; CHECK(cudaDeviceSynchronize()); if (marks) { CHECK(cudaEventRecord(zero, kernels)); CHECK(cudaDeviceSynchronize()); }
    double s = now();
    for (int b = 0; b < batches; b++) {
      int k = b % 2;
      CHECK(cudaStreamWaitEvent(c, done[k])); if (marks) CHECK(cudaEventRecord(c0[b], c));
      CHECK(cudaMemcpyAsync(x[k], h[b], bytes, cudaMemcpyHostToDevice, c)); CHECK(cudaEventRecord(arrived[k], c)); if (marks) CHECK(cudaEventRecord(c1[b], c));
      CHECK(cudaStreamWaitEvent(kernels, arrived[k])); if (marks) CHECK(cudaEventRecord(k0[b], kernels));
      work<<<n / 256, 256, 0, kernels>>>(x[k], y[b], 17, turns); CHECK(cudaGetLastError()); CHECK(cudaEventRecord(done[k], kernels)); if (marks) CHECK(cudaEventRecord(k1[b], kernels));
    }
    CHECK(cudaDeviceSynchronize()); return now() - s; };
  auto med = [&](auto f) { double t[21]; for (double& q : t) q = f(); std::sort(t, t + 21); return t[10]; };
  auto at = [&](cudaEvent_t m) { float ms; CHECK(cudaEventElapsedTime(&ms, zero, m)); return ms * 1000; };
  for (int i = 0; i < 5; i++) run(2, 8000, false);
  printf("copy | %.0f\n", med([&] { CHECK(cudaDeviceSynchronize()); double s = now(); CHECK(cudaMemcpyAsync(x[0], h[0], bytes, cudaMemcpyHostToDevice, copies)); CHECK(cudaStreamSynchronize(copies)); return now() - s; }));
  for (int turns : {8000, 20000, 2000}) {
    printf("kernel, %d turns | %.0f\n", turns, med([&] { CHECK(cudaDeviceSynchronize()); double s = now(); work<<<n / 256, 256, 0, kernels>>>(x[0], y[0], 17, turns); CHECK(cudaStreamSynchronize(kernels)); return now() - s; }));
    printf("one queue, %d turns | %.0f\n", turns, med([&] { return run(1, turns, false); })); printf("two queues, %d turns | %.0f\n", turns, med([&] { return run(2, turns, false); }));
  }
  for (int queues : {1, 2}) { double t = run(queues, 8000, true); printf("timeline, %d | %.0f |", queues, t); for (int b = 0; b < batches; b++) printf(" %.0f %.0f %.0f %.0f", at(c0[b]), at(c1[b]), at(k0[b]), at(k1[b])); printf("\n"); }
}
