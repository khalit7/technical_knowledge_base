#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// each number that is read says where the next one lies
__global__ void follow(const int* next, int* out, int start, int reads) {
  int place = start;
  for (int k = 0; k < reads; k++) place = next[place];
  out[0] = place;
}

// each turn needs the result of the turn before
__global__ void calculate(float* out, int times, float a) {
  float v = 1;
  for (int k = 0; k < times; k++) v = v * a + 0.5f;
  out[0] = v;
}

int main() {
  const int n = 268435456, count = 100000;            // 1.07 GB: far more than the L2 cache holds
  int* next = new int[n];
  for (int i = 0; i < n; i++) next[i] = (i + 123456789) % n;     // a long jump each time
  int *cnext, *cplace, place = 0;
  float* cv;
  CHECK(cudaMalloc(&cnext, n * sizeof(int)));
  CHECK(cudaMalloc(&cplace, sizeof(int)));
  CHECK(cudaMalloc(&cv, sizeof(float)));
  CHECK(cudaMemcpy(cnext, next, n * sizeof(int), cudaMemcpyHostToDevice));
  cudaEvent_t a, b, c;
  CHECK(cudaEventCreate(&a));
  CHECK(cudaEventCreate(&b));
  CHECK(cudaEventCreate(&c));

  float read[41], calc[41];
  for (int k = 0; k < 41; k++) {                      // 20 times to warm up, 21 that count
    CHECK(cudaEventRecord(a));
    follow<<<1, 1>>>(cnext, cplace, place, count);    // one thread block with one thread
    CHECK(cudaEventRecord(b));
    calculate<<<1, 1>>>(cv, count, 0.99f);
    CHECK(cudaEventRecord(c));
    CHECK(cudaGetLastError());
    CHECK(cudaEventSynchronize(c));
    CHECK(cudaEventElapsedTime(&read[k], a, b));
    CHECK(cudaEventElapsedTime(&calc[k], b, c));
    CHECK(cudaMemcpy(&place, cplace, sizeof(int), cudaMemcpyDeviceToHost));    // go on from here
  }
  std::sort(read + 20, read + 41);
  std::sort(calc + 20, calc + 41);
  long long right = 41LL * count * 123456789 % n;
  printf("%d reads:            %8.0f us, last place %s\n", count, read[30] * 1000, place == right ? "right" : "WRONG");
  printf("%d turns of the sum: %8.0f us\n", count, calc[30] * 1000);
  CHECK(cudaFree(cnext));
  CHECK(cudaFree(cplace));
  CHECK(cudaFree(cv));
  delete[] next;
}
