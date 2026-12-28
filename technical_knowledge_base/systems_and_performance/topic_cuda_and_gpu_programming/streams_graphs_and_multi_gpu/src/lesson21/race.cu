// Lesson 21, section 5: where along the array the copy and the kernel are, and what happens when the copies get slower.
// ./race places: the time at which a kernel reads each place and at which a copy fills it. ./race rounds <threads> <rounds>: the loop without waits while <threads> threads of the processor copy memory.
// ./race one <turns> <rounds>: only kernels waits; copy 3 against kernel 1. ./race event: which recording does a wait mean?
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <thread>
#include <vector>
#include <cuda_runtime.h>
#define CHECK(call) do { if (cudaError_t e_ = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e_)); exit(1); } } while (0)
__device__ unsigned long long ns() { unsigned long long t; asm volatile("mov.u64 %0, %%globaltimer;" : "=l"(t)); return t; }
__global__ void work(const float* x, float* y, float a, int turns) { int i = blockIdx.x * blockDim.x + threadIdx.x; float v = x[i]; for (int k = 0; k < turns; k++) v = a - v; y[i] = v; }
__global__ void work_time(const float* x, float* y, float a, int turns, unsigned long long* t) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (threadIdx.x == 0) t[blockIdx.x] = ns(); float v = x[i]; for (int k = 0; k < turns; k++) v = a - v; y[i] = v; }
__global__ void look(const volatile float* x, int step, unsigned long long* t) { while (x[threadIdx.x * step + step - 1] == 0) {} t[threadIdx.x] = ns(); }    // thread j waits until place j * step + step - 1 is filled
__global__ void now_ns(unsigned long long* t) { *t = ns(); }
__global__ void count(const float* y, float want, unsigned* c, int slice) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (y[i] != want) atomicAdd(c + i / slice, 1u); }
int main(int argc, char** argv) {
  const int n = 16777216, B = 8, SL = 64; const size_t bytes = 4L * n; float *h[B], *x[2], *y[B]; unsigned *c, w[B * SL]; unsigned long long *t, T[65536]; CHECK(cudaMalloc(&c, sizeof w)); CHECK(cudaMalloc(&t, sizeof T));
  for (int b = 0; b < B; b++) { CHECK(cudaMallocHost(&h[b], bytes)); for (int i = 0; i < n; i++) h[b][i] = b + 1; CHECK(cudaMalloc(&y[b], bytes)); }
  for (int k = 0; k < 2; k++) { CHECK(cudaMalloc(&x[k], bytes)); CHECK(cudaMemset(x[k], 0, bytes)); }
  cudaStream_t copies, kernels; CHECK(cudaStreamCreate(&copies)); CHECK(cudaStreamCreate(&kernels)); cudaEvent_t zero, e[4][B], arrived[2]; CHECK(cudaEventCreate(&zero)); for (auto& r : e) for (auto& q : r) CHECK(cudaEventCreate(&q)); for (auto& q : arrived) CHECK(cudaEventCreate(&q));
  work<<<n / 256, 256, 0, kernels>>>(x[0], y[0], 17, 2); work_time<<<n / 256, 256, 0, kernels>>>(x[0], y[0], 17, 2, t); CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize());
  const char* what = argc > 1 ? argv[1] : "places";
  auto at = [&](cudaEvent_t m) { float ms; CHECK(cudaEventElapsedTime(&ms, zero, m)); return ms * 1000; };
  if (!strcmp(what, "places")) {
    work_time<<<n / 256, 256, 0, kernels>>>(x[0], y[0], 17, 8000, t); CHECK(cudaDeviceSynchronize()); CHECK(cudaMemcpy(T, t, sizeof T, cudaMemcpyDeviceToHost)); unsigned long long m = *std::min_element(T, T + 65536);
    printf("kernel, thread blocks of each 64th: first and last start, us |"); for (int s = 0; s < SL; s++) { auto p = std::minmax_element(T + s * 1024, T + s * 1024 + 1024); printf(" %.0f %.0f", (*p.first - m) / 1e3, (*p.second - m) / 1e3); } printf("\n");
    printf("kernel, start of every 16th of the first 8192 thread blocks, us |"); for (int k = 0; k < 8192; k += 16) printf(" %.1f", (T[k] - m) / 1e3); printf("\n"); int back = 0; for (int k = 1; k < 65536; k++) back += T[k] < T[k - 1]; printf("thread blocks that started before the one in front of them | %d of 65535\n", back);
    // the copy: 256 threads look at 256 places; the clock is read once more just before the order
    look<<<1, 256, 0, kernels>>>(x[1], n / 256, t); std::this_thread::sleep_for(std::chrono::milliseconds(2)); CHECK(cudaMemcpyAsync(x[1], h[0], bytes, cudaMemcpyHostToDevice, copies)); CHECK(cudaDeviceSynchronize()); CHECK(cudaMemcpy(T, t, 2048, cudaMemcpyDeviceToHost));
    printf("copy, places 1/256 to 256/256 filled, us after the first |"); for (int k = 0; k < 256; k++) printf(" %.0f", ((double)T[k] - T[0]) / 1e3); printf("\n"); return 0; }
  if (!strcmp(what, "event")) {      // an event recorded after a short kernel; a wait; the same event recorded again after a long one
    for (int last = 0; last < 2; last++) { CHECK(cudaDeviceSynchronize()); CHECK(cudaEventRecord(zero, copies)); CHECK(cudaDeviceSynchronize()); work<<<n / 256, 256, 0, copies>>>(x[0], y[0], 17, 2000); CHECK(cudaEventRecord(arrived[0], copies)); if (!last) CHECK(cudaStreamWaitEvent(kernels, arrived[0])); if (!last) CHECK(cudaEventRecord(e[0][0], kernels));
      work<<<n / 256, 256, 0, copies>>>(x[0], y[0], 17, 20000); CHECK(cudaEventRecord(arrived[0], copies)); if (last) { CHECK(cudaStreamWaitEvent(kernels, arrived[0])); CHECK(cudaEventRecord(e[0][0], kernels)); } CHECK(cudaDeviceSynchronize());
      printf("recorded after 652 us of work and again after 6,340 more; the wait line stands %s | passed after %.0f us\n", last ? "behind both" : "between the two", at(e[0][0])); } return 0; }
  bool one = !strcmp(what, "one"); int load = one ? 0 : atoi(argv[2]), turns = one ? atoi(argv[2]) : 8000, rounds = atoi(argv[3]); std::atomic<bool> stop{false}; std::vector<std::thread> P;
  for (int k = 0; k < load; k++) P.emplace_back([&] { size_t s = 256u << 20; char *a = (char*)malloc(s), *b = (char*)malloc(s); memset(a, 1, s); memset(b, 1, s); while (!stop) memcpy(a, b, s); }); if (load) std::this_thread::sleep_for(std::chrono::milliseconds(600));
  for (int r = 0; r < rounds; r++) {
    for (int k = 0; k < 2; k++) CHECK(cudaMemset(x[k], 0, bytes)); CHECK(cudaMemset(c, 0, sizeof w)); CHECK(cudaDeviceSynchronize()); CHECK(cudaEventRecord(zero, kernels)); CHECK(cudaDeviceSynchronize());
    for (int b = 0; b < B; b++) { int k = b % 2; CHECK(cudaEventRecord(e[0][b], copies)); CHECK(cudaMemcpyAsync(x[k], h[b], bytes, cudaMemcpyHostToDevice, copies)); CHECK(cudaEventRecord(e[1][b], copies)); CHECK(cudaEventRecord(arrived[k], copies)); if (one) CHECK(cudaStreamWaitEvent(kernels, arrived[k]));
      CHECK(cudaEventRecord(e[2][b], kernels)); work<<<n / 256, 256, 0, kernels>>>(x[k], y[b], 17, turns); CHECK(cudaGetLastError()); CHECK(cudaEventRecord(e[3][b], kernels)); }
    CHECK(cudaDeviceSynchronize()); for (int b = 0; b < B; b++) count<<<n / 256, 256>>>(y[b], b + 1, c + b * SL, n / SL); CHECK(cudaMemcpy(w, c, sizeof w, cudaMemcpyDeviceToHost));
    printf("round %d wrong |", r + 1); for (int b = 0; b < B; b++) { unsigned s = 0; for (int j = 0; j < SL; j++) s += w[b * SL + j]; printf(" %u", s); } double cp = 0, kn = 0; for (int b = 0; b < B; b++) cp += at(e[1][b]) - at(e[0][b]), kn += at(e[3][b]) - at(e[2][b]);
    printf(" | mean copy %.0f, mean kernel %.0f | copy 3 starts %.0f, kernel 1 ends %.0f", cp / B, kn / B, at(e[0][2]), at(e[3][0])); if (r < 3) { printf(" | wrong in each 64th of batch 1"); for (int j = 0; j < SL; j++) printf(" %u", w[j]); } printf("\n"); }
  stop = true; for (auto& p : P) p.join();
}
