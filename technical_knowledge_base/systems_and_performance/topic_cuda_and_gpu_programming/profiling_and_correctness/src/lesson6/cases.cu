// The measurements of lesson 6. usage: ./cases <group>; every group is one program start.
// All launches: thread blocks of 256 unless said; times in microseconds. "events": from one event to the next, on the card. "waited": the processor's stopwatch around launch and cudaDeviceSynchronize().
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); }
#define ID int i = blockIdx.x * blockDim.x + threadIdx.x
__global__ void square(const float* x, float* y, int n) { ID; if (i < n) y[i] = x[i] * x[i]; }
__global__ void fill(float* x, int n) { ID; if (i < n) x[i] = (i % 1000) * 0.5f; }
__global__ void work(const float* x, float* y, int steps, float a, float b) {      // the course world's more_work: two calculations per step; n is a multiple of 256, so no thread is without a number
  ID; float v = x[i];
  #pragma unroll 64
  for (int k = 0; k < steps; k++) v = v * a + b;
  y[i] = v; }
__global__ void work_order(const float* x, float* y, float a, float b, int steps) {   // only the order of the arguments differs: a and b lie at an 8-byte boundary, nvcc loads them as one pair of registers, and the card gives out multiply-adds at half the speed
  ID; float v = x[i];
  #pragma unroll 64
  for (int k = 0; k < steps; k++) v = v * a + b;
  y[i] = v; }
__global__ void work_plain(const float* x, float* y, int steps, float a, float b) {   // without the pragma: nvcc writes fewer steps one behind the other
  ID; float v = x[i]; for (int k = 0; k < steps; k++) v = v * a + b; y[i] = v; }
__global__ void only_calculate(float* never, float a, float b, int rounds) {    // the world's s06_limits: 8 independent chains, no memory
  float v[8]; for (int k = 0; k < 8; k++) v[k] = threadIdx.x + k;
  #pragma unroll 16
  for (int r = 0; r < rounds; r++) for (int k = 0; k < 8; k++) v[k] = v[k] * a + b;
  float s = 0; for (float w : v) s += w; if (s == 12345.678f) *never = s; }
__global__ void only_multiply(float* never, float a, int rounds) {              // the same without the addition
  float v[8]; for (int k = 0; k < 8; k++) v[k] = threadIdx.x + k;
  #pragma unroll 16
  for (int r = 0; r < rounds; r++) for (int k = 0; k < 8; k++) v[k] = v[k] * a;
  float s = 0; for (float w : v) s += w; if (s == 12345.678f) *never = s; }
__global__ void write_only(float* y) { y[blockIdx.x * blockDim.x + threadIdx.x] = 0; }
__global__ void nothing() {}
double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
double mid(std::vector<double> v) { std::sort(v.begin(), v.end()); return v[v.size() / 2]; }
cudaEvent_t A, B;
template <class F> double events(F f) { float ms; CHECK(cudaEventRecord(A)); f(); CHECK(cudaEventRecord(B)); CHECK(cudaEventSynchronize(B)); CHECK(cudaGetLastError()); CHECK(cudaEventElapsedTime(&ms, A, B)); return ms * 1e3; }
template <class F> double waited(F f) { CHECK(cudaDeviceSynchronize()); double t = now(); f(); CHECK(cudaDeviceSynchronize()); t = now() - t; CHECK(cudaGetLastError()); return t; }
template <class F> void warm(F f, double us = 2e5) { double t = now(); do { f(); CHECK(cudaDeviceSynchronize()); } while (now() - t < us); }
template <class F> double timed(F f, int times = 21) { warm(f); std::vector<double> t; for (int k = 0; k < times; k++) t.push_back(events(f)); return mid(t); }
float* card(long n) { float* p; CHECK(cudaMalloc(&p, n * 4)); return p; }
std::string smi(const char* q) { std::string s; FILE* p = popen((std::string("nvidia-smi -i 0 --format=csv,noheader --query-gpu=") + q).c_str(), "r"); char b[200]; while (fgets(b, 200, p)) s += b; pclose(p); if (!s.empty()) s.pop_back(); return s; }
const int N = 1 << 28;

