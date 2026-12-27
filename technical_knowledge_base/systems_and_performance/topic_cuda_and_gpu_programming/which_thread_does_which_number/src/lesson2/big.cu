// Section 8: 3,000,000,000 numbers of one byte. What three spellings of the index give for chosen threads, and what a kernel with an int index does.   usage: big note | int | long | second | mixed | int_n
#include <cstring>
#include "../../../src/world/kit.h"
__global__ void note(long long* out, const int* tb, const int* th, int k, size_t n) {      // every thread that is on the list writes down its indices
  for (int j = 0; j < k; j++) if (blockIdx.x == tb[j] && threadIdx.x == th[j]) {
    int i = blockIdx.x * blockDim.x + threadIdx.x; size_t late = (size_t)(blockIdx.x * blockDim.x + threadIdx.x), right = (size_t)blockIdx.x * blockDim.x + threadIdx.x;
    long long* o = out + 6 * j; o[0] = right; o[1] = i; o[2] = i < (long long)n; o[3] = late; o[4] = right < n; o[5] = sizeof(size_t); }
}
__global__ void ones_int(char* y, long long n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = 1;
}
__global__ void ones_long(char* y, long long n) {
  long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = 1;
}
__global__ void ones_second(char* y, long long n) {
  long long i = blockIdx.x * (long long)blockDim.x + threadIdx.x;
  if (i < n) y[i] = 1;
}
__global__ void ones_mixed(char* y, size_t n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = 1;
}
__global__ void ones_int_n(char* y, int n) {
  long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = 1;
}
__global__ void add_nothing() {}
int main(int argc, char** argv) {
  if (!strcmp(argv[1], "limits")) { for (int k : {65535, 65536}) { add_nothing<<<dim3(1, k), dim3(1, 1)>>>(); printf("%d thread blocks in .y: %s\n", k, cudaGetErrorString(cudaGetLastError())); } return 0; }
  const size_t n = 3000000000; const int blocks = (n + 255) / 256;
  if (!strcmp(argv[1], "note")) {
    std::vector<int> tb = {8388607, 8388608, 8388608, 11718749, 16777216}, th = {255, 0, 5, 191, 7}; int k = tb.size(); long long* o = on_card<long long>(6 * k);
    note<<<16777217, 256>>>(o, to_card(tb), to_card(th), k, n); LAUNCHED(); auto h = to_host(o, 6 * k);
    printf("blocks for n: %d\n", blocks); for (int j = 0; j < k; j++) printf("thread block %d thread %d: right %lld | int %lld passes i < n: %lld | size_t too late %lld | right passes %lld | size_t has %lld bytes\n", tb[j], th[j], h[6*j], h[6*j+1], h[6*j+2], h[6*j+3], h[6*j+4], h[6*j+5]);
    cudaDeviceProp p; CHECK(cudaGetDeviceProperties(&p, 0)); printf("grid at most %d x %d x %d, thread block at most %d x %d x %d and %d threads\n", p.maxGridSize[0], p.maxGridSize[1], p.maxGridSize[2], p.maxThreadsDim[0], p.maxThreadsDim[1], p.maxThreadsDim[2], p.maxThreadsPerBlock); return 0; }
  char* y; CHECK(cudaMalloc(&y, n)); CHECK(cudaMemset(y, 0, n));
  const char* w = argv[1];
  if (!strcmp(w, "int")) ones_int<<<blocks, 256>>>(y, n); if (!strcmp(w, "long")) ones_long<<<blocks, 256>>>(y, n); if (!strcmp(w, "second")) ones_second<<<blocks, 256>>>(y, n); if (!strcmp(w, "mixed")) ones_mixed<<<blocks, 256>>>(y, n); if (!strcmp(w, "int_n")) ones_int_n<<<blocks, 256>>>(y, (int)n);
  printf("asked after the launch: %s\n", cudaGetErrorString(cudaGetLastError()));
  printf("waiting for the kernel: %s\n", cudaGetErrorString(cudaDeviceSynchronize()));
  std::vector<char> h(n); cudaError_t e = cudaMemcpy(h.data(), y, n, cudaMemcpyDeviceToHost); if (e != cudaSuccess) { printf("copy back: %s\n", cudaGetErrorString(e)); return 1; }
  size_t untouched = 0, first = n; for (size_t i = 0; i < n; i++) if (!h[i]) { untouched++; if (first == n) first = i; } printf("untouched: %zu of %zu, the first is number %zu\n", untouched, n, first);
}
