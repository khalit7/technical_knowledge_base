// Lesson 10, the runs that are not in three.cu.   cases sort | barrier | sizes | steps | busy
#include "three_kernels.h"
#include <chrono>
#include <cstring>
__global__ void nothing() {}
__global__ void one_thread(float* y, int steps) { float v = y[0]; for (int k = 0; k < steps; k++) v = v * 0.99f + 0.01f; y[0] = v; }
// A's two ways of reading, followed by `steps` steps of calculating
__global__ void read_and_work(const float* x, float* y, int stride, int steps) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; float v = x[(size_t)i * stride];
  for (int k = 0; k < steps; k++) v = v * 0.99f + 0.01f;
  y[i] = v;
}
template <class F> double middle(F go) {
  cudaEvent_t a, b; CHECK(cudaEventCreate(&a)); CHECK(cudaEventCreate(&b)); float t[121];
  for (int r = 0; r < 121; r++) { CHECK(cudaEventRecord(a)); go(); CHECK(cudaEventRecord(b)); CHECK(cudaEventSynchronize(b)); CHECK(cudaEventElapsedTime(&t[r], a, b)); }
  CHECK(cudaGetLastError()); std::sort(t + 100, t + 121); return t[110] * 1000;
}
int main(int c, char** v) {
  const char* what = v[1]; float *host = new float[(size_t)n * fields], *table, *x, *z, *y;
  for (size_t i = 0; i < (size_t)n * fields; i++) host[i] = i % 1000 * 0.25f;
  CHECK(cudaMalloc(&table, (size_t)n * fields * 4)); CHECK(cudaMalloc(&x, n * 4L)); CHECK(cudaMalloc(&z, n * 4L)); CHECK(cudaMalloc(&y, n * 4L));
  CHECK(cudaMemcpy(table, host, (size_t)n * fields * 4, cudaMemcpyHostToDevice));
  for (int i = 0; i < n; i++) host[i] = i % 1000 * 0.002f - 1;
  CHECK(cudaMemcpy(x, host, n * 4L, cudaMemcpyHostToDevice));
  float* sorted; CHECK(cudaMalloc(&sorted, n * 4L)); std::sort(host, host + n); CHECK(cudaMemcpy(sorted, host, n * 4L, cudaMemcpyHostToDevice));
  for (int i = 0; i < n; i++) host[i] = i % 32 == 7 ? 33.5f : 1.08f;
  CHECK(cudaMemcpy(z, host, n * 4L, cudaMemcpyHostToDevice));
  if (!strcmp(what, "sort")) {
    float* st = new float[(size_t)n * fields]; for (size_t i = 0; i < (size_t)n * fields; i++) st[i] = (i / fields) * 1e-6f;   // the rows in the order of their first number
    float* ct; CHECK(cudaMalloc(&ct, (size_t)n * fields * 4)); CHECK(cudaMemcpy(ct, st, (size_t)n * fields * 4, cudaMemcpyHostToDevice));
    printf("A | as it was | %.0f\n", middle([&] { a_slow<<<n / 512, 512>>>(table, y); }));
    printf("A | sorted | %.0f\n", middle([&] { a_slow<<<n / 512, 512>>>(ct, y); }));
    printf("B | as it was | %.0f\n", middle([&] { b_slow<<<n / 512, 512>>>(x, y); }));
    printf("B | sorted | %.0f\n", middle([&] { b_slow<<<n / 512, 512>>>(sorted, y); }));
  }
  if (!strcmp(what, "barrier")) for (int s : {512, 256, 128}) printf("B with its barrier | %d threads in a block | %.0f\n", s, middle([&] { b_slow<<<n / s, s>>>(x, y); }));
  if (!strcmp(what, "sizes")) for (int m : {102400, 1024000, 10240000, 67108864}) {
    printf("%d | nothing %.1f", m, middle([&] { nothing<<<m / 512, 512>>>(); }));
    printf(" | table %.1f", middle([&] { a_slow<<<m / 512, 512>>>(table, y); }));
    printf(" | own array %.1f\n", middle([&] { a_cured<<<m / 512, 512>>>(x, y); }));
  }
  if (!strcmp(what, "steps")) for (int s : {0, 256, 1024, 4096}) {
    printf("%d steps | table %.0f", s, middle([&] { read_and_work<<<n / 512, 512>>>(table, y, fields, s); }));
    printf(" | own array %.0f\n", middle([&] { read_and_work<<<n / 512, 512>>>(x, y, 1, s); }));
  }
  if (!strcmp(what, "busy")) {                   // 2 s of work, then nvidia-smi's answer while the queue is still full
    const char* who[6] = {"A", "B", "C", "A cured", "B cured", "one thread"};
    for (int w = 0; w < 6; w++) {
      auto go = [&] {
        if (w == 0) a_slow<<<n / 512, 512>>>(table, y);
        if (w == 1) b_slow<<<n / 512, 512>>>(x, y);
        if (w == 2) c_slow<<<n / 512, 512>>>(z, y);
        if (w == 3) a_cured<<<n / 512, 512>>>(x, y);
        if (w == 4) b_cured<<<n / 512, 512>>>(x, y);
        if (w == 5) one_thread<<<1, 1>>>(y, 3000000);
      };
      auto t0 = std::chrono::steady_clock::now();
      while (std::chrono::steady_clock::now() - t0 < std::chrono::milliseconds(2200)) { for (int r = 0; r < 20; r++) go(); CHECK(cudaDeviceSynchronize()); }
      for (int r = 0; r < (w == 5 ? 20 : w > 2 ? 900 : 400); r++) go();
      printf("%s | ", who[w]); fflush(stdout);
      if (system("nvidia-smi -i 0 --query-gpu=utilization.gpu,power.draw,clocks.sm --format=csv,noheader")) return 1;
      CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize());
    }
  }
}
