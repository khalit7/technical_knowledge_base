// The same two sums on one core of the processor. usage: host; prints milliseconds, the middle of 5
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
double now() { return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
int main() {
  const int rows = 16384, cols = 16000, n = rows * cols; float *x = (float*)malloc(n * sizeof(float)), *out = (float*)malloc(rows * sizeof(float)); double total[2] = {0, 0};
  for (int i = 0; i < n; i++) x[i] = i % 7 - 3;
  for (int way = 0; way < 2; way++) { double t[5];
    for (int k = 0; k < 5; k++) { double a = now();
      if (way == 0) for (int row = 0; row < rows; row++) { float s = 0; for (int col = 0; col < cols; col++) s += x[row * cols + col]; out[row] = s; }
      else          for (int col = 0; col < cols; col++) { float s = 0; for (int row = 0; row < rows; row++) s += x[row * cols + col]; out[col] = s; }
      t[k] = now() - a; }
    std::sort(t, t + 5); for (int i = 0; i < (way ? cols : rows); i++) total[way] += out[i];
    printf("%s | %.0f ms\n", way ? "columns, one after the other" : "rows, one after the other", t[2]); }
  printf("sum of all sums | %s\n", total[0] == total[1] ? "equal" : "DIFFERENT"); }
