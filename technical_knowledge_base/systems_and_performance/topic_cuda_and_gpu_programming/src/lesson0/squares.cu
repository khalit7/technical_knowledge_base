// One million squares, first with a loop on the processor, then with a kernel on the card.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cuda_runtime.h>

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;      // my number
  if (i < n) y[i] = x[i] * x[i];                      // my one calculation
}

void loop(const float* x, float* y, int n) {
  for (int i = 0; i < n; i++) y[i] = x[i] * x[i];
}

double now() {                                        // the processor's clock, in microseconds
  return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

void line(const char* what, std::vector<double> t) {  // many runs: the one in the middle counts
  std::sort(t.begin(), t.end());
  printf("%-34s %8.2f us\n", what, t[t.size() / 2]);
}

int main(int count, char** words) {
  int n = count > 1 ? atoi(words[1]) : 1000000;       // how many numbers
  int bytes = n * 4;                                  // one number is 4 bytes
  int blocks = (n + 255) / 256;                       // groups of 256 threads, rounded up
  std::vector<float> x(n), y(n), z(n);
  for (int i = 0; i < n; i++) x[i] = (i % 2001 - 1000) / 500.0f;

  float *cx, *cy;                                     // two places in the card's memory
  cudaMalloc(&cx, bytes);
  cudaMalloc(&cy, bytes);
  cudaMemcpy(cx, x.data(), bytes, cudaMemcpyHostToDevice);

  const int runs = 101;
  std::vector<double> on_processor, on_card, whole, there, kernel, back;
  for (int r = 0; r < runs; r++) {                    // 1. the loop
    double t = now();
    loop(x.data(), y.data(), n);
    on_processor.push_back(now() - t);
  }

  cudaEvent_t a, b;                                   // two marks that hold the card's own time
  cudaEventCreate(&a);
  cudaEventCreate(&b);
  for (int r = 0; r < 1000; r++) square<<<blocks, 256>>>(cx, cy, n);     // warm up
  for (int r = 0; r < runs; r++) {                    // 2. the kernel, numbers already on the card
    float ms;
    cudaEventRecord(a);
    square<<<blocks, 256>>>(cx, cy, n);
    cudaEventRecord(b);
    cudaEventSynchronize(b);
    cudaEventElapsedTime(&ms, a, b);
    on_card.push_back(ms * 1000);
  }

  for (int r = 0; r < runs; r++) {                    // 3. copy there, kernel, copy back
    double t = now();
    cudaMemcpy(cx, x.data(), bytes, cudaMemcpyHostToDevice);
    square<<<blocks, 256>>>(cx, cy, n);
    cudaMemcpy(z.data(), cy, bytes, cudaMemcpyDeviceToHost);
    whole.push_back(now() - t);
  }

  for (int r = 0; r < runs; r++) {                    // 4. the same, waiting after each part
    double t0 = now();
    cudaMemcpy(cx, x.data(), bytes, cudaMemcpyHostToDevice);
    cudaDeviceSynchronize();
    double t1 = now();
    square<<<blocks, 256>>>(cx, cy, n);
    cudaDeviceSynchronize();
    double t2 = now();
    cudaMemcpy(z.data(), cy, bytes, cudaMemcpyDeviceToHost);
    double t3 = now();
    there.push_back(t1 - t0);
    kernel.push_back(t2 - t1);
    back.push_back(t3 - t2);
  }

  if (cudaGetLastError() != cudaSuccess) { printf("the card reports an error\n"); return 1; }
  int wrong = 0;
  for (int i = 0; i < n; i++) if (y[i] != z[i]) wrong++;
  printf("%d numbers, %d threads, wrong squares: %d\n", n, blocks * 256, wrong);
  line("loop on the processor", on_processor);
  line("kernel, numbers already on the card", on_card);
  line("copy there, kernel, copy back", whole);
  line("  copy there, waited for", there);
  line("  kernel, waited for", kernel);
  line("  copy back", back);
}
