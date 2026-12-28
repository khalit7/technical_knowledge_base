// Programs that may never end: start them only with a time limit (timeout 5 ./hang ...), on a card that does not draw your screen. usage: hang arms|cured|quarter|fourth|chain <thread blocks>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); }

// WRONG on purpose: a barrier in each arm of an if
__global__ void sum_and_difference(const float* loss, float* out) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  if (t % 2 == 0) {
    s[t] = loss[i];
    __syncthreads();
    out[i] = s[t] + s[t + 1];
  } else {
    s[t] = loss[i];
    __syncthreads();
    out[i] = s[t] - s[t - 1];
  }
}
// cured: one barrier, in front of the if, for everybody
__global__ void sum_and_difference_cured(const float* loss, float* out) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = loss[i];
  __syncthreads();
  if (t % 2 == 0) {
    out[i] = s[t] + s[t + 1];
  } else {
    out[i] = s[t] - s[t - 1];
  }
}
// WRONG on purpose: a barrier that only some threads reach
__global__ void sum_of_quarters(const float* loss, float* out) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = loss[i];
  if (t < 64) {
    __syncthreads();
    out[i] = s[t] + s[t + 64];
  }
}
// WRONG on purpose: the same, but the threads that wait are spread over all warps
__global__ void every_fourth(const float* loss, float* out) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = loss[i];
  if (t % 4 == 0) {
    __syncthreads();
    out[i] = s[t] + s[t + 1];
  }
}
// WRONG on purpose: each thread block waits for the next one
__global__ void wait_for_next(int* done, int blocks) {
  int b = blockIdx.x;
  if (threadIdx.x == 0) {
    if (b + 1 < blocks) {
      while (atomicAdd(&done[b + 1], 0) == 0) { }
    }
    atomicAdd(&done[b], 1);
  }
  __syncthreads();
}

int main(int argc, char** argv) {
  const char* what = argv[1]; int blocks = atoi(argv[2]), n = blocks * 256;
  float *loss = new float[n], *out = new float[n], *closs, *cout; int* done;
  for (int i = 0; i < n; i++) loss[i] = i * 7LL % 23 * 0.25f;
  CHECK(cudaMalloc(&closs, n * sizeof(float))); CHECK(cudaMalloc(&cout, n * sizeof(float))); CHECK(cudaMalloc(&done, blocks * sizeof(int)));
  CHECK(cudaMemcpy(closs, loss, n * sizeof(float), cudaMemcpyHostToDevice)); CHECK(cudaMemset(done, 0, blocks * sizeof(int)));
  if (!strcmp(what, "arms")) sum_and_difference<<<blocks, 256>>>(closs, cout);
  if (!strcmp(what, "cured")) sum_and_difference_cured<<<blocks, 256>>>(closs, cout);
  if (!strcmp(what, "quarter")) sum_of_quarters<<<blocks, 256>>>(closs, cout);
  if (!strcmp(what, "fourth")) every_fourth<<<blocks, 256>>>(closs, cout);
  if (!strcmp(what, "chain")) wait_for_next<<<blocks, 256>>>(done, blocks);
  CHECK(cudaGetLastError());
  printf("launched %d thread blocks\n", blocks); fflush(stdout);
  CHECK(cudaDeviceSynchronize());
  if (strcmp(what, "chain")) {
    CHECK(cudaMemcpy(out, cout, n * sizeof(float), cudaMemcpyDeviceToHost)); int w = 0;
    int m = 0, quarter = !strcmp(what, "quarter"), fourth = !strcmp(what, "fourth");
    for (int i = 0; i < n; i++) {
      if (quarter ? i % 256 >= 64 : fourth ? i % 4 != 0 : 0) continue;   // these threads write nothing
      w += out[i] != (quarter ? loss[i] + loss[i + 64] : i % 2 ? loss[i] - loss[i - 1] : loss[i] + loss[i + 1]); m++;
    }
    printf("wrong: %d of %d\n", w, m);
  }
  printf("finished\n");
}
