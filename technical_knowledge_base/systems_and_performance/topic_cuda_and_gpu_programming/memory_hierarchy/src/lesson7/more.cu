// Runs added after the first review: they separate the causes. Prints like cases.cu: group | case | largest difference | time in µs. usage: more <group>; KIT_ONCE=1 (for the profiler): one launch each.
#include "../../../src/world/kit.h"
#include <cstring>
#include <numeric>
#include <string>
#define I (blockIdx.x * blockDim.x + threadIdx.x)
const char* G; bool once = getenv("KIT_ONCE");
template <class F> void show(const std::string& name, double wrong, F f) { double t = card_ms(f) * 1e3; printf("%s | %s | %g | %.2f\n", G, name.c_str(), wrong, t); fflush(stdout); }
template <class F> double check(F launch, const float* cy, const std::vector<float>& want) { if (once) return 0; CHECK(cudaMemset((void*)cy, 255, want.size() * 4)); launch(); LAUNCHED(); return largest_difference(to_host(cy, want.size()), want); }

__global__ void sum_columns(const float* x, float* out, int rows, int cols) { int col = I; if (col < cols) { float s = 0; for (int row = 0; row < rows; row++) s += x[row * cols + col]; out[col] = s; } }
__global__ void sum_rows(const float* x, float* out, int rows, int cols) { int row = I; if (row < rows) { float s = 0; for (int col = 0; col < cols; col++) s += x[row * cols + col]; out[row] = s; } }
__global__ void sum_rows_together(const float* x, float* out, int rows, int cols) {
  __shared__ float s[256]; int row = blockIdx.x, t = threadIdx.x; float mine = 0; for (int col = t; col < cols; col += 256) mine += x[row * cols + col];
  s[t] = mine; for (int half = 128; half > 0; half /= 2) { __syncthreads(); if (t < half) s[t] += s[t + half]; } if (t == 0) out[row] = s[0];
}
// sum_rows, and thread block 0 says how many cycles it worked
__global__ void sum_rows_clock(const float* x, float* out, int rows, int cols, long* ticks) { long a = clock64(); int row = I; if (row < rows) { float s = 0; for (int col = 0; col < cols; col++) s += x[row * cols + col]; out[row] = s; } __syncthreads(); if (I == 0) *ticks = clock64() - a; }
// the bias kernel of lesson 2, only its reads, only its writes, or both
template <int M> __global__ void bias(const float* x, const float* b, float* y, int rows, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y, col = blockIdx.x * blockDim.x + threadIdx.x; float v = 1;
  if (M & 1) v = x[row * cols + col] + b[col]; if (M & 2) y[row * cols + col] = v; else if (v == 1.2345f) y[0] = v;
}
// the rows, only every apart-th number: the same pieces for apart = 8 with an eighth of the reads
__global__ void sum_rows_some(const float* x, float* out, int rows, int cols, int apart) { int row = I; if (row < rows) { float s = 0; for (int col = 0; col < cols; col += apart) s += x[row * cols + col]; out[row] = s; } }
// 32 pieces in 32 different lines, everything in the L1 cache; lane l reads in quarter l % q of its line
__global__ void read_quarters(const float* x, long* ticks, float* never, int q, int rounds) {
  int lane = threadIdx.x % 32, at = lane * 256 + lane % q * 8; float s = 0; for (int k = 0; k < 8; k++) s += x[at + k * 32]; __syncthreads(); long start = clock64();
  #pragma unroll 5
  for (int k = 0; k < rounds; k++) s += x[at + (k * 3 & 7) * 32];
  if (s == 7.5f) never[lane] = s; __syncthreads(); if (threadIdx.x == 0) ticks[0] = clock64() - start;
}
// reads and writes with one piece of each line, in the L2 cache
__global__ void both_far(const float* x, float* y, int n, int jump, int rounds) { int i = I; for (int k = 0; k < rounds; k++) { int j = (int)(((long)i * jump + ((long)i * jump / n + k) % jump + (long)k * (n / 8 + 4352)) & (n - 1)); y[j] = x[j] + k; } }
// n numbers that lie in the L2 cache, read rounds times: thread i reads every jump-th one, all numbers get their turn
__global__ void from_l2(const float* x, float* never, int n, int jump, int rounds) {
  int i = I; float s = 0; for (int k = 0; k < rounds; k++) s += x[(int)(((long)i * jump + ((long)i * jump / n + k) % jump + (long)k * (n / 8 + 4352)) & (n - 1))]; if (s == 1.2345f) *never = s;
}
template <int M> __global__ void to_l2(const float* x, float* y, int n, int rounds) { int i = I; for (int k = 0; k < rounds; k++) { int j = (i + k * (n / 8 + 4352)) & (n - 1); y[j] = (M & 1 ? x[j] : 0) + k; } }
// points picked by a list
__global__ void pick_packed(const float* p, const int* q, float* o, int n) { int i = I; if (i < n) { size_t j = q[i]; o[i] = p[3 * j] + p[3 * j + 1] + p[3 * j + 2]; } }
__global__ void pick_arrays(const float* x, const float* y, const float* z, const int* q, float* o, int n) { int i = I; if (i < n) { int j = q[i]; o[i] = x[j] + y[j] + z[j]; } }
__global__ void pick_four(const float4* p, const int* q, float* o, int n) { int i = I; if (i < n) { float4 v = p[q[i]]; o[i] = v.x + v.y + v.z; } }
__global__ void look_up(const float* table, const int* token, float* out, int n, int width) { int i = I; if (i < n) { int row = i / width, col = i % width; out[i] = table[(size_t)token[row] * width + col]; } }

