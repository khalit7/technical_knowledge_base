// how far the page's sum strays from the exact one: 500 launches for each number of thread blocks. 134,217,728 losses (rounding expected), then 1,048,576 (every partial sum fits float32 exactly: must be equal)
#define main sum_main
#include "sum.cu"
#undef main
int main() {
  const int N = 134217728; float* h = new float[N]; for (int i = 0; i < N; i++) h[i] = i * 7 % 23 * 0.25f;
  float *x, *s, got; CHECK(cudaMalloc(&x, N * 4ll)); CHECK(cudaMalloc(&s, 4)); CHECK(cudaMemcpy(x, h, N * 4ll, cudaMemcpyHostToDevice));
  for (int n : {N, 1048576}) { double right = 0; for (int i = 0; i < n; i++) right += h[i];
    for (int b : {524288, 131072, 32768, 2048, 512, 128}) { double worst = 0; int over = 0; for (int k = 0; k < 500; k++) { CHECK(cudaMemset(s, 0, 4)); add_losses<<<b, 256>>>(x, s, n); CHECK(cudaGetLastError()); CHECK(cudaMemcpy(&got, s, 4, cudaMemcpyDeviceToHost)); double d = fabs(got - right); if (d > worst) worst = d; if (d > 1e-6 * right) over++; }
      printf("%d losses, %d blocks: largest difference %.2f of %.2f, one part in %.0f; %d of 500 over one in a million\n", n, b, worst, right, worst ? right / worst : 0, over); fflush(stdout); } }
}
