// Lesson 21, section 2: how long does a call keep the processor while a kernel of about 10 ms runs? Median of 21, all orders in the default stream unless a stream is named.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cuda_runtime.h>
#define CHECK(call) do { if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); } } while (0)
__global__ void work(const float* x, float* y, float a, int turns) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  float v = x[i];
  for (int k = 0; k < turns; k++) v = a - v;
  y[i] = v;
}
double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
int main() {
  const int n = 16777216; const size_t bytes = 4L * n;
  float *x, *y, *z, *pinned, *normal = (float*)malloc(bytes); memset(normal, 0, bytes);
  CHECK(cudaMalloc(&x, bytes)); CHECK(cudaMalloc(&y, bytes)); CHECK(cudaMalloc(&z, bytes)); CHECK(cudaMallocHost(&pinned, bytes)); memset(pinned, 0, bytes);
  cudaStream_t other; CHECK(cudaStreamCreateWithFlags(&other, cudaStreamNonBlocking)); cudaEvent_t mark; CHECK(cudaEventCreate(&mark));
  auto busy = [&] { work<<<n / 256, 256>>>(x, y, 17, 32000); CHECK(cudaGetLastError()); };
  busy(); CHECK(cudaDeviceSynchronize());
  { double t[5]; for (double& q : t) { double s = now(); busy(); CHECK(cudaDeviceSynchronize()); q = now() - s; } std::sort(t, t + 5); printf("the kernel | %.0f\n", t[2]); }
  void *a = nullptr, *b = nullptr;
  auto row = [&](const char* name, auto before, auto call, auto after) {
    double t[21];
    for (double& q : t) { before(); CHECK(cudaDeviceSynchronize()); busy(); double s = now(); call(); q = now() - s; CHECK(cudaDeviceSynchronize()); after(); }
    std::sort(t, t + 21); printf("%s | %.1f\n", name, t[10]); };
  auto no = [] {};
  row("launch of a second kernel", no, [&] { work<<<4, 256>>>(x, z, 17, 2); }, no);
  row("cudaMemcpyAsync to the card, pinned, 67108864 bytes", no, [&] { CHECK(cudaMemcpyAsync(z, pinned, bytes, cudaMemcpyHostToDevice, 0)); }, no);
  row("cudaMemcpyAsync back, pinned, 67108864 bytes", no, [&] { CHECK(cudaMemcpyAsync(pinned, z, bytes, cudaMemcpyDeviceToHost, 0)); }, no);
  for (size_t s : {(size_t)4096, (size_t)65536, (size_t)1000000, (size_t)2000000, (size_t)4000000, bytes}) { char m[99];
    snprintf(m, 99, "cudaMemcpyAsync to the card, ordinary, %zu bytes", s); row(m, no, [&] { CHECK(cudaMemcpyAsync(z, normal, s, cudaMemcpyHostToDevice, 0)); }, no);
    snprintf(m, 99, "cudaMemcpyAsync back, ordinary, %zu bytes", s); row(m, no, [&] { CHECK(cudaMemcpyAsync(normal, z, s, cudaMemcpyDeviceToHost, 0)); }, no);
    snprintf(m, 99, "cudaMemcpy to the card, ordinary, %zu bytes", s); row(m, no, [&] { CHECK(cudaMemcpy(z, normal, s, cudaMemcpyHostToDevice)); }, no);
    snprintf(m, 99, "cudaMemcpy to the card, pinned, %zu bytes", s); row(m, no, [&] { CHECK(cudaMemcpy(z, pinned, s, cudaMemcpyHostToDevice)); }, no);
    snprintf(m, 99, "cudaMemcpy back, ordinary, %zu bytes", s); row(m, no, [&] { CHECK(cudaMemcpy(normal, z, s, cudaMemcpyDeviceToHost)); }, no); }
  row("cudaMemcpy on the card, 67108864 bytes", no, [&] { CHECK(cudaMemcpy(z, x, bytes, cudaMemcpyDeviceToDevice)); }, no);
  row("cudaMemset on the card, 67108864 bytes", no, [&] { CHECK(cudaMemset(z, 0, bytes)); }, no);
  row("cudaMalloc, 67108864 bytes", no, [&] { CHECK(cudaMalloc(&a, bytes)); }, [&] { CHECK(cudaFree(a)); });
  row("cudaFree, 67108864 bytes", [&] { CHECK(cudaMalloc(&a, bytes)); }, [&] { CHECK(cudaFree(a)); }, no);
  row("cudaMallocHost, 67108864 bytes", no, [&] { CHECK(cudaMallocHost(&b, bytes)); }, [&] { CHECK(cudaFreeHost(b)); });
  row("cudaFreeHost, 67108864 bytes", [&] { CHECK(cudaMallocHost(&b, bytes)); }, [&] { CHECK(cudaFreeHost(b)); }, no);
  row("cudaStreamCreate", no, [&] { cudaStream_t q; CHECK(cudaStreamCreate(&q)); CHECK(cudaStreamDestroy(q)); }, no);
  row("cudaEventRecord", no, [&] { CHECK(cudaEventRecord(mark)); }, no);
  row("cudaStreamWaitEvent", no, [&] { CHECK(cudaEventRecord(mark)); double s = now(); CHECK(cudaStreamWaitEvent(other, mark)); }, no);
  row("cudaEventSynchronize", no, [&] { CHECK(cudaEventRecord(mark)); CHECK(cudaEventSynchronize(mark)); }, no);
  // the price of pinned memory, nothing else running
  auto quiet = [&](const char* name, auto call, auto after) { double t[21]; for (double& q : t) { CHECK(cudaDeviceSynchronize()); double s = now(); call(); q = now() - s; after(); } std::sort(t, t + 21); printf("quiet: %s | %.1f\n", name, t[10]); };
  quiet("cudaMallocHost, 67108864 bytes", [&] { CHECK(cudaMallocHost(&b, bytes)); }, [&] { CHECK(cudaFreeHost(b)); });
  quiet("copy there, ordinary", [&] { CHECK(cudaMemcpy(z, normal, bytes, cudaMemcpyHostToDevice)); CHECK(cudaDeviceSynchronize()); }, no);
  quiet("copy there, pinned", [&] { CHECK(cudaMemcpy(z, pinned, bytes, cudaMemcpyHostToDevice)); CHECK(cudaDeviceSynchronize()); }, no);
  quiet("copy back, ordinary", [&] { CHECK(cudaMemcpy(normal, z, bytes, cudaMemcpyDeviceToHost)); }, no);
  quiet("copy back, pinned", [&] { CHECK(cudaMemcpy(pinned, z, bytes, cudaMemcpyDeviceToHost)); }, no);
  quiet("one core copies ordinary to pinned", [&] { memcpy(pinned, normal, bytes); }, no);
  for (size_t s : {(size_t)4096, (size_t)1000000, bytes}) { char m[99]; snprintf(m, 99, "cudaMemcpy to the card, ordinary, the call alone, %zu bytes", s); quiet(m, [&] { CHECK(cudaMemcpy(z, normal, s, cudaMemcpyHostToDevice)); }, no);
    snprintf(m, 99, "cudaMemcpy to the card, pinned, the call alone, %zu bytes", s); quiet(m, [&] { CHECK(cudaMemcpy(z, pinned, s, cudaMemcpyHostToDevice)); }, no);
    snprintf(m, 99, "copy there, ordinary, %zu bytes", s); quiet(m, [&] { CHECK(cudaMemcpy(z, normal, s, cudaMemcpyHostToDevice)); CHECK(cudaDeviceSynchronize()); }, no);
    snprintf(m, 99, "copy there, pinned, %zu bytes", s); quiet(m, [&] { CHECK(cudaMemcpy(z, pinned, s, cudaMemcpyHostToDevice)); CHECK(cudaDeviceSynchronize()); }, no); }
}
