// Lesson 3: every other kernel and count of the page. Usage: cases <group> [once]; "once": one launch of each, for the profiler. One line per case: name | microseconds (median of 21, stopwatch with cudaDeviceSynchronize, after 0.15 s of warming up) | wrong results
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); }

__global__ void arms(const float* x, float* y, int n, int steps_a, int steps_b) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    if (v > 0) {
      for (int k = 0; k < steps_a; k++) v = v * 0.99f + 0.01f;   // arm A
    } else {
      for (int k = 0; k < steps_b; k++) v = v * 0.98f - 0.03f;   // arm B
    }
    y[i] = v;
  }
}
// three ways to write ReLU
__global__ void relu_two_writes(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    if (x[i] > 0) y[i] = x[i];
    else y[i] = 0;
  }
}
__global__ void relu_one_write(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    if (v < 0) v = 0;
    y[i] = v;
  }
}
__global__ void relu_choice(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] > 0 ? x[i] : 0;
}
__global__ void copy(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i];
}
// arms of K multiply-and-adds each, K known when the program is built: when does nvcc leave the jump out?
template <int K> __global__ void short_arms(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    if (v > 0) { for (int k = 0; k < K; k++) v = v * 0.99f + 0.01f; }
    else { for (int k = 0; k < K; k++) v = v * 0.98f - 0.03f; }
    y[i] = v;
  }
}
// a loop of another length in each thread
__global__ void own_length(const float* x, const int* steps, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    for (int k = 0; k < steps[i]; k++) v = v * 0.9999f + 0.0001f;
    y[i] = v;
  }
}
// section 6: every kernel with the same unrolling. #pragma unroll 16 asks nvcc to write 16 steps behind one jump back; without it nvcc 13.2 takes 4 for arms and 16 for do_both, and the comparison would show that, too
__global__ void plain_if(const float* x, float* y, int n, int steps) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    if (v > 0) {
      #pragma unroll 16
      for (int k = 0; k < steps; k++) v = v * 0.99f + 0.01f;
    } else {
      #pragma unroll 16
      for (int k = 0; k < steps; k++) v = v * 0.98f - 0.03f;
    }
    y[i] = v;
  }
}
__global__ void choose_numbers(const float* x, float* y, int n, int steps) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    float a = v > 0 ? 0.99f : 0.98f;
    float b = v > 0 ? 0.01f : -0.03f;
    #pragma unroll 16
    for (int k = 0; k < steps; k++) v = v * a + b;
    y[i] = v;
  }
}
__global__ void do_both(const float* x, float* y, int n, int steps) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float a = x[i], b = x[i];
    #pragma unroll 16
    for (int k = 0; k < steps; k++) {
      a = a * 0.99f + 0.01f;
      b = b * 0.98f - 0.03f;
    }
    y[i] = x[i] > 0 ? a : b;
  }
}
// one arm each, for an array in two parts: two launches
__global__ void only_a(const float* x, float* y, int n, int steps) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    #pragma unroll 16
    for (int k = 0; k < steps; k++) v = v * 0.99f + 0.01f;
    y[i] = v;
  }
}
__global__ void only_b(const float* x, float* y, int n, int steps) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    #pragma unroll 16
    for (int k = 0; k < steps; k++) v = v * 0.98f - 0.03f;
    y[i] = v;
  }
}

double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
bool once = false; float *cx, *cy; int n; std::vector<float> x, y;
void put() { CHECK(cudaMemcpy(cx, x.data(), n * sizeof(float), cudaMemcpyHostToDevice)); }
template <class L, class W> void run(const char* name, L launch, W want) {
  CHECK(cudaMemset(cy, 0xff, n * sizeof(float))); double us = 0;
  if (once) { launch(); CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize()); }
  else {
    double t0 = now(); while (now() - t0 < 150000) { launch(); CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize()); }
    std::vector<double> t; for (int r = 0; r < 21; r++) { double a = now(); launch(); CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize()); t.push_back(now() - a); }
    std::sort(t.begin(), t.end()); us = t[10];
  }
  CHECK(cudaMemcpy(y.data(), cy, n * sizeof(float), cudaMemcpyDeviceToHost)); long wrong = 0;
  for (int i = 0; i < n; i++) if (!(std::fabs(y[i] - want(i)) <= 1e-5f)) wrong++;
  printf("%s | %.1f | %ld\n", name, us, wrong); fflush(stdout);
}
float after(float v, int steps, bool a) { for (int k = 0; k < steps; k++) v = a ? v * 0.99f + 0.01f : v * 0.98f - 0.03f; return v; }
// the sign of number i for a pattern: g > 0: g neighbours alike; 0: all plus; -1: all minus; -2: one plus in 32; -3: by chance
bool plus(int g, int i) { if (g > 0) return i / g % 2 == 0; if (g == 0) return true; if (g == -1) return false; if (g == -2) return i % 32 == 0; unsigned h = i; h ^= h >> 16; h *= 0x45d9f3bu; h ^= h >> 16; h *= 0x45d9f3bu; h ^= h >> 16; return h & 1; }
void fill(int g) { for (int i = 0; i < n; i++) x[i] = plus(g, i) ? 0.5f : -0.5f; put(); }
template <int K> void shorts() { for (int g : {1, 0, -1}) { fill(g); char s[80]; snprintf(s, 80, "short arms %d, pattern %d", K, g); float a = after(.5f, K, true), b = after(-.5f, K, false); run(s, [=] { short_arms<K><<<n / 256, 256>>>(cx, cy, n); }, [=](int i) { return x[i] > 0 ? a : b; }); } }

