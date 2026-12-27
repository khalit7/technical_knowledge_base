// Is the comparison in workers.cu fair to the processor? One core, used as well as we can: 256 independent chains, several calculated by each instruction.
// build: g++ -O3 -march=native -ffp-contract=fast one_core.cpp -o one_core
#include <algorithm>
#include <chrono>
#include <cstdio>
int main() {
  const int chains = 256, rounds = 100000; volatile float va = 0.5f, vb = 1; double t[41]; float sum = 0;
  for (double& d : t) {
    float v[chains], a = va, b = vb; for (int k = 0; k < chains; k++) v[k] = k;
    auto s = std::chrono::steady_clock::now();
    for (int k = 0; k < chains; k += 128) { float w[128]; for (int j = 0; j < 128; j++) w[j] = v[k + j];
      for (int r = 0; r < rounds; r++) for (int j = 0; j < 128; j++) w[j] = w[j] * a + b;
      for (int j = 0; j < 128; j++) v[k + j] = w[j]; }
    d = std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - s).count(); for (float w : v) sum += w;
  }
  std::sort(t, t + 41); double one = t[20] / chains;
  printf("one core, %d chains: %.1f us, %.3f us for each chain (%g)\n261,120 chains, by hand: %.0f us on one core, %.0f us on 16 cores that share them perfectly\n", chains, t[20], one, sum, one * 261120, one * 261120 / 16);
}
