// three kernels and one, from the small GPT's scores (2,048 rows of 64) to the large table; kernels that do nothing in the same thread blocks
#include "bench.h"
__global__ void nothing() {}
int main() {
  const int most = 2097152; const size_t N = (size_t)most * 64; std::vector<float> h(N); for (size_t i = 0; i < N; i++) h[i] = (int)(i * 7 % 23) - 11;
  float *x = card(N), *a = card(N), *b = card(N), *y = card(N); CHECK(cudaMemcpy(x, h.data(), N * 4, cudaMemcpyHostToDevice));
  for (int r : {2048, 16384, 65536, 131072, 262144, 524288, 1048576, 2097152}) { int m = r * 64, g = m / 256, w = r / 8;
    Launch three = [&] { scale<<<g, 256>>>(x, a, m, f); mask<<<g, 256>>>(a, b, m); softmax<<<w, 256>>>(b, y, r); }, one = [&] { joined<<<w, 256>>>(x, y, r, f); };
    Launch no3 = [&] { nothing<<<g, 256>>>(); nothing<<<g, 256>>>(); nothing<<<w, 256>>>(); }, no1 = [&] { nothing<<<w, 256>>>(); };
    if (counting()) { printf("rows %d\n", r); fflush(stdout); for (int k = 0; k < 2; k++) three(); for (int k = 0; k < 2; k++) one(); CHECK(cudaDeviceSynchronize()); continue; }
    int k = r > 300000 ? 101 : 501; double t3 = stopwatch(three, k), t1 = stopwatch(one, k), n3 = stopwatch(no3, k), n1 = stopwatch(no1, k);
    printf("%d rows | three %.2f | one %.2f | nothing, three times %.2f | nothing, once %.2f | events: three %.2f | one %.2f\n", r, t3, t1, n3, n1, events(three), events(one)); fflush(stdout); }
}