int main(int c, char** v) {
  G = v[1]; std::string g = G;
  if (g == "rows") {                       // the puzzle's rows with other thread blocks
    const int R = 16384, C = 16000; std::vector<float> h((size_t)R * C), w(R); for (size_t i = 0; i < h.size(); i++) h[i] = (int)(i % 7) - 3; for (int r = 0; r < R; r++) for (int k = 0; k < C; k++) w[r] += h[(size_t)r * C + k];
    float *x = to_card(h), *o = on_card<float>(R); for (int B : {1024, 512, 256, 128, 64, 32}) { auto f = [&] { sum_rows<<<R / B, B>>>(x, o, R, C); }; show("thread blocks of " + std::to_string(B), check(f, o, w), f); }
  }
  if (g == "clock") {
    const int R = 16384, C = 16000; float *x = on_card<float>((size_t)R * C), *o = on_card<float>(R); CHECK(cudaMemset(x, 0, 4ul * R * C)); long* t = on_card<long>(1);
    for (int B : {1024, 512, 256, 128, 64, 32}) { double us = card_ms([&] { sum_rows_clock<<<R / B, B>>>(x, o, R, C, t); }) * 1e3; long k = to_host(t, 1)[0]; if (R / B <= 170) printf("blocks of %d, cycles | %ld\nblocks of %d, time | %.2f\nblocks of %d, thousand million cycles per second | %.4f\n", B, k, B, us, B, us > 0 ? k / us / 1e3 : 0); }
  }
  if (g == "small") for (auto s : {std::pair<int, int>{1024, 256}, {512, 512}, {256, 1024}}) {
    int R = s.first, C = s.second; std::vector<float> h(R * C), r(R), q(C); for (int i = 0; i < R * C; i++) { h[i] = i % 7 - 3; r[i / C] += h[i]; q[i % C] += h[i]; } float *x = to_card(h), *o = on_card<float>(1024); std::string n = std::to_string(R) + " x " + std::to_string(C);
    auto a = [&] { sum_columns<<<(C + 255) / 256, 256>>>(x, o, R, C); }; auto b = [&] { sum_rows<<<(R + 255) / 256, 256>>>(x, o, R, C); }; auto d = [&] { sum_rows_together<<<R, 256>>>(x, o, R, C); };
    show(n + ", columns", check(a, o, q), a); show(n + ", rows", check(b, o, r), b); show(n + ", rows together", check(d, o, r), d);
  }
  if (g == "bias") {
    const int R = 262144, C = 1024, n = R * C; auto h = numbers(n), hb = numbers(C, 2); std::vector<float> want(n); for (int i = 0; i < n; i++) want[i] = h[i] + hb[i % C]; float *x = to_card(h), *b = to_card(hb), *y = on_card<float>(n);
    for (int w : {8, 1}) { dim3 grid(C / w, R / (256 / w)), block(w, 256 / w); std::string s = std::to_string(256 / w) + " x " + std::to_string(w);
      auto r = [&] { bias<1><<<grid, block>>>(x, b, y, R, C); }; auto t = [&] { bias<2><<<grid, block>>>(x, b, y, R, C); }; auto a = [&] { bias<3><<<grid, block>>>(x, b, y, R, C); }; show(s + ", both", check(a, y, want), a); show(s + ", only read", 0, r); show(s + ", only write", 0, t); }
  }
  if (g == "speed") {                      // thousand GB per second, counted in whole pieces
    const int n = 1 << 24, K = 16; float *x = on_card<float>(n), *y = on_card<float>(n); CHECK(cudaMemset(x, 0, 4ul * n)); auto say = [&](std::string s, double bytes, double ms) { printf("speed | %s | 0 | %.2f\n", s.c_str(), ms > 0 ? bytes / ms / 1e9 : 0); fflush(stdout); };
    for (int j : {8, 16, 32}) say(std::string("read, pieces used of each line: ") + (j == 8 ? "4" : j == 16 ? "2" : "1") + ", jumps of " + std::to_string(j), 4. * n * K * std::min(j, 8), card_ms([&] { from_l2<<<n / 256, 256>>>(x, y, n, j, K); }));
    const int m = 1 << 23; say("write, neighbours", 4. * m * K, card_ms([&] { to_l2<2><<<m / 256, 256>>>(x, y, m, K); })); say("read and write, neighbours", 8. * m * K, card_ms([&] { to_l2<3><<<m / 256, 256>>>(x, y, m, K); })); say("read and write, one piece of each line", 2 * 4. * m * K * 8, card_ms([&] { both_far<<<m / 256, 256>>>(x, y, m, 32, K); }));
  }
  if (g == "quarters") {
    float *x = on_card<float>(1 << 20), *never = on_card<float>(32); CHECK(cudaMemset(x, 0, 4 << 20)); long* t = on_card<long>(1);
    for (int q : {1, 2, 3, 4}) { std::vector<double> v; for (int r = 0; r < 31; r++) { read_quarters<<<1, 1024>>>(x, t, never, q, 1000); LAUNCHED(); double a = to_host(t, 1)[0] / 32000.; if (r >= 10) v.push_back(a); } printf("ticks | 32 lines, %d quarters | 0 | %.2f\n", q, median(v)); }
  }
  if (g == "far") {                        // which of the two costs of the rows is how large
    const int R = 16384; std::vector<float> h((size_t)R * 16032); for (size_t i = 0; i < h.size(); i++) h[i] = (int)(i % 7) - 3; float *x = to_card(h), *o = on_card<float>(R);
    auto go = [&](int C, int apart) { std::vector<float> w(R); for (int r = 0; r < R; r++) for (int k = 0; k < C; k += apart) w[r] += h[(size_t)r * C + k]; auto f = [&] { sum_rows_some<<<R / 256, 256>>>(x, o, R, C, apart); }; show(std::to_string(C) + " columns, every " + std::to_string(apart), check(f, o, w), f); };
    go(16000, 1); go(16016, 1); go(16008, 1); go(16000, 8); go(1000, 1); go(1000, 8);
  }
  if (g == "sorted") {                     // 67,108,864 single numbers out of 4.3 GB: the list by chance, and the same list sorted
    const int n = 1 << 26; const size_t N = size_t(1) << 30; std::vector<float> h(N), want(n); for (size_t i = 0; i < N; i++) h[i] = (float)(i * 2654435761u >> 8); float *t = to_card(h), *o = on_card<float>(n); std::mt19937 r(5); std::vector<int> q(n); for (int& a : q) a = r() % N;
    for (int s : {0, 1}) { if (s) std::sort(q.begin(), q.end()); for (int i = 0; i < n; i++) want[i] = h[q[i]]; int* cq = to_card(q); auto f = [&] { look_up<<<n / 256, 256>>>(t, cq, o, n, 1); }; show(s ? "sorted" : "by chance", check(f, o, want), f); cudaFree(cq); }
  }
  if (g == "points") {
    const int n = 1 << 26; auto p = numbers(3ul * n); std::vector<float> a(n), b(n), d(n), want(n); std::vector<float4> f(n); for (int i = 0; i < n; i++) { a[i] = p[3ul * i]; b[i] = p[3ul * i + 1]; d[i] = p[3ul * i + 2]; f[i] = {a[i], b[i], d[i], 0}; }
    float *cp = to_card(p), *ca = to_card(a), *cb = to_card(b), *cd = to_card(d), *o = on_card<float>(n); float4* cf = to_card(f); std::vector<int> q(n); std::iota(q.begin(), q.end(), 0); int B = n / 256;
    for (int mixed : {0, 1}) { if (mixed) { std::mt19937 r(4); std::shuffle(q.begin(), q.end(), r); } int* cq = to_card(q); for (int i = 0; i < n; i++) want[i] = a[q[i]] + b[q[i]] + d[q[i]]; std::string s = mixed ? "by chance, " : "in order, ";
      auto k1 = [&] { pick_packed<<<B, 256>>>(cp, cq, o, n); }; auto k2 = [&] { pick_arrays<<<B, 256>>>(ca, cb, cd, cq, o, n); }; auto k3 = [&] { pick_four<<<B, 256>>>(cf, cq, o, n); };
      show(s + "packed", check(k1, o, want), k1); show(s + "three arrays", check(k2, o, want), k2); show(s + "fourth place empty", check(k3, o, want), k3); cudaFree(cq); }
  }
  if (g == "tables") {                     // rows of 8, taken out of tables of different size
    const int n = 1 << 26, w = 8, m = n / w; const size_t N = size_t(1) << 30; std::vector<float> h(N); for (size_t i = 0; i < N; i++) h[i] = (float)(i * 2654435761u >> 8); float *t = to_card(h), *o = on_card<float>(n);
    for (int k : {20, 27}) for (int mixed : {0, 1}) { std::mt19937 r(5); std::vector<int> q(m); std::vector<float> want(n); for (int i = 0; i < m; i++) q[i] = mixed ? r() & ((1u << k) - 1) : i & ((1 << k) - 1); for (int i = 0; i < n; i++) want[i] = h[(size_t)q[i / w] * w + i % w];
      int* cq = to_card(q); auto f = [&] { look_up<<<n / 256, 256>>>(t, cq, o, n, w); }; show("table of " + std::to_string((1ul << k) * 32 / 1000000) + " MB, " + (mixed ? "by chance" : "in order"), check(f, o, want), f); cudaFree(cq); }
  }
}
