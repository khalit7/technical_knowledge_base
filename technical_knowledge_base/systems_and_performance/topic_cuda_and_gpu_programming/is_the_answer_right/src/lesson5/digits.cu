// The sum of n losses: 64-bit loop (the reference), 32-bit loop, our kernel. Writes loss_<n>.bin for reference.py. With a third word: the largest relative difference over many random inputs.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cuda_runtime.h>
#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }
__global__ void sum(const float* x, float* total, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = i < n ? x[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(total, s[0]);
}
int main(int count, char** word) {
  int n = atoi(word[1]), inputs = atoi(word[2]);
  float *x = new float[n], *cx, *ctotal, total;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&ctotal, sizeof(float)));
  double worst = 0, worst_loop = 0, least = 1; long same = 0;
  for (int k = 0; k < inputs; k++) {
    double want = 0; float loop = 0, small = 5;
    for (int i = 0; i < n; i++) {
      x[i] = 1 + 4 * (rand() / (float)RAND_MAX);           // a loss between 1 and 5
      want += x[i];
      loop += x[i];
      if (x[i] < small) small = x[i];
    }
    CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
    CHECK(cudaMemset(ctotal, 0, sizeof(float)));
    sum<<<(n + 255) / 256, 256>>>(cx, ctotal, n);
    CHECK(cudaGetLastError());
    CHECK(cudaMemcpy(&total, ctotal, sizeof(float), cudaMemcpyDeviceToHost));
    double d = fabs(total - want) / want, dl = fabs(loop - want) / want;
    if (k == 0) {
      printf("n %d | 64-bit loop %.6f | 32-bit loop %.6f | kernel %.6f | first three %.6f %.6f %.6f\n", n, want, loop, total, x[0], x[1], x[2]);
      char name[40]; snprintf(name, 40, "loss_%d.bin", n); FILE* f = fopen(name, "wb"); fwrite(x, 4, n, f); fclose(f);
    }
    if (d > worst) worst = d; if (dl > worst_loop) worst_loop = dl; if (small / want < least) least = small / want; if (total == (float)want) same++;
  }
  printf("n %d | inputs %d | kernel: largest relative difference %.3g, equal to the rounded reference %ld | loop: %.3g | smallest number / sum: %.3g\n", n, inputs, worst, same, worst_loop, least);
}
