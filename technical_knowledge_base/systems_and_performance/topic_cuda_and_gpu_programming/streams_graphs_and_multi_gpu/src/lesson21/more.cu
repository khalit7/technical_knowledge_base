// Lesson 21, section 8 and Advanced: what a second stream makes faster, 8 streams against 9, the default stream between two others, priorities, the end of the queue. Median of 21.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cuda_runtime.h>
#define CHECK(call) do { if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); } } while (0)
__global__ void work(const float* x, float* y, float a, int turns) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  float v = x[i];
  for (int k = 0; k < turns; k++) v = a - v;
  y[i] = v;
}
double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
template <class F> double med(F f, int r = 21) { std::vector<double> t; for (int i = 0; i < r; i++) { CHECK(cudaDeviceSynchronize()); double s = now(); f(); CHECK(cudaDeviceSynchronize()); t.push_back(now() - s); } std::sort(t.begin(), t.end()); return t[r / 2]; }
int main() {
  const int n = 16777216; const size_t bytes = 4L * n; float *h, *back, *x, *y, *z; CHECK(cudaMallocHost(&h, 2 * bytes)); CHECK(cudaMallocHost(&back, bytes)); CHECK(cudaMalloc(&x, 2 * bytes)); CHECK(cudaMalloc(&y, bytes)); CHECK(cudaMalloc(&z, bytes));
  cudaStream_t p, q; CHECK(cudaStreamCreate(&p)); CHECK(cudaStreamCreate(&q)); cudaDeviceProp d; CHECK(cudaGetDeviceProperties(&d, 0)); printf("asyncEngineCount %d, concurrentKernels %d\n", d.asyncEngineCount, d.concurrentKernels);
  auto in = [&](cudaStream_t s, int part) { CHECK(cudaMemcpyAsync(x + (size_t)part * n, h + (size_t)part * n, bytes, cudaMemcpyHostToDevice, s)); };
  auto out = [&](cudaStream_t s) { CHECK(cudaMemcpyAsync(back, y, bytes, cudaMemcpyDeviceToHost, s)); };
  auto full = [&](cudaStream_t s, float* to) { work<<<n / 256, 256, 0, s>>>(x, to, 17, 8000); CHECK(cudaGetLastError()); };
  auto tiny = [&](cudaStream_t s, int part) { work<<<1, 256, 0, s>>>(x + part * 256, z + part * 256, 17, 500000); };
  full(p, y); tiny(p, 0); in(p, 0); out(p);
  auto pair = [&](const char* name, auto a, auto b) { printf("%s | %.0f | %.0f\n", name, med([&] { a(p); b(p); }), med([&] { a(p); b(q); })); };
  printf("alone: in %.0f, out %.0f, full %.0f, tiny %.0f\n", med([&] { in(p, 0); }), med([&] { out(p); }), med([&] { full(p, y); }), med([&] { tiny(p, 0); }));
  pair("a copy there and a full kernel", [&](cudaStream_t s) { in(s, 1); }, [&](cudaStream_t s) { full(s, z); });
  pair("a copy there and a copy back", [&](cudaStream_t s) { in(s, 0); }, [&](cudaStream_t s) { out(s); });
  pair("two copies there", [&](cudaStream_t s) { in(s, 0); }, [&](cudaStream_t s) { in(s, 1); });
  pair("two full kernels", [&](cudaStream_t s) { full(s, y); }, [&](cudaStream_t s) { full(s, z); });
  pair("two kernels of one thread block", [&](cudaStream_t s) { tiny(s, 0); }, [&](cudaStream_t s) { tiny(s, 1); });
  // three tiny kernels, one after the other, in each of N streams: the orders come stream by stream, or taking turns
  for (int N : {1, 2, 4, 8, 9, 16, 32}) { std::vector<cudaStream_t> s(N); for (auto& t : s) CHECK(cudaStreamCreateWithFlags(&t, cudaStreamNonBlocking)); for (auto& t : s) tiny(t, 0);
    double a = med([&] { for (int i = 0; i < N; i++) for (int k = 0; k < 3; k++) tiny(s[i], i); }), b = med([&] { for (int k = 0; k < 3; k++) for (int i = 0; i < N; i++) tiny(s[i], i); });
    printf("streams %d | stream by stream %.0f | taking turns %.0f\n", N, a, b); for (auto& t : s) CHECK(cudaStreamDestroy(t)); }
  cudaStream_t u, v; CHECK(cudaStreamCreateWithFlags(&u, cudaStreamNonBlocking)); CHECK(cudaStreamCreateWithFlags(&v, cudaStreamNonBlocking));
  printf("default stream between two plain streams | %.0f\n", med([&] { tiny(p, 0); tiny(0, 1); tiny(q, 2); })); printf("default stream between two NonBlocking streams | %.0f\n", med([&] { tiny(u, 0); tiny(0, 1); tiny(v, 2); }));
  { CHECK(cudaDeviceSynchronize()); work<<<n / 256, 256, 0, p>>>(x, y, 17, 200000); int first = 0; double worst = 0; for (int i = 2; i < 1200; i++) { double s = now(); work<<<1, 256, 0, p>>>(x, z, 17, 2); double t = now() - s; if (t > 1000 && !first) { first = i; worst = t; } } printf("the first order that waits: number %d, %.0f us\n", first, worst); CHECK(cudaDeviceSynchronize()); }
}