int main(int argc, char** argv) {
  std::string g = argv[1]; double t0 = now(); float* x = card(g == "first" || g == "pause" || g == "rest" ? 1 << 24 : N); double t1 = now();
  float* y = card(g == "first" || g == "pause" || g == "rest" ? 1 << 24 : N); double t2 = now();
  CHECK(cudaEventCreate(&A)); CHECK(cudaEventCreate(&B));
  auto sq = [&](int n) { return [=] { square<<<(n + 255) / 256, 256>>>(x, y, n); }; };
  if (g == "rest") {                                                            // one launch after a rest; nothing else is asked in between. Orders: the time until the processor has given all three orders
    const int n = 1000000; CHECK(cudaMemset(x, 0, 4L * n)); auto f = sq(n); struct { const char* say; int s, smi, times; } C[] = {{"no rest", 0, 0, 21}, {"no rest, nvidia-smi asked", 0, 1, 5}, {"1 second", 1, 0, 5}, {"5 seconds", 5, 0, 3}, {"20 seconds", 20, 0, 1}};
    for (auto& c : C) { std::vector<double> o, e, w, p; for (int k = 0; k < c.times; k++) { warm(f); std::this_thread::sleep_for(std::chrono::seconds(c.s)); if (c.smi) smi("clocks.sm");
        double t = now(); CHECK(cudaEventRecord(A)); double u = now(); f(); CHECK(cudaEventRecord(B)); double v = now(); CHECK(cudaDeviceSynchronize()); double z = now(); float ms; CHECK(cudaEventElapsedTime(&ms, A, B)); p.push_back(u - t); o.push_back(v - t); w.push_back(z - t); e.push_back(ms * 1e3); }
      printf("%s | first order %.1f | orders %.1f | whole %.1f | kernel %.1f\n", c.say, mid(p), mid(o), mid(w), mid(e)); }
    return 0; }
  if (g == "first" || g == "pause") {                                           // the first launches of a program; then the same after a pause
    const int n = 1000000; CHECK(cudaMemset(x, 0, 4L * n)); CHECK(cudaDeviceSynchronize());
    auto f = sq(n);
    if (g == "first") { printf("first cudaMalloc | %.0f | second | %.0f\n", t1 - t0, t2 - t1);
      for (int k = 1; k <= 300; k++) { double back = now(); CHECK(cudaEventRecord(A)); f(); CHECK(cudaEventRecord(B)); CHECK(cudaDeviceSynchronize()); double t = now() - back; float ms; CHECK(cudaEventElapsedTime(&ms, A, B)); if (k <= 10 || k % 50 == 0) printf("launch %d | waited %.1f | events %.1f\n", k, t, ms * 1e3); } }
    else { warm(f, 1e6); printf("warm | %.1f | %s\n", events(f), smi("clocks.sm,clocks.mem,temperature.gpu").c_str());
      for (int s : {1, 5, 20}) { std::this_thread::sleep_for(std::chrono::seconds(s)); std::string c = smi("clocks.sm,clocks.mem"); printf("after %d s of rest (%s):", s, c.c_str()); for (int k = 0; k < 6; k++) printf(" %.1f", k ? events(f) : waited(f)); warm(f); printf(" | later %.1f\n", events(f)); } }
    return 0; }
  fill<<<N / 256, 256>>>(x, N); CHECK(cudaGetLastError());
  if (g == "queued") {                                                          // four launches wait in the queue when the stopwatch starts
    auto f = sq(N); warm(f); std::vector<double> s, e; for (int k = 0; k < 21; k++) { CHECK(cudaDeviceSynchronize()); for (int j = 0; j < 4; j++) f(); double t = now(); f(); CHECK(cudaDeviceSynchronize()); s.push_back(now() - t); }
    for (int k = 0; k < 21; k++) { CHECK(cudaDeviceSynchronize()); for (int j = 0; j < 4; j++) f(); e.push_back(events(f)); }
    printf("four launches in the queue, stopwatch | %.1f | events | %.1f\n", mid(s), mid(e)); }
  if (g == "spread") for (int n : {1000000, N}) { auto f = sq(n); warm(f, 3e5); std::vector<double> t; for (int k = 0; k < 301; k++) t.push_back(events(f)); auto s = t; std::sort(s.begin(), s.end()); double m = 0; for (double v : t) m += v; printf("n %d, 301 launches | least %.1f | middle %.1f | mean %.1f | most %.1f |", n, s[0], s[150], m / 301, s[300]); for (double v : t) printf(" %.1f", v); printf("\n"); }
  if (g == "ladder" || g == "plain" || g == "order") for (int s : {0, 1, 8, 64, 128, 192, 256, 320, 384, 512, 1024}) {
    if (s == 0) { if (g == "ladder") printf("square | %.1f\n", timed(sq(N))); continue; }
    printf("steps %d | %.1f\n", s, timed([&] { if (g == "plain") work_plain<<<N / 256, 256>>>(x, y, s, 0.99f, 0.01f); else if (g == "order") work_order<<<N / 256, 256>>>(x, y, 0.99f, 0.01f, s); else work<<<N / 256, 256>>>(x, y, s, 0.99f, 0.01f); })); }
  if (g == "shapes") for (int b : {32, 256}) printf("square, thread blocks of %d | %.1f\n", b, timed([&] { square<<<N / b, b>>>(x, y, N); }));
  if (g == "util") { auto f = [&] { square<<<N / 32, 32>>>(x, y, N); }; warm(f, 2e6); for (int k = 0; k < 500; k++) f(); printf("square, thread blocks of 32, nvidia-smi | %s\n", smi("utilization.gpu").c_str()); }
  if (g == "bigger") for (int b : {256, 512, 768, 800, 1024}) { const int n = 10000000; printf("10,000,000 numbers, thread blocks of %d | square %.2f", b, timed([&] { square<<<(n + b - 1) / b, b>>>(x, y, n); }, 101)); printf(" | nothing %.2f\n", timed([&] { nothing<<<(n + b - 1) / b, b>>>(); }, 101)); }
  if (g == "data") for (int zeros : {0, 1, 0, 1}) { if (zeros) { CHECK(cudaMemset(x, 0, 4L * N)); } else fill<<<N / 256, 256>>>(x, N);   // the same kernel, the same steps, other numbers
    auto f = [&] { work<<<N / 256, 256>>>(x, y, 1024, 0.99f, 0.01f); }; warm(f, 2e6); double t = timed(f); for (int k = 0; k < 150; k++) f(); std::string c = smi("clocks.sm,power.draw.instant,temperature.gpu"); printf("1,024 steps, %s | %.1f | %s\n", zeros ? "all numbers 0" : "0 to 499.5", t, c.c_str()); }
  if (g == "count") { work<<<N / 256, 256>>>(x, y, 1024, 0.99f, 0.01f); work_order<<<N / 256, 256>>>(x, y, 0.99f, 0.01f, 1024); }   // for the profiler
  if (g == "empty") for (int b : {32, 256}) printf("nothing, %d thread blocks of %d | %.1f\n", N / b, b, b == 32 ? timed([&] { nothing<<<N / 32, 32>>>(); }) : timed([&] { nothing<<<N / 256, 256>>>(); }));
  if (g == "between") for (int n : {100000, 500000, 1000000, 1500000, 2000000, 3000000, 5000000, 7000000}) { printf("n %d | square %.2f", n, timed(sq(n), 101)); printf(" | nothing %.2f\n", timed([&] { nothing<<<(n + 255) / 256, 256>>>(); }, 101)); }
  if (g == "fine") for (int n : {1, 100000, 500000, 1000000, 1500000, 2000000, 3000000, 5000000}) {   // finer than an event: the stopwatch with two waits, the two kernels in turn, the middle of 1,001; and 200 launches between two events, for each launch
    auto f = sq(n); auto e = [&] { nothing<<<(n + 255) / 256, 256>>>(); }; warm(f); std::vector<double> a, b; for (int k = 0; k < 1001; k++) { a.push_back(waited(f)); b.push_back(waited(e)); }
    auto row = [&](auto h) { std::vector<double> t; for (int k = 0; k < 21; k++) t.push_back(events([&] { for (int j = 0; j < 200; j++) h(); }) / 200); return mid(t); }; double c = row(f), d = row(e);
    printf("n %d | square %.2f | nothing %.2f | in a row, square %.2f | in a row, nothing %.2f\n", n, mid(a), mid(b), c, d); }
  if (g == "speeds") { printf("write only | %.1f\n", timed([&] { write_only<<<N / 256, 256>>>(y); })); double c = 170.0 * 64 * 256 * 4096 * 16; auto run = [&](const char* say, double count, auto f) { warm(f, 2e6); double t = timed(f); for (int k = 0; k < 500; k++) f(); std::string q = smi("clocks.sm,power.draw.instant"); printf("%s | %.1f e12 per second | %s\n", say, count / t / 1e6, q.c_str()); };
    run("multiply and add, values settle near 1", c, [&] { only_calculate<<<170 * 64, 256>>>(y, 0.99f, 0.01f, 4096); }); run("multiply and add, values keep changing", c, [&] { only_calculate<<<170 * 64, 256>>>(y, -0.99999f, 0.37f, 4096); }); run("only multiply", c / 2, [&] { only_multiply<<<170 * 64, 256>>>(y, -0.99999f, 4096); }); }
  if (g == "sizes") for (int n : {1, 1000, 10000, 100000, 300000, 1000000, 3000000, 10000000, 20000000, 30000000, 50000000, 100000000, 200000000, 268435456}) {
    printf("n %d | square %.2f", n, timed(sq(n), 101)); printf(" | nothing %.2f", timed([&] { nothing<<<(n + 255) / 256, 256>>>(); }, 101)); printf(" | waited %.2f\n", [&] { auto f = sq(n); std::vector<double> t; for (int k = 0; k < 101; k++) t.push_back(waited(f)); return mid(t); }()); }
  if (g == "clock") {                                                           // the card's clock while it calculates, and while it squares
    auto f = [&] { only_calculate<<<170 * 64, 256>>>(y, 0.99f, 0.01f, 4096); }; double c = 170.0 * 64 * 256 * 4096 * 16; double us = timed(f);
    printf("calculations %.0f | %.1f us | %.1f e12 per second\n", c, us, c / us / 1e6);
    warm(f, 2e6); for (int k = 0; k < 700; k++) f(); printf("only calculating | %s\n", smi("clocks.sm,clocks.mem,power.draw,temperature.gpu").c_str()); us = events(f); printf("one more | %.1f us | %.1f e12 per second\n", us, c / us / 1e6);
    auto h = sq(N); warm(h, 1e6); for (int k = 0; k < 700; k++) h(); printf("squares | %s\n", smi("clocks.sm,clocks.mem,power.draw,temperature.gpu").c_str()); }
  if (g == "check") {                                                           // every kernel against the processor
    std::vector<float> h(N); auto look = [&](const char* w, auto right) { CHECK(cudaGetLastError()); CHECK(cudaMemcpy(h.data(), y, 4L * N, cudaMemcpyDeviceToHost)); double d = 0; for (int i = 0; i < N; i++) { double r = right((i % 1000) * 0.5f); d = std::max(d, fabs(h[i] - r) / std::max(1.0, fabs(r))); if (h[i] != h[i]) d = INFINITY; } printf("check | %s | largest difference, relative %.2g\n", w, d); };
    std::vector<double> want(1000);
    CHECK(cudaMemset(y, 0xff, 4L * N)); sq(N)(); look("square", [](float v) { return v * v; });
    for (int s : {1, 64, 256, 512, 1024}) { for (int i = 0; i < 1000; i++) { double v = i * 0.5; for (int k = 0; k < s; k++) v = v * (double)0.99f + (double)0.01f; want[i] = v; } auto r = [&](float v) { return want[(int)(v * 2)]; };
      CHECK(cudaMemset(y, 0xff, 4L * N)); work<<<N / 256, 256>>>(x, y, s, 0.99f, 0.01f); look(("work, steps " + std::to_string(s)).c_str(), r); CHECK(cudaMemset(y, 0xff, 4L * N)); work_plain<<<N / 256, 256>>>(x, y, s, 0.99f, 0.01f); look(("work_plain, steps " + std::to_string(s)).c_str(), r); } }
}
