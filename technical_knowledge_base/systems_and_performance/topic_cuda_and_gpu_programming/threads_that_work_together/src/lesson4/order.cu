// The closed box of section 8: the += between two thread blocks (section 6, 512 losses), as it is and when block 1 waits until block 0 has written. usage: order
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); }

// WRONG on purpose: += between thread blocks, and with wait = 1 a thread block that waits for another
__global__ void two_blocks(const float* loss, float* sum, int wait) {
  __shared__ float s[256];
  int t = threadIdx.x;
  s[t] = loss[blockIdx.x * 256 + t];
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) {
    if (wait && blockIdx.x == 1) {
      while (atomicAdd(&sum[0], 0.0f) == 0) { }
    }
    sum[0] += s[0];
  }
}

int main() {
  float loss[512], right = 0, back, *closs, *csum;
  for (int i = 0; i < 512; i++) { loss[i] = i * 7 % 23 * 0.25f; right += loss[i]; }
  CHECK(cudaMalloc(&closs, sizeof(loss))); CHECK(cudaMalloc(&csum, 4)); CHECK(cudaMemcpy(closs, loss, sizeof(loss), cudaMemcpyHostToDevice));
  for (int wait = 0; wait < 2; wait++) {
    printf("%s, right %.2f:", wait ? "block 1 waits until block 0 has written" : "no waiting", right);
    for (int r = 0; r < 10; r++) { CHECK(cudaMemset(csum, 0, 4)); two_blocks<<<2, 256>>>(closs, csum, wait); CHECK(cudaGetLastError()); CHECK(cudaMemcpy(&back, csum, 4, cudaMemcpyDeviceToHost)); printf(" %.2f", back); }
    printf("\n");
  }
}
