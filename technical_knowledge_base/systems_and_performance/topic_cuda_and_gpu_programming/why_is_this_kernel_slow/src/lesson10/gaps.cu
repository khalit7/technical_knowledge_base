#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

const int n = 2097152;      // numbers in one batch

// stands for a model: 65,536 steps for each number
__global__ void model(const float* x, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  float v = x[i];
  for (int k = 0; k < 65536; k++) v = v * 0.99f + 0.01f;
  y[i] = v;
}

// the processor makes the next batch
void prepare(float* batch, int number) {
  for (int i = 0; i < n; i++) batch[i] = (i * 7 + number) % 1000 * 0.001f;
}

// the time on the processor's clock, in microseconds
double now() {
  return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

int main() {
  float *batch = new float[n], *x, *y;
  CHECK(cudaMalloc(&x, n * sizeof(float)));
  CHECK(cudaMalloc(&y, n * sizeof(float)));

  for (int cured = 0; cured < 2; cured++) {
    double start = 0;
    prepare(batch, 0);
    for (int number = 0; number < 110; number++) {
      if (number == 10) start = now();           // the first 10 batches warm up
      if (!cured) prepare(batch, number);        // slow: the card has nothing to do meanwhile
      CHECK(cudaMemcpy(x, batch, n * sizeof(float), cudaMemcpyHostToDevice));
      model<<<n / 256, 256>>>(x, y);
      CHECK(cudaGetLastError());
      if (cured) prepare(batch, number + 1);     // cured: the next batch, while the card works
      CHECK(cudaDeviceSynchronize());
    }
    printf("%s: %.0f us for each batch\n", cured ? "prepare while the card works" : "prepare, then launch", (now() - start) / 100);
  }
}
