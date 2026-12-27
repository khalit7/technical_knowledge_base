// Section 6 and 8: when the launch returns, and what an address of the processor costs.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); }

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}
double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
void show(const char* what, std::vector<double> v) { std::sort(v.begin(), v.end()); printf("%s | median %.2f | least %.2f | most %.2f | of %zu\n", what, v[v.size() / 2], v[0], v.back(), v.size()); }
// one launch, then wait: microseconds until the launch returned, and until the kernel was done
void run(const float* x, float* y, int n, double* back, double* done) {
  CHECK(cudaDeviceSynchronize());
  double t = now(); square<<<(n + 255) / 256, 256>>>(x, y, n); double a = now(); CHECK(cudaDeviceSynchronize()); double b = now();
  CHECK(cudaGetLastError()); *back = a - t; *done = b - t;
}
int main() {
  double a, b; std::vector<double> A, B, C, D, E, F;
  int big = 1 << 28; float *bx, *by; CHECK(cudaMalloc(&bx, big * 4L)); CHECK(cudaMalloc(&by, big * 4L)); CHECK(cudaMemset(bx, 0, big * 4L));
  for (int r = 0; r < 100; r++) run(bx, by, big, &a, &b);                    // warm up, about 0.15 s
  for (int r = 0; r < 21; r++) { run(bx, by, big, &a, &b); A.push_back(a); B.push_back(b); }
  show("268,435,456 numbers: the launch has returned", A); show("268,435,456 numbers: the kernel is done", B);
  int n = 1 << 24; float *cx, *cy; CHECK(cudaMalloc(&cx, n * 4L)); CHECK(cudaMalloc(&cy, n * 4L)); CHECK(cudaMemset(cx, 0, n * 4L));
  for (int r = 0; r < 100; r++) run(cx, cy, n, &a, &b);
  for (int r = 0; r < 21; r++) { run(cx, cy, n, &a, &b); C.push_back(b); }
  std::vector<float> y(n); long wrong = 0;
  for (int r = 0; r < 21; r++) {                                             // a new array of the processor each time
    float* x = (float*)malloc(n * 4L); for (int i = 0; i < n; i++) x[i] = i % 1000 * 0.5f;
    CHECK(cudaDeviceSynchronize()); double t = now(); CHECK(cudaMemcpy(cx, x, n * 4L, cudaMemcpyHostToDevice)); square<<<(n + 255) / 256, 256>>>(cx, cy, n); CHECK(cudaDeviceSynchronize()); F.push_back(now() - t);
    run(x, cy, n, &a, &b); D.push_back(b);
    if (r == 0) { CHECK(cudaMemcpy(y.data(), cy, n * 4L, cudaMemcpyDeviceToHost)); for (int i = 0; i < n; i++) wrong += y[i] != x[i] * x[i]; }
    run(x, cy, n, &a, &b); E.push_back(b); free(x);
  }
  show("16,777,216 numbers: address on the card", C); show("16,777,216 numbers: cudaMemcpy, then the kernel", F); show("16,777,216 numbers: address of the processor, first launch", D); show("16,777,216 numbers: the same array, second launch", E);
  printf("wrong results with the address of the processor: %ld\n", wrong);
  cudaDeviceProp p; CHECK(cudaGetDeviceProperties(&p, 0)); printf("pageableMemoryAccess: %d\n", p.pageableMemoryAccess);
}
