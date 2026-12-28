// Lesson 22, sections 1 and 3: what one tiny kernel costs (waited for, in a stream, in a CUDA graph), on the processor's side and on the card's, and what making a graph costs.
// usage: bill <kernels in the graph that is made first>. Times in us; medians of 101 after warming up; the price of the first graph of the program once, of later ones the median of 21.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cuda_runtime.h>
#define CHECK(call) do { if (cudaError_t err_ = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(err_)); exit(1); } } while (0)
__global__ void add_one(float* x, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) x[i] += 1; }
__global__ void nothing() {}
__global__ void busy(long long ticks) { long long t = clock64(); while (clock64() - t < ticks); }
double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
double mid(std::vector<double> t) { std::sort(t.begin(), t.end()); return t[t.size() / 2]; }
int main(int c, char** v) {
  const int n = 4096, first = atoi(v[1]); float* x; CHECK(cudaMalloc(&x, 4 * n)); CHECK(cudaMemset(x, 0, 4 * n)); cudaStream_t s; CHECK(cudaStreamCreate(&s)); cudaEvent_t a, b; CHECK(cudaEventCreate(&a)); CHECK(cudaEventCreate(&b));
  auto launches = [&](int k) { for (int i = 0; i < k; i++) add_one<<<n / 256, 256, 0, s>>>(x, n); CHECK(cudaGetLastError()); };
  auto wait = [&] { CHECK(cudaStreamSynchronize(s)); };
  auto med = [&](auto f, int r = 101) { std::vector<double> t; for (int i = 0; i < r; i++) { double q = now(); f(); t.push_back(now() - q); } return mid(t); };
  double w0 = now(); while (now() - w0 < 300000) { launches(20); wait(); }                                       // warm up: 0.3 s
  auto make = [&](int k, cudaGraphExec_t* e, const char* which, int r) {                                          // r graphs of the same launches, the middle one of each column; the last one is kept
    std::vector<double> p[5]; for (int j = 0; j < r; j++) {
      cudaGraph_t g; wait(); double t0 = now(); CHECK(cudaStreamBeginCapture(s, cudaStreamCaptureModeGlobal)); launches(k); CHECK(cudaStreamEndCapture(s, &g)); double t1 = now(); CHECK(cudaGraphInstantiate(e, g, 0)); double t2 = now();
      p[0].push_back(t1 - t0); p[1].push_back(t2 - t1); for (int l = 2; l < 5; l++) { double z = now(); CHECK(cudaGraphLaunch(*e, s)); wait(); p[l].push_back(now() - z); }
      if (j < r - 1) { CHECK(cudaGraphExecDestroy(*e)); } CHECK(cudaGraphDestroy(g)); }
    printf("price | %d | %s | record %.1f | make ready %.1f | start 1 %.1f | start 2 %.1f | start 3 %.1f\n", k, which, mid(p[0]), mid(p[1]), mid(p[2]), mid(p[3]), mid(p[4])); };
  cudaGraphExec_t e; make(first, &e, "the first graph of the program", 1);
  for (int k : {1, 10, 20, 100, 1000}) {
    make(k, &e, "a later graph", 21);
    for (int r = 0; r < 50; r++) { launches(k); wait(); CHECK(cudaGraphLaunch(e, s)); wait(); }
    double t1 = med([&] { for (int i = 0; i < k; i++) { launches(1); wait(); } }), t2 = med([&] { launches(k); wait(); }), t3 = med([&] { CHECK(cudaGraphLaunch(e, s)); wait(); });
    printf("time | %d | waiting after each %.2f | one stream, waiting once %.2f | graph %.2f\n", k, t1, t2, t3);
    // the orders stand in the queue before the card may begin: the card alone sets the pace
    if (k == 20 || k == 100) { std::vector<double> q[2], o[2]; for (int g = 0; g < 2; g++) for (int r = 0; r < 51; r++) { busy<<<1, 1, 0, s>>>(3000000); CHECK(cudaEventRecord(a, s)); double z = now(); if (g) CHECK(cudaGraphLaunch(e, s)); else launches(k); o[g].push_back(now() - z); CHECK(cudaEventRecord(b, s)); wait(); float m; CHECK(cudaEventElapsedTime(&m, a, b)); q[g].push_back(m * 1e3); }
      printf("queued | %d | on the card: one by one %.2f, graph %.2f | the processor gave the orders in: one by one %.2f, graph %.2f\n", k, mid(q[0]), mid(q[1]), mid(o[0]), mid(o[1])); }
  }
  printf("empty | one stream, 100 empty kernels of 16 blocks, waiting once %.2f\n", med([&] { for (int i = 0; i < 100; i++) nothing<<<n / 256, 256, 0, s>>>(); wait(); }));
}
