// lesson 17: the 4-bit kernels at many sizes. Codes at random, scales that are powers of two and whole x, all different: every sum is exact, so kernel and 64-bit loop must agree to the last bit; the place behind the last row stays untouched
#include "bench.h"
int main() {
  int bad = 0, cases = 0;
  for (int R : {1, 7, 8, 9, 255, 1024, 1000}) for (int C : {32, 64, 256, 288, 4096}) {
    const int N = R * C; std::vector<unsigned> c(N / 8); std::vector<float> s(N / 32), x(C), y(R + 1); srand(R * 5 + C);
    for (auto& q : c) q = rand() * 2u ^ rand() << 16; for (auto& v : s) v = 1.0f / (1 << rand() % 4); for (int k = 0; k < C; k++) x[k] = k * 1365 % 4096 - 2048;   // all different
   
    unsigned* cc = on_card<unsigned>(N / 8); float *cs = on_card<float>(N / 32), *cx = on_card<float>(C), *cy = on_card<float>(R + 1);
    cudaMemcpy(cc, c.data(), N / 2, cudaMemcpyHostToDevice); cudaMemcpy(cs, s.data(), N / 8, cudaMemcpyHostToDevice); cudaMemcpy(cx, x.data(), C * 4, cudaMemcpyHostToDevice);
    for (int wide = 0; wide < 2; wide++) {
      CHECK(cudaMemset(cy, 0xff, (R + 1) * 4)); if (wide) times4_wide<<<(R + 7) / 8, 256>>>(cc, cs, (float4*)cx, cy, R, C); else times4<<<(R + 7) / 8, 256>>>(cc, cs, cx, cy, R, C);
      CHECK(cudaGetLastError()); CHECK(cudaMemcpy(y.data(), cy, (R + 1) * 4, cudaMemcpyDeviceToHost)); int wrong = !isnan(y[R]);
      for (int r = 0; r < R; r++) { double sum = 0; for (int k = 0; k < C; k++) { int i = r * C + k; sum += ((int)(c[i / 8] >> 4 * (i % 8) & 15) - 8) * (double)s[i / 32] * x[k]; } wrong += y[r] != (float)sum; }
      bad += wrong; cases++; if (wrong) printf("%d x %d %s: %d wrong\n", R, C, wide ? "wide" : "plain", wrong);
    }
    cudaFree(cc); cudaFree(cs); cudaFree(cx); cudaFree(cy);
  }
  printf("%d cases, %d wrong\n", cases, bad);
}
