// Special values: three ways to write ReLU, and two ways to compare with a reference.
#include <cstdio>
#include <cmath>
#include <cuda_runtime.h>

__global__ void relu(const float* x, float* a, float* b, float* c, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    a[i] = x[i] > 0 ? x[i] : 0;
    b[i] = fmaxf(x[i], 0);
    c[i] = x[i] < 0 ? 0 : x[i];
  }
}
// WRONG on purpose: NaN is not larger than anything
int careless(const float* y, const float* want, int n, float limit) {
  int wrong = 0;
  for (int i = 0; i < n; i++) if (fabsf(y[i] - want[i]) > limit * fabsf(want[i])) wrong++;
  return wrong;
}
bool close_enough(float got, float want, float limit) {
  if (got == want) return true;                      // the same, also -inf and -inf
  if (isnan(got) && isnan(want)) return true;        // both NaN
  return isfinite(want) && fabsf(got - want) <= limit * fabsf(want);
}
int main() {
  const int n = 5;
  float x[n] = {2.5f, -1.5f, 0, -INFINITY, NAN}, out[3][n], *cx, *c;
  cudaMalloc(&cx, n * sizeof(float)); cudaMalloc(&c, 3 * n * sizeof(float));
  cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice);
  relu<<<1, 256>>>(cx, c, c + n, c + 2 * n, n);
  if (cudaGetLastError()) printf("the launch failed\n");
  cudaMemcpy(out, c, 3 * n * sizeof(float), cudaMemcpyDeviceToHost);
  const char* name[] = {"x > 0 ? x : 0", "fmaxf(x, 0)", "x < 0 ? 0 : x"};
  printf("x:"); for (float v : x) printf(" %g", v);
  for (int k = 0; k < 3; k++) { printf("\n%s:", name[k]); for (float v : out[k]) printf(" %g", v); }
  float right[4] = {1, 2, 3, 4}, nans[4] = {NAN, NAN, NAN, NAN};
  printf("\nfour NaN against 1 2 3 4: careless %d wrong\n", careless(nans, right, 4, 1e-5f));
  float want[n]; for (int i = 0; i < n; i++) want[i] = x[i] < 0 ? 0 : x[i];
  for (int k = 0; k < 3; k++) { int wrong = 0; for (int i = 0; i < n; i++) if (!close_enough(out[k][i], want[i], 1e-5f)) wrong++; printf("%s: close_enough says wrong: %d\n", name[k], wrong); }
  struct { float got, want; } pair[] = {{3032.501953f, 3032.501884f}, {3031, 3032.5f}, {NAN, 5}, {5, NAN}, {NAN, NAN}, {-INFINITY, -INFINITY}, {5, -INFINITY}, {0, -INFINITY}, {INFINITY, -INFINITY}, {-1e9f, -INFINITY}, {-INFINITY, 5}, {0, 0}};
  for (auto p : pair) printf("got %g, wanted %g: %s\n", p.got, p.want, close_enough(p.got, p.want, 1e-5f) ? "right" : "wrong");
}
