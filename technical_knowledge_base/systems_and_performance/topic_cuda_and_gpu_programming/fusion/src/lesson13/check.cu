// is the joined kernel right? other numbers of rows, other factors, special scores; against a loop in 64 bit and against the three kernels, bit by bit
#include "bench.h"
#include <cstring>
int main() { const int most = 4096, N = most * 64; float *x = card(N + 1), *a = card(N + 1), *b = card(N + 1), *y = card(N + 1); std::vector<float> h(N), p(N + 1), q(N + 1); srand(1);
  for (float g : {0.125f, 0.3f, 1.0f}) for (int r : {1, 7, 8, 9, 63, 64, 65, 2048, 4095}) { int m = r * 64; for (int i = 0; i < m; i++) h[i] = rand() / (float)RAND_MAX * 40 - 20; CHECK(cudaMemcpy(x, h.data(), m * 4L, cudaMemcpyHostToDevice));
      auto run = [&](std::vector<float>& to, const Launch& go) { CHECK(cudaMemset(y, 0xff, (N + 1) * 4L)); go(); CHECK(cudaGetLastError()); CHECK(cudaMemcpy(to.data(), y, (N + 1) * 4L, cudaMemcpyDeviceToHost)); };
      run(p, [&] { scale<<<(m + 255) / 256, 256>>>(x, a, m, g); mask<<<(m + 255) / 256, 256>>>(a, b, m); softmax<<<(r + 7) / 8, 256>>>(b, y, r); }); run(q, [&] { joined<<<(r + 7) / 8, 256>>>(x, y, r, g); });
      double d = 0; int unlike = 0; for (int k = 0; k < r; k++) { int last = k % 64; double big = -1e300, e = 0; for (int c = 0; c <= last; c++) big = std::max(big, (double)h[k * 64 + c] * g); for (int c = 0; c <= last; c++) e += exp((double)h[k * 64 + c] * g - big);
        for (int c = 0; c < 64; c++) { double w = c > last ? 0 : exp((double)h[k * 64 + c] * g - big) / e, u = q[k * 64 + c]; double z = fabs(u - w); if (!(z <= d)) d = z; } }
      for (int i = 0; i < m; i++) unlike += p[i] != q[i]; bool past = std::isnan(q[m]);
      printf("factor %.3f, %4d rows | largest difference from 64 bit %.1e | unlike the three kernels %d of %d | past the end %s\n", g, r, d, unlike, m, past ? "untouched" : "WRITTEN"); }
  // special scores, rows 60 to 63: one score of 1,000; one nan; all -inf; a nan that the mask hides
  int m = 64 * 64; for (int i = 0; i < m; i++) h[i] = i % 5; h[60 * 64 + 3] = 1000; h[61 * 64 + 3] = NAN; for (int c = 0; c < 64; c++) h[62 * 64 + c] = -INFINITY; h[2 * 64 + 40] = NAN; CHECK(cudaMemcpy(x, h.data(), m * 4L, cudaMemcpyHostToDevice));
  scale<<<16, 256>>>(x, a, m, f); mask<<<16, 256>>>(a, b, m); softmax<<<8, 256>>>(b, y, 64); CHECK(cudaMemcpy(p.data(), y, m * 4L, cudaMemcpyDeviceToHost)); joined<<<8, 256>>>(x, y, 64, f); CHECK(cudaMemcpy(q.data(), y, m * 4L, cudaMemcpyDeviceToHost));
  const char* n[] = {"one score of 1,000", "one nan", "all -inf", "a nan that is hidden"}; int w[] = {60, 61, 62, 2}; for (int k = 0; k < 4; k++) { int o = w[k] * 64, nan3 = 0, nan1 = 0; for (int c = 0; c < 64; c++) nan3 += std::isnan(p[o + c]), nan1 += std::isnan(q[o + c]); printf("%s | place 3: three %g, one %g | nan in the row: three %d, one %d\n", n[k], p[o + 3], q[o + 3], nan3, nan1); } return 0; }