int main(int argc, char** argv) {
  const char* what = argv[1]; once = argc > 2; n = !strcmp(what, "grid") || !strcmp(what, "short") ? 1 << 24 : 1 << 26;
  x.resize(n); y.resize(n); CHECK(cudaMalloc(&cx, n * sizeof(float))); CHECK(cudaMalloc(&cy, n * sizeof(float)));
  char s[120]; int B = n / 256;
  if (!strcmp(what, "bill")) for (int g : {1, 2, 4, 8, 16, 32, 64, 128, 0, -1}) { fill(g); float a = after(.5f, 500, true), b = after(-.5f, 500, false); snprintf(s, 120, "in a row %d", g); run(s, [=] { arms<<<B, 256>>>(cx, cy, n, 500, 500); }, [=](int i) { return x[i] > 0 ? a : b; }); }
  if (!strcmp(what, "grid")) for (int g : {1, 16, 32, 128, -2, -3}) { fill(g); for (int p : {100, 500, 1000}) for (int q : {100, 500, 1000}) { float a = after(.5f, p, true), b = after(-.5f, q, false); snprintf(s, 120, "grid %d %d %d", g, p, q); run(s, [=] { arms<<<B, 256>>>(cx, cy, n, p, q); }, [=](int i) { return x[i] > 0 ? a : b; }); } }
  if (!strcmp(what, "relu")) {
    fill(1); auto want = [](int i) { return x[i] > 0 ? x[i] : 0; };
    run("relu, two writes", [=] { relu_two_writes<<<B, 256>>>(cx, cy, n); }, want); run("relu, one write", [=] { relu_one_write<<<B, 256>>>(cx, cy, n); }, want); run("relu, choice", [=] { relu_choice<<<B, 256>>>(cx, cy, n); }, want);
    run("copy only", [=] { copy<<<B, 256>>>(cx, cy, n); }, [](int i) { return x[i]; });
  }
  if (!strcmp(what, "short")) { shorts<1>(); shorts<2>(); shorts<3>(); shorts<4>(); shorts<5>(); shorts<6>(); shorts<7>(); shorts<8>(); shorts<10>(); shorts<12>(); shorts<16>(); shorts<20>(); shorts<32>(); }
  if (!strcmp(what, "loops")) {
    fill(0); std::vector<int> k(n); int* ck; CHECK(cudaMalloc(&ck, n * sizeof(int)));
    auto end = [](int steps) { float v = .5f; for (int k = 0; k < steps; k++) v = fmaf(v, 0.9999f, 0.0001f); return v; };
    const int LONG = 10000, SHORT = 1000; float a1 = end(SHORT), a2 = end(LONG);
    for (int mode = 0; mode < 2; mode++) {      // one long in each warp; the same lengths, the long ones side by side: one warp in 32 is all long
      for (int i = 0; i < n; i++) k[i] = (mode == 0 ? i % 32 == 0 : i % 1024 < 32) ? LONG : SHORT;
      CHECK(cudaMemcpy(ck, k.data(), n * sizeof(int), cudaMemcpyHostToDevice)); long all = 0; for (int v : k) all += v;
      snprintf(s, 120, "%s, %ld steps", mode == 0 ? "one long in each warp" : "long ones together", all);
      run(s, [=] { own_length<<<B, 256>>>(cx, ck, cy, n); }, [&](int i) { return k[i] == LONG ? a2 : a1; });
    }
  }
  if (!strcmp(what, "cures")) for (int g : {1, n / 2}) for (int steps : {500, 5000}) {      // in turn; in order: the first half of the array above 0, the second half below
    fill(g); float a = after(.5f, steps, true), b = after(-.5f, steps, false); auto want = [=](int i) { return x[i] > 0 ? a : b; }; const char* o = g == 1 ? "mixed" : "in order"; int h = n / 2;
    snprintf(s, 120, "plain if, %d steps, %s", steps, o); run(s, [=] { plain_if<<<B, 256>>>(cx, cy, n, steps); }, want); if (steps == 5000) continue;
    snprintf(s, 120, "choose the numbers, %d steps, %s", steps, o); run(s, [=] { choose_numbers<<<B, 256>>>(cx, cy, n, steps); }, want);
    snprintf(s, 120, "do both, %d steps, %s", steps, o); run(s, [=] { do_both<<<B, 256>>>(cx, cy, n, steps); }, want);
    if (g > 1) { snprintf(s, 120, "two launches, %d steps, %s", steps, o); run(s, [=] { only_a<<<h / 256, 256>>>(cx, cy, h, steps); CHECK(cudaGetLastError()); only_b<<<h / 256, 256>>>(cx + h, cy + h, h, steps); }, want); }
  }
  if (!strcmp(what, "long")) for (int g : {1, n / 2}) {      // the cures with arms of 5,000 steps
    const int steps = 5000; fill(g); float a = after(.5f, steps, true), b = after(-.5f, steps, false); auto want = [=](int i) { return x[i] > 0 ? a : b; }; const char* o = g == 1 ? "mixed" : "in order"; int h = n / 2;
    snprintf(s, 120, "choose the numbers, %d steps, %s", steps, o); run(s, [=] { choose_numbers<<<B, 256>>>(cx, cy, n, steps); }, want);
    snprintf(s, 120, "do both, %d steps, %s", steps, o); run(s, [=] { do_both<<<B, 256>>>(cx, cy, n, steps); }, want);
    if (g > 1) { snprintf(s, 120, "two launches, %d steps, %s", steps, o); run(s, [=] { only_a<<<h / 256, 256>>>(cx, cy, h, steps); CHECK(cudaGetLastError()); only_b<<<h / 256, 256>>>(cx + h, cy + h, h, steps); }, want); }
  }
}
