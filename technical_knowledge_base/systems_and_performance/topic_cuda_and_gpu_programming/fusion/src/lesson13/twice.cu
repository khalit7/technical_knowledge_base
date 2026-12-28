// a long calculation (1,024 steps of v * a + b, lesson 6) whose result two later kernels need: 268,435,456 numbers
#include "bench.h"
__device__ float heavy(float v, int steps, float a, float b) {
#pragma unroll 64
  for (int k = 0; k < steps; k++) v = v * a + b;
  return v; }
#define PLACE int i = blockIdx.x * blockDim.x + threadIdx.x
__global__ void work(const float* x, float* m, int steps, float a, float b) { PLACE; m[i] = heavy(x[i], steps, a, b); }
__global__ void use1(const float* m, float* y) { PLACE; y[i] = m[i] * 0.5f; }
__global__ void use2(const float* m, float* z) { PLACE; z[i] = m[i] + 1; }
__global__ void work_use1(const float* x, float* y, int steps, float a, float b) { PLACE; y[i] = heavy(x[i], steps, a, b) * 0.5f; }
__global__ void work_use2(const float* x, float* z, int steps, float a, float b) { PLACE; z[i] = heavy(x[i], steps, a, b) + 1; }
__global__ void work_write_use1(const float* x, float* m, float* y, int steps, float a, float b) { PLACE; float v = heavy(x[i], steps, a, b); m[i] = v; y[i] = v * 0.5f; }
__global__ void all_in_one(const float* x, float* y, float* z, int steps, float a, float b) { PLACE; float v = heavy(x[i], steps, a, b); y[i] = v * 0.5f; z[i] = v + 1; }
int main() { const int N = 268435456, G = N / 256; std::vector<float> h(N), p(N), q(N); for (int i = 0; i < N; i++) h[i] = (i % 1000) * 0.5f; float *x = card(N), *m = card(N), *y = card(N), *z = card(N); CHECK(cudaMemcpy(x, h.data(), N * 4L, cudaMemcpyHostToDevice));
  for (int steps : {0, 1024}) { float a = 0.99f, b = 0.01f; std::vector<float> ry, rz; 
    std::pair<const char*, Launch> w[] = {{"three kernels", [&] { work<<<G, 256>>>(x, m, steps, a, b); use1<<<G, 256>>>(m, y); use2<<<G, 256>>>(m, z); }}, {"joined into both", [&] { work_use1<<<G, 256>>>(x, y, steps, a, b); work_use2<<<G, 256>>>(x, z, steps, a, b); }},
      {"written, and joined to the first", [&] { work_write_use1<<<G, 256>>>(x, m, y, steps, a, b); use2<<<G, 256>>>(m, z); }}, {"all in one", [&] { all_in_one<<<G, 256>>>(x, y, z, steps, a, b); }}};
    for (auto& [name, go] : w) { CHECK(cudaMemset(y, 0xff, N * 4L)); CHECK(cudaMemset(z, 0xff, N * 4L)); go(); CHECK(cudaGetLastError()); if (counting()) continue; CHECK(cudaMemcpy(p.data(), y, N * 4L, cudaMemcpyDeviceToHost)); CHECK(cudaMemcpy(q.data(), z, N * 4L, cudaMemcpyDeviceToHost)); if (ry.empty()) ry = p, rz = q; double d = 0; for (int i = 0; i < N; i++) d = std::max(d, (double)std::max(fabsf(p[i] - ry[i]), fabsf(q[i] - rz[i])));
      printf("%d steps | %s | %.0f | largest difference from three kernels %.1e\n", steps, name, events(go), d); fflush(stdout); } } if (counting()) return 0; float a = 0.99f, b = 0.01f;
  std::pair<const char*, Launch> alone[] = {{"work", [&] { work<<<G, 256>>>(x, m, 1024, a, b); }}, {"use 1", [&] { use1<<<G, 256>>>(m, y); }}, {"use 2", [&] { use2<<<G, 256>>>(m, z); }}, {"work with use 1", [&] { work_use1<<<G, 256>>>(x, y, 1024, a, b); }}, {"work with use 2", [&] { work_use2<<<G, 256>>>(x, z, 1024, a, b); }}};
  for (auto& [name, go] : alone) printf("alone | %s | %.0f\n", name, events(go)); return 0; }
