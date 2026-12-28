// Lesson 23's measurements on both cards. usage: ./more links|calls|room|shared|missing|trace      (links: copies at the same time; calls: four shared calls; room: an all-reduce beside a long kernel; trace: for nsys)
#include <cuda_runtime.h>
#include <nccl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <chrono>
#include <algorithm>
#include <functional>
#define CHECK(call) do { cudaError_t e = (call); if (e != cudaSuccess) { printf("line %d: %s\n", __LINE__, cudaGetErrorString(e)); exit(1); } } while (0)
#define NCHECK(call) do { ncclResult_t e = (call); if (e != ncclSuccess) { printf("line %d: %s\n", __LINE__, ncclGetErrorString(e)); exit(1); } } while (0)
__global__ void add_up(float* a, const float* b, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) a[i] += b[i]; }
__global__ void hold(long long ticks) { long long t = clock64(); while (clock64() - t < ticks); }                      // keeps its thread block busy
__global__ void hold_shared(long long ticks) { extern __shared__ float place[]; place[threadIdx.x] = 1; long long t = clock64(); while (clock64() - t < ticks); if (place[threadIdx.x] == 2) printf("x"); }
double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
double mid(int k, std::function<void()> f, int warm) { double t[99]; for (int i = 0; i < warm; i++) f(); for (int i = 0; i < k; i++) { double a = now(); f(); t[i] = now() - a; } std::sort(t, t + k); return t[k / 2]; }
const size_t MOST = 268435456; float *x[2], *y[2], *h[2][2]; cudaStream_t s[2], other[2]; ncclComm_t comm[2];
void on(int c) { CHECK(cudaSetDevice(c)); }
void wait() { for (int c = 0; c < 2; c++) { on(c); CHECK(cudaStreamSynchronize(s[c])); CHECK(cudaStreamSynchronize(other[c])); } }
void all_reduce(size_t n) { NCHECK(ncclGroupStart()); for (int c = 0; c < 2; c++) NCHECK(ncclAllReduce(x[c], x[c], n, ncclFloat, ncclSum, comm[c], s[c])); NCHECK(ncclGroupEnd()); }

