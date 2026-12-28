// The Advanced tab and two closed boxes: other ways to one sum per thread block, other atomic operations. Medians of 21 launches (kit.h).
#include "../../../src/world/kit.h"
#define PLACE int t = threadIdx.x, i = blockIdx.x * blockDim.x + t
// one sum per thread block, three ways, then one atomic addition to the total
__global__ void by_halving(const float* loss, float* sum, int n) { __shared__ float s[256]; PLACE; s[t] = i < n ? loss[i] : 0; for (int half = 128; half > 0; half /= 2) { __syncthreads(); if (t < half) s[t] += s[t + half]; } if (t == 0) atomicAdd(&sum[0], s[0]); }
__global__ void by_one_thread(const float* loss, float* sum, int n) { __shared__ float s[256]; PLACE; s[t] = i < n ? loss[i] : 0; __syncthreads(); if (t == 0) { float a = 0; for (int k = 0; k < 256; k++) a += s[k]; atomicAdd(&sum[0], a); } }
__global__ void by_atomics(const float* loss, float* sum, int n) { __shared__ float s[1]; PLACE; if (t == 0) s[0] = 0; __syncthreads(); if (i < n) atomicAdd(&s[0], loss[i]); __syncthreads(); if (t == 0) atomicAdd(&sum[0], s[0]); }
// count how often each character occurs: many places, an atomic addition for each character
__global__ void count_characters(const int* text, int* count, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) atomicAdd(&count[text[i]], 1);
}
// WRONG on purpose: the same with +=
__global__ void count_race(const int* text, int* count, int n) { PLACE; if (i < n) count[text[i]] += 1; }
// the old value that atomicAdd gives back is a ticket: collect the numbers of all losses of 5.5
__global__ void collect(const float* loss, int* found, int* list, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n && loss[i] == 5.5f) {
    int ticket = atomicAdd(&found[0], 1);
    list[ticket] = i;
  }
}
// the largest loss, with atomicCAS (compare and swap)
__global__ void largest(const float* loss, float* best, int n) {
  __shared__ float s[256];
  int t = threadIdx.x;
  int i = blockIdx.x * blockDim.x + t;
  s[t] = i < n ? loss[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] = fmaxf(s[t], s[t + half]);
  }
  if (t == 0) {
    int* place = (int*)best;
    int seen = atomicCAS(place, 0, 0);
    while (__int_as_float(seen) < s[0]) {
      int found = atomicCAS(place, seen, __float_as_int(s[0]));
      if (found == seen) break;
      seen = found;
    }
  }
}
// which threads have a loss above 5? asked by a barrier that counts
__global__ void count_in_block(const float* loss, int* out) { PLACE; int c = __syncthreads_count(loss[i] > 5); if (t == 0) out[blockIdx.x] = c; }
int main() {
  const int n = 1 << 20, big = 1 << 27; std::vector<float> loss(big); for (int i = 0; i < big; i++) loss[i] = i * 7LL % 23 * 0.25f;
  double right = 0; for (int i = 0; i < n; i++) right += loss[i];
  float *x = to_card(loss), *s = on_card<float>(1);
  auto three = [&](int m) { snprintf(SIZE, 64, ", %d losses", m);
#define WAY(k, name) { CHECK(cudaMemset(s, 0, 4)); k<<<m / 256, 256>>>(x, s, m); LAUNCHED(); if (m == n) answer(name, fabs(to_host(s, 1)[0] - right), "the sum on the processor"); report(name, card_ms([&] { k<<<m / 256, 256>>>(x, s, m); }), 4.0 * m, m); }
    WAY(by_halving, "halving") WAY(by_one_thread, "thread 0 adds all 256") WAY(by_atomics, "atomic additions in shared memory") };
  three(n); three(big); SIZE[0] = 0;
  std::vector<int> text(n), want(43, 0); for (int i = 0; i < n; i++) want[text[i] = (int)(i * 2654435761u >> 16) % 43]++;
  int *ct = to_card(text), *c = on_card<int>(43), *list = on_card<int>(n); auto wrong = [&] { LAUNCHED(); auto v = to_host(c, 43); int w = 0; for (int k = 0; k < 43; k++) w += v[k] != want[k]; return w; };
  CHECK(cudaMemset(c, 0, 172)); count_characters<<<n / 256, 256>>>(ct, c, n); printf("counts of 43 characters, atomicAdd: wrong %d\n", wrong());
  CHECK(cudaMemset(c, 0, 172)); count_race<<<n / 256, 256>>>(ct, c, n); int w = wrong(); auto v = to_host(c, 43); long q = 0; for (int k : v) q += k; printf("counts of 43 characters, +=: wrong %d, together %ld of %d\n", w, q, n);
  report("counts of 43 characters", card_ms([&] { count_characters<<<n / 256, 256>>>(ct, c, n); }), 4.0 * n, n);
  int m = 0; for (int i = 0; i < n; i++) m += loss[i] == 5.5f; CHECK(cudaMemset(c, 0, 4)); collect<<<n / 256, 256>>>(x, c, list, n); LAUNCHED(); int found = to_host(c, 1)[0]; auto l = to_host(list, found); printf("losses of 5.5: found %d, right %d, first in the list: %d %d %d", found, m, l[0], l[1], l[2]);
  std::sort(l.begin(), l.end()); bool ok = true; for (int i = 0; i < found; i++) ok &= loss[l[i]] == 5.5f && (!i || l[i] != l[i - 1]); printf(", every one once: %s\n", ok ? "yes" : "NO");
  loss[777777] = 6.125f; CHECK(cudaMemcpy(x, loss.data(), 4.0 * n, cudaMemcpyHostToDevice)); CHECK(cudaMemset(s, 0, 4)); largest<<<n / 256, 256>>>(x, s, n); LAUNCHED(); printf("largest loss: %g, right 6.125\n", to_host(s, 1)[0]);
  count_in_block<<<n / 256, 256>>>(x, list); LAUNCHED(); auto z = to_host(list, n / 256); int bad = 0; for (int b = 0; b < n / 256; b++) { int k = 0; for (int t = 0; t < 256; t++) k += loss[b * 256 + t] > 5; bad += k != z[b]; } printf("__syncthreads_count, losses above 5 in block 0: %d; wrong blocks %d\n", z[0], bad);
}
