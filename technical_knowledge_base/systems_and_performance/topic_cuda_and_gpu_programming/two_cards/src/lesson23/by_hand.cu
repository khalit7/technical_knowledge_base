// Two cards add up their slopes without a library: first in the plainest way, through ordinary memory and with one core that adds; then with pinned memory, both cards at once, and a kernel that adds.
#include <cuda_runtime.h>
#include <stdio.h>
#include <stdlib.h>
#include <chrono>
#include <algorithm>
#define CHECK(call) do { cudaError_t e = (call); if (e != cudaSuccess) { printf("line %d: %s\n", __LINE__, cudaGetErrorString(e)); exit(1); } } while (0)

__global__ void add(float* a, const float* b, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) a[i] += b[i];
}

const int n = 3186944;                       // the slopes of the small GPT
const size_t bytes = n * sizeof(float);
float *x[2], *other[2], *h[2], *p[2], *start[2];   // for each card: its slopes, room for the other's; on the processor: ordinary, pinned, the numbers at first
cudaStream_t s[2];

void plain() {
  for (int card = 0; card < 2; card++) {     // both to the processor
    CHECK(cudaSetDevice(card));
    CHECK(cudaMemcpy(h[card], x[card], bytes, cudaMemcpyDeviceToHost));
  }
  for (int i = 0; i < n; i++) h[0][i] += h[1][i];
  for (int card = 0; card < 2; card++) {     // the sum to both
    CHECK(cudaSetDevice(card));
    CHECK(cudaMemcpy(x[card], h[0], bytes, cudaMemcpyHostToDevice));
  }
}

void wait() { for (int card = 0; card < 2; card++) CHECK(cudaStreamSynchronize(s[card])); }

void at_once() {
  for (int card = 0; card < 2; card++) {     // both send at the same time
    CHECK(cudaSetDevice(card));
    CHECK(cudaMemcpyAsync(p[card], x[card], bytes, cudaMemcpyDeviceToHost, s[card]));
  }
  wait();
  for (int card = 0; card < 2; card++) {     // both fetch the other's and add
    CHECK(cudaSetDevice(card));
    CHECK(cudaMemcpyAsync(other[card], p[1 - card], bytes, cudaMemcpyHostToDevice, s[card]));
    add<<<(n + 255) / 256, 256, 0, s[card]>>>(x[card], other[card], n);
    CHECK(cudaGetLastError());
  }
  wait();
}

double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
void fill() { for (int card = 0; card < 2; card++) { CHECK(cudaSetDevice(card)); CHECK(cudaMemcpy(x[card], start[card], bytes, cudaMemcpyHostToDevice)); CHECK(cudaDeviceSynchronize()); } }

void test(const char* name, void (*way)()) {
  fill(); way(); int wrong = 0;
  for (int card = 0; card < 2; card++) { CHECK(cudaSetDevice(card)); CHECK(cudaMemcpy(h[0], x[card], bytes, cudaMemcpyDeviceToHost)); for (int i = 0; i < n; i++) if (h[0][i] != start[0][i] + start[1][i]) wrong++; }
  double t[21]; for (int k = 0; k < 20; k++) way();
  for (int k = 0; k < 21; k++) { double a = now(); way(); t[k] = now() - a; }
  std::sort(t, t + 21); printf("%s | %.0f | wrong: %d of %d\n", name, t[10], wrong, 2 * n);
}

int main() {
  int there, back; CHECK(cudaDeviceCanAccessPeer(&there, 0, 1)); CHECK(cudaDeviceCanAccessPeer(&back, 1, 0)); printf("can card 0 read card 1's memory: %d, the other way: %d\n", there, back);
  for (int card = 0; card < 2; card++) {
    CHECK(cudaSetDevice(card)); CHECK(cudaMalloc(&x[card], bytes)); CHECK(cudaMalloc(&other[card], bytes)); CHECK(cudaMallocHost(&p[card], bytes)); CHECK(cudaStreamCreate(&s[card]));
    h[card] = new float[n]; start[card] = new float[n]; for (int i = 0; i < n; i++) start[card][i] = rand() % 1000 - 500;
  }
  test("plain", plain); test("at once", at_once);
  double t[21]; for (int k = 0; k < 21; k++) { double a = now(); for (int i = 0; i < n; i++) h[0][i] += h[1][i]; t[k] = now() - a; } std::sort(t, t + 21); printf("the loop alone | %.0f | %g\n", t[10], h[0][5]);
}
