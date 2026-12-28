// Lesson 10, the counterexamples of review round 1.   extra: times; extra once: one launch each, for the profiler
#include "three_kernels.h"
// many threads add to 8 counters: right bytes, full lanes, many warps, and a memory with nothing to do
__global__ void count8(const float* x, int* c) { int i = blockIdx.x * blockDim.x + threadIdx.x; atomicAdd(&c[(int)x[i] & 7], 1); }
// B with its turns, without the barrier
__global__ void b_turns(const float* x, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; int warp = threadIdx.x / 32; float v = x[i];
  for (int turn = 0; turn < 16; turn++) if (warp == turn) for (int k = 0; k < 224; k++) v = v * 0.99f + 0.01f;
  y[i] = v;
}
int main(int words, char**) {
  bool once = words > 1; float *h = new float[n], *x, *y; int* c;
  for (int i = 0; i < n; i++) h[i] = i % 1000 * 0.25f;
  CHECK(cudaMalloc(&x, n * 4L)); CHECK(cudaMalloc(&y, n * 4L)); CHECK(cudaMalloc(&c, 32)); CHECK(cudaMemset(c, 0, 32));
  CHECK(cudaMemcpy(x, h, n * 4L, cudaMemcpyHostToDevice));
  const char* name[3] = {"8 counters", "B, turns without barrier", "A repaired, blocks of 16"};
  cudaEvent_t a, b; CHECK(cudaEventCreate(&a)); CHECK(cudaEventCreate(&b));
  for (int w = 0; w < 3; w++) {
    float t[121];
    for (int r = 0; r < (once ? 1 : 121); r++) {
      CHECK(cudaEventRecord(a));
      if (w == 0) count8<<<n / 512, 512>>>(x, c);
      if (w == 1) b_turns<<<n / 512, 512>>>(x, y);
      if (w == 2) a_cured<<<n / 16, 16>>>(x, y);
      CHECK(cudaGetLastError()); CHECK(cudaEventRecord(b)); CHECK(cudaEventSynchronize(b)); CHECK(cudaEventElapsedTime(&t[r], a, b));
    }
    if (!once) { std::sort(t + 100, t + 121); printf("%s | %.0f\n", name[w], t[110] * 1000); }
  }
}
