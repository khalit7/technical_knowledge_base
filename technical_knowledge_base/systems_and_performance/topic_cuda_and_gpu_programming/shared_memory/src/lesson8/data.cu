// cuBLAS, 4,096 cubed: the same launch on random numbers from -1 to 1 and on the small whole numbers of the page's programs.
#include "../../../src/world/kit.h"
#include <cublas_v2.h>
int main() {
  cublasHandle_t lib; cublasCreate(&lib); const int n = 4096; float one = 1, zero = 0, *c = on_card<float>(n * n);
  for (int whole = 0; whole < 2; whole++) {
    std::vector<float> a = numbers(n * n, 1), b = numbers(n * n, 2); if (whole) for (int i = 0; i < n * n; i++) { a[i] = i * 7LL % 23 - 11; b[i] = i * 5LL % 19 - 9; }
    float *A = to_card(a), *B = to_card(b); printf("%s | %.2f\n", whole ? "whole numbers" : "random numbers", 1e3 * card_ms([&] { cublasSgemm(lib, CUBLAS_OP_N, CUBLAS_OP_N, n, n, n, &one, B, n, A, n, &zero, c, n); })); cudaFree(A); cudaFree(B);
  }
}
