// Lesson 12: times and counts of all kernels. usage: measure sum|own|million|waves|split|softmax|small_softmax|layernorm|small_layernorm. With KIT_ONCE=1 one launch each, for the profiler. Lines: group | what | µs | 0 when the answer is right
#include "../../../src/world/kit.h"
#define main softmax_main
#undef CHECK
#include "softmax.cu"
#undef main
#define main sum_main
#define warp_sum warp_sum2
#define smaller smaller2
#undef CHECK
#include "sum.cu"
#undef main
#undef warp_sum
#undef smaller
#define main ln_main
#define warp_sum warp_sum3
#undef CHECK
#include "layernorm.cu"
#undef main
#undef warp_sum
#include "kernels.h"
static float *cx, *cy, *cs; static int bad; static const char* group;
#define T(what, launch) { bad = 0; auto f = [&] { launch; }; double us = 1e3 * card_ms(f); check(); printf("%s | %s | %.2f | %d\n", group, what, us, bad); fflush(stdout); }
int main(int argc, char** argv) {
  group = argv[1]; std::string g = argv[1]; const int n = 1 << 27; cx = on_card<float>(n); cy = on_card<float>(n); cs = on_card<float>(1024);
  if (g == "sum" || g == "own" || g == "million") {
    int m = g == "million" ? 1 << 20 : n; std::vector<float> h(m); double right = 0; for (int i = 0; i < m; i++) { h[i] = i * 7 % 23 * 0.25f; right += h[i]; } CHECK(cudaMemcpy(cx, h.data(), m * 4ll, cudaMemcpyHostToDevice));
    double least = m * 4.0 / (g == "million" ? L2 : MEMORY) * 1e6; printf("# least time %.2f\n", least);
    if (g == "own") {
      auto check = [&] { auto v = to_host(cy, m / 256); double s = 0; for (float a : v) s += a; bad = s != right; };
      T("halving in shared memory", (own_halving<<<m / 256, 256>>>(cx, cy))) T("one thread adds all 256", (own_one<<<m / 256, 256>>>(cx, cy))) T("shuffles", (own_shuffle<<<m / 256, 256>>>(cx, cy)))
      auto none = [&] {}; { auto check = none; T("only the atomic additions, 524288", (only_add<<<m / 256, 256>>>(cs))) T("empty kernel, 524288", (nothing<<<m / 256, 256>>>())) T("empty kernel, 131072", (nothing<<<m / 1024, 256>>>())) }
    } else {
      auto check = [&] { cudaMemset(cs, 0, 4); }; auto one = [&](const char* w, auto f) { double us = 1e3 * card_ms(f); cudaMemset(cs, 0, 4); f(); double s = to_host(cs, 1)[0]; printf("%s | %s | %.2f | %d\n", group, w, us, !(std::fabs(s - right) <= 1e-5 * right)); fflush(stdout); };
      one("lesson 4", [&] { lesson4<<<m / 256, 256>>>(cx, cs, m); });
      for (int b = m / 256; b >= 128; b /= b > 512 ? 4 : 2) { char w[64]; snprintf(w, 64, "%d blocks", b); one(w, [&] { add_losses<<<b, 256>>>(cx, cs, m); }); }
      for (int b : {170, 340, 680, 1360}) { char w[64]; snprintf(w, 64, "%d blocks", b); one(w, [&] { add_losses<<<b, 256>>>(cx, cs, m); }); }
      if (g == "million") { auto check = [] {}; T("empty kernel, 4096", (nothing<<<4096, 256>>>())) T("empty kernel, 1024", (nothing<<<1024, 256>>>())) }
    }
  } else if (g == "waves") {      // 170 SMs x 6 thread blocks of 8 warps = 1,020 at once: does one block more than a multiple cost a round?
    auto check = [] {}; std::vector<float> h(n, 1); CHECK(cudaMemcpy(cx, h.data(), n * 4ll, cudaMemcpyHostToDevice));
    for (int b : {1000, 1020, 1030, 1100, 2000, 2040, 2048, 2060, 2200, 3060, 3072, 4080, 4096, 4300}) { char w[64]; snprintf(w, 64, "%d blocks", b); T(w, (add_losses<<<b, 256>>>(cx, cs, n))) }
  } else if (g == "split") {      // section 4: the puzzle's kernel taken apart. Checked: the whole kernels against each other, the parts against their own formula
    const int rows = 1 << 21; auto h = numbers(n, 3, -5, 5); CHECK(cudaMemcpy(cx, h.data(), n * 4ll, cudaMemcpyHostToDevice)); sm_formula<<<8192, 256>>>(cx, cy, rows); const auto w = to_host(cy, n); std::vector<double> q(rows); for (int r = 0; r < rows; r++) for (int c = 0; c < 64; c++) q[r] += (double)w[r * 64ll + c] * c;
    auto clear = [&] { cudaMemset(cy, 0xff, n * 4ll); }; clear();
    { auto check = [&] { auto v = to_host(cy, n); bad = 0; for (int i = 0; i < n; i++) if (!(std::fabs(v[i] - w[i]) <= 1e-5 * w[i])) bad++; clear(); };
      T("thread: whole", (sm_formula<<<8192, 256>>>(cx, cy, rows))) T("warp: whole", (wf_whole<<<rows / 8, 256>>>(cx, cy, rows)))
      for (int t : {64, 128, 1024}) { char a[64]; snprintf(a, 64, "%d rows open per SM", t); T(a, (few_open<<<170, t>>>(cx, cy, rows))) } T("the page's kernel", (softmax<<<rows / 8, 256>>>(cx, cy, rows))) }
    { auto check = [&] { auto v = to_host(cy, rows); bad = 0; for (int r = 0; r < rows; r++) if (!(std::fabs(v[r] - q[r]) <= 2e-5 * q[r])) bad++; clear(); }; T("thread: only reads", (tr_reads<<<8192, 256>>>(cx, cy, rows))) T("warp: only reads", (wr_reads<<<rows / 8, 256>>>(cx, cy, rows))) }
    { auto check = [&] { auto v = to_host(cy, n); bad = 0; for (int i = 0; i < n; i++) if (v[i] != (float)(i / 64 + i % 64)) bad++; clear(); }; T("thread: only writes", (tr_writes<<<8192, 256>>>(cy, rows))) T("warp: only writes", (wr_writes<<<rows / 8, 256>>>(cy, rows))) }
    { auto check = [&] { auto v = to_host(cy, n); bad = 0; for (int i = 0; i < n; i++) if (v[i] != h[i]) bad++; clear(); }; T("plain copy", (plain_copy<<<n / 256, 256>>>(cx, cy))) }
    { auto check = [] {}; T("empty kernel, 2097152 of 32", (nothing<<<rows, 32>>>())) T("empty kernel, 262144 of 256", (nothing<<<rows / 8, 256>>>())) }
  } else if (g == "softmax" || g == "small_softmax") {
    const int rows = g[0] == 's' && g[1] == 'm' ? 2048 : 1 << 21, m = rows * 64; auto h = numbers(m, 3, -5, 5); CHECK(cudaMemcpy(cx, h.data(), m * 4ll, cudaMemcpyHostToDevice)); std::vector<double> w(m);
    for (int r = 0; r < rows; r++) { double a = -1e9, s = 0; for (int c = 0; c < 64; c++) a = std::max(a, (double)h[r * 64 + c]); for (int c = 0; c < 64; c++) s += std::exp(h[r * 64 + c] - a); for (int c = 0; c < 64; c++) w[r * 64 + c] = std::exp(h[r * 64 + c] - a) / s; }
    auto check = [&] { auto v = to_host(cy, m); bad = 0; double worst = 0; for (int i = 0; i < m; i++) { double d = std::fabs(v[i] - w[i]) / w[i]; worst = std::max(worst, d); if (!(d <= 1e-5)) bad++; } printf("# worst relative difference %.2g\n", worst); cudaMemset(cy, 0xff, m * 4ll); };
    cudaMemset(cy, 0xff, m * 4ll);
    T("formula, one thread per row", (sm_formula<<<(rows + 255) / 256, 256>>>(cx, cy, rows))) T("with the maximum, one thread per row", (sm_thread<<<(rows + 255) / 256, 256>>>(cx, cy, rows)))
    T("one warp per row, reads three times", (sm_warp_again<<<rows / 8, 256>>>(cx, cy, rows))) T("one warp per row, reads once", (sm_warp_once<<<rows / 8, 256>>>(cx, cy, rows))) T("the page's kernel", (softmax<<<rows / 8, 256>>>(cx, cy, rows)))
    T("reads once, blocks of 32", (softmax<<<rows, 32>>>(cx, cy, rows))) T("reads once, blocks of 512", (softmax<<<rows / 16, 512>>>(cx, cy, rows))) T("reads once, blocks of 1024", (softmax<<<rows / 32, 1024>>>(cx, cy, rows)))
  } else {
    const int rows = g == "small_layernorm" ? 512 : 1 << 19, m = rows * 256; auto h = numbers(m, 4, -2, 3), a = numbers(256, 5, .5, 1.5), b = numbers(256, 6); CHECK(cudaMemcpy(cx, h.data(), m * 4ll, cudaMemcpyHostToDevice)); float *ca = to_card(a), *cb = to_card(b); std::vector<double> w(m);
    for (int r = 0; r < rows; r++) { const float* q = &h[r * 256]; double mean = 0, var = 0; for (int c = 0; c < 256; c++) mean += q[c] / 256.0; for (int c = 0; c < 256; c++) var += (q[c] - mean) * (q[c] - mean) / 256; for (int c = 0; c < 256; c++) w[r * 256 + c] = (q[c] - mean) / std::sqrt(var + 1e-5) * a[c] + b[c]; }
    auto check = [&] { double d = largest_difference(to_host(cy, m), w); bad = !(d < 1e-5); printf("# largest difference %.2g\n", d); cudaMemset(cy, 0xff, m * 4ll); }; cudaMemset(cy, 0xff, m * 4ll);
    T("one thread per row", (ln_thread<<<(rows + 255) / 256, 256>>>(cx, ca, cb, cy, rows))) T("one warp per row", (layernorm<<<rows / 8, 256>>>(cx, ca, cb, cy, rows))) T("one go", (layernorm_one_go<<<rows / 8, 256>>>(cx, ca, cb, cy, rows)))
  }
}
