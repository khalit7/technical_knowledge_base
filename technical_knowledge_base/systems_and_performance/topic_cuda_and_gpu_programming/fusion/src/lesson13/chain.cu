// chains of 2 to 6 small kernels (v * 0.99 + 0.01), each its own launch, or joined; with and without writing every middle result
#include "bench.h"
__global__ void link(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * 0.99f + 0.01f; }
__global__ void all_links(const float* x, float* y, int n, int k) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i >= n) return; float v = x[i]; for (int j = 0; j < k; j++) v = v * 0.99f + 0.01f; y[i] = v; }
// the middle results are needed later: each is written, none is read again
__global__ void links_keep(const float* x, float* const* t, int n, int k) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i >= n) return; float v = x[i]; for (int j = 1; j <= k; j++) { v = v * 0.99f + 0.01f; t[j][i] = v; } }
int main() {
  for (int n : {131072, 16777216, 268435456}) { float* t[7]; std::vector<float> h(n, 1.5f); for (int j = 0; j < 7; j++) t[j] = card(n); CHECK(cudaMemcpy(t[0], h.data(), n * 4L, cudaMemcpyHostToDevice)); float** ct; CHECK(cudaMalloc(&ct, sizeof t)); CHECK(cudaMemcpy(ct, t, sizeof t, cudaMemcpyHostToDevice));
    int g = n / 256;
    for (int k = 2; k <= 6; k++) { Launch apart = [&] { for (int j = 0; j < k; j++) link<<<g, 256>>>(t[j], t[j + 1], n); }, one = [&] { all_links<<<g, 256>>>(t[0], t[k], n, k); }, keep = [&] { links_keep<<<g, 256>>>(t[0], ct, n, k); };
      int r = n > 2e7 ? 41 : 201; printf("%d numbers, %d kernels | apart %.1f | joined %.1f | joined, all written %.1f\n", n, k, stopwatch(apart, r), stopwatch(one, r), stopwatch(keep, r)); fflush(stdout); }
    for (auto p : t) cudaFree(p); cudaFree(ct); }
}
