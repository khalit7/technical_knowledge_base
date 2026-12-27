// Sections 6 and 8: how far apart do two small arrays start on the card, and what gives int times int on the processor when the result does not fit?
#include <cstdio>
#include "../../../src/world/kit.h"
int main() {
  float* p[4]; for (auto& q : p) CHECK(cudaMalloc(&q, 43 * sizeof(float)));
  printf("arrays of 172 bytes start this many bytes after the one before:"); for (int k = 1; k < 4; k++) printf(" %lld", (long long)((char*)p[k] - (char*)p[k - 1])); printf("\n");
  volatile int side[] = {50000, 70000};
  for (int k = 0; k < 2; k++) { int rows = side[k], cols = side[k]; int n = rows * cols; printf("%d x %d as an int on the processor: %d\n", rows, cols, n); }
}