int main(int argc, char** argv) {
  const char* what = argc > 1 ? argv[1] : "calls"; bool links = !strcmp(what, "links"); size_t room = links || !strcmp(what, "calls") ? MOST : 26214400;
  for (int c = 0; c < 2; c++) { on(c); CHECK(cudaMalloc(&x[c], room)); CHECK(cudaMalloc(&y[c], room)); CHECK(cudaMemset(x[c], 0, room)); CHECK(cudaMemset(y[c], 0, room)); CHECK(cudaStreamCreateWithFlags(&s[c], cudaStreamNonBlocking)); CHECK(cudaStreamCreateWithFlags(&other[c], cudaStreamNonBlocking)); if (links) for (int k = 0; k < 2; k++) CHECK(cudaMallocHost(&h[c][k], room)); CHECK(cudaDeviceSynchronize()); }
  if (links) {
    size_t b = 134217728;
    auto out = [&](int c) { on(c); CHECK(cudaMemcpyAsync(h[c][0], x[c], b, cudaMemcpyDeviceToHost, s[c])); }; auto in = [&](int c) { on(c); CHECK(cudaMemcpyAsync(y[c], h[c][1], b, cudaMemcpyHostToDevice, other[c])); };
    auto say = [&](const char* name, int copies, std::function<void()> f) { double t = mid(21, [&] { f(); wait(); }, 5); printf("%s | %d | %.0f | %.1f | %.1f\n", name, copies, t, b / t / 1e3, copies * b / t / 1e3); };
    say("card 0 sends", 1, [&] { out(0); }); say("card 0 receives", 1, [&] { in(0); }); say("card 1 sends", 1, [&] { out(1); }); say("card 1 receives", 1, [&] { in(1); });
    say("card 0 sends and receives", 2, [&] { out(0); in(0); }); say("both send", 2, [&] { out(0); out(1); }); say("both receive", 2, [&] { in(0); in(1); }); say("both send and receive", 4, [&] { out(0); out(1); in(0); in(1); });
    return 0;
  }
  int cards[2] = {0, 1}; NCHECK(ncclCommInitAll(comm, 2, cards)); all_reduce(256); wait();
  if (!strcmp(what, "calls")) {
    int v; ncclGetVersion(&v); printf("NCCL %d\n", v);
    for (size_t n : {(size_t)1, (size_t)1000, (size_t)3186944, MOST / 4}) {                                          // n numbers before an all-reduce, after an all-gather, before a reduce-scatter
      if (n > 1) for (int c = 0; c < 2; c++) { on(c); }
      double ret = 0; auto say = [&](const char* name, std::function<void(int)> f) { double r[99]; int k = 0; double t = mid(21, [&] { double a = now(); NCHECK(ncclGroupStart()); for (int c = 0; c < 2; c++) f(c); NCHECK(ncclGroupEnd()); r[k++] = now() - a; wait(); }, n > 10000000 ? 3 : 40); std::sort(r, r + k); ret = r[k / 2]; printf("%s | %zu | %.1f | %.1f\n", name, n * 4, t, ret); };
      say("all-reduce", [&](int c) { NCHECK(ncclAllReduce(x[c], x[c], n, ncclFloat, ncclSum, comm[c], s[c])); });
      if (n > 1) { say("all-gather", [&](int c) { NCHECK(ncclAllGather(x[c], y[c], n / 2, ncclFloat, comm[c], s[c])); }); say("reduce-scatter", [&](int c) { NCHECK(ncclReduceScatter(y[c], x[c], n / 2, ncclFloat, ncclSum, comm[c], s[c])); }); }
      say("broadcast", [&](int c) { NCHECK(ncclBroadcast(x[c], x[c], n, ncclFloat, 0, comm[c], s[c])); });
    }
    float in[2][4] = {{2, 7, -1, 8}, {9, -4, 6, 12}}, r[4];                                                        // the numbers of paper
    auto put = [&] { for (int c = 0; c < 2; c++) { on(c); CHECK(cudaMemcpy(x[c], in[c], 16, cudaMemcpyHostToDevice)); CHECK(cudaMemset(y[c], 0, 16)); CHECK(cudaDeviceSynchronize()); } };
    auto show = [&](const char* name, int n) { wait(); for (int c = 0; c < 2; c++) { on(c); CHECK(cudaMemcpy(r, y[c], 16, cudaMemcpyDeviceToHost)); printf("%s, card %d:", name, c); for (int i = 0; i < n; i++) printf(" %g", r[i]); printf("\n"); } };
    put(); ncclGroupStart(); for (int c = 0; c < 2; c++) NCHECK(ncclAllReduce(x[c], y[c], 4, ncclFloat, ncclSum, comm[c], s[c])); ncclGroupEnd(); show("all-reduce", 4);
    put(); ncclGroupStart(); for (int c = 0; c < 2; c++) NCHECK(ncclReduceScatter(x[c], y[c], 2, ncclFloat, ncclSum, comm[c], s[c])); ncclGroupEnd(); show("reduce-scatter", 2);
    put(); ncclGroupStart(); for (int c = 0; c < 2; c++) NCHECK(ncclAllGather(x[c], y[c], 2, ncclFloat, comm[c], s[c])); ncclGroupEnd(); show("all-gather", 4);
  }
  if (!strcmp(what, "room")) {
    size_t n = 3186944; auto test = [&](const char* name, std::function<void()> busy, std::function<void()> f) { double t[9], b[9]; for (int k = 0; k < 9; k++) { double a = now(); if (busy) busy(); f(); for (int c = 0; c < 2; c++) { on(c); CHECK(cudaStreamSynchronize(s[c])); } t[k] = now() - a; wait(); b[k] = now() - a; } std::sort(t, t + 9); std::sort(b, b + 9); printf("%s | %.0f | all done %.0f\n", name, t[4], b[4]); };
    auto ar = [&] { all_reduce(n); }; const long long T = 24000000; char name[99]; test("all-reduce alone", nullptr, ar); test("all-reduce alone", nullptr, ar);
    for (int blocks : {85, 168, 169, 170, 340}) { snprintf(name, 99, "beside a long kernel, %d thread blocks of 256", blocks); test(name, [&] { for (int c = 0; c < 2; c++) { on(c); hold<<<blocks, 256, 0, other[c]>>>(T); CHECK(cudaGetLastError()); } }, ar); }
    for (int blocks : {170}) { test("170 thread blocks of 32", [&] { for (int c = 0; c < 2; c++) { on(c); hold<<<170, 32, 0, other[c]>>>(T); } }, ar); }
    auto full = [&] { for (int c = 0; c < 2; c++) { on(c); hold<<<170, 256, 0, other[c]>>>(T); } };                      // what else fits beside it?
    for (int sh : {0, 16000, 40000}) for (int th : {256, 512, 640, 1024}) { snprintf(name, 99, "own kernel beside the full card: 2 thread blocks of %d, %d bytes shared", th, sh); test(name, full, [&] { for (int c = 0; c < 2; c++) { on(c); if (sh) hold_shared<<<2, th, sh, s[c]>>>(100); else hold<<<2, th, 0, s[c]>>>(100); CHECK(cudaGetLastError()); } }); }
    for (int c = 0; c < 2; c++) { on(c); CHECK(cudaFuncSetAttribute(hold_shared, cudaFuncAttributeMaxDynamicSharedMemorySize, 98560)); }           // above 48 KB one has to ask
    for (int blocks : {168, 169}) { snprintf(name, 99, "own kernel of NCCL's size, 2 thread blocks of 1 ms, beside %d", blocks); test(name, [&] { for (int c = 0; c < 2; c++) { on(c); hold<<<blocks, 256, 0, other[c]>>>(T); } }, [&] { for (int c = 0; c < 2; c++) { on(c); hold_shared<<<2, 256, 98560, s[c]>>>(2850000); CHECK(cudaGetLastError()); } }); }
    test("beside 60 kernels of a tenth of a ms, one after the other", [&] { for (int c = 0; c < 2; c++) { on(c); for (int k = 0; k < 60; k++) hold<<<340, 256, 0, other[c]>>>(280000); } }, ar); test("the 60 kernels alone", nullptr, [&] { for (int c = 0; c < 2; c++) { on(c); for (int k = 0; k < 60; k++) hold<<<340, 256, 0, s[c]>>>(280000); } });
  }
  if (!strcmp(what, "shared")) {                                                                                       // the long kernel fills every SM and has asked for shared memory itself
    auto test = [&](const char* name, int sh, std::function<void()> f) { double t[9], b[9]; for (int k = 0; k < 9; k++) { double a = now(); for (int c = 0; c < 2; c++) { on(c); if (sh) hold_shared<<<170, 256, sh, other[c]>>>(24000000); else hold<<<170, 256, 0, other[c]>>>(24000000); CHECK(cudaGetLastError()); } f(); for (int c = 0; c < 2; c++) { on(c); CHECK(cudaStreamSynchronize(s[c])); } t[k] = now() - a; wait(); b[k] = now() - a; } std::sort(t, t + 9); std::sort(b, b + 9); printf("%s | %d | %.0f | all done %.0f\n", name, sh, t[4], b[4]); };
    for (int sh : {0, 1024, 4096, 16000, 40000}) { test("all-reduce, long kernel with bytes shared", sh, [&] { all_reduce(3186944); }); for (int own : {0, 1024, 16000, 40000}) { char name[99]; snprintf(name, 99, "own kernel with %d bytes shared, long kernel with bytes shared", own); test(name, sh, [&] { for (int c = 0; c < 2; c++) { on(c); if (own) hold_shared<<<2, 256, own, s[c]>>>(100); else hold<<<2, 256, 0, s[c]>>>(100); CHECK(cudaGetLastError()); } }); } }
  }
  if (!strcmp(what, "missing")) {
    on(0); NCHECK(ncclAllReduce(x[0], x[0], 1000, ncclFloat, ncclSum, comm[0], s[0])); fflush(stdout); usleep(2000000); printf("only card 0 called: after 2 s its stream says: %s\n", cudaGetErrorString(cudaStreamQuery(s[0]))); ncclResult_t e; ncclCommGetAsyncError(comm[0], &e); printf("NCCL says: %s\n", ncclGetErrorString(e));
    on(1); double a = now(); NCHECK(ncclAllReduce(x[1], x[1], 1000, ncclFloat, ncclSum, comm[1], s[1])); wait(); printf("card 1 calls too: both done after %.0f us\n", now() - a);
  }
  if (!strcmp(what, "trace")) {
    on(0); for (int sh : {0, 1024, 4096, 8000, 16000, 40000}) { if (sh) hold_shared<<<170, 256, sh, other[0]>>>(300000); else hold<<<170, 256, 0, other[0]>>>(300000); CHECK(cudaGetLastError()); CHECK(cudaStreamSynchronize(other[0])); }   // how is the SM divided?
    int n = 3186944; for (int k = 0; k < 20; k++) { all_reduce(n); wait(); } for (int k = 0; k < 2; k++) { for (int c = 0; c < 2; c++) { on(c); add_up<<<(n + 255) / 256, 256, 0, other[c]>>>(x[c], y[c], n); } all_reduce(n); wait(); }
    for (int c = 0; c < 2; c++) { on(c); hold<<<169, 256, 0, other[c]>>>(3000000); } all_reduce(n); wait();
    all_reduce(256); wait(); all_reduce(6553600); wait();
    NCHECK(ncclGroupStart()); for (int c = 0; c < 2; c++) NCHECK(ncclAllGather(x[c], y[c], n / 2, ncclFloat, comm[c], s[c])); NCHECK(ncclGroupEnd()); wait();
  }
  return 0;
}
