// What the first calls of cuBLAS cost, on the processor's clock, each waited for. One program start = one set of numbers.
#include "bench.h"
#include <chrono>
int main() {
  float *A = randoms(4096ull * 4096, 1), *B = randoms(4096ull * 4096, 2), *C = room(4096ull * 4096); float one = 1, zero = 0; cublasHandle_t h;
  auto say = [](const char* s, std::function<void()> f) { CHECK(cudaDeviceSynchronize()); auto a = std::chrono::steady_clock::now(); f(); CHECK(cudaDeviceSynchronize()); printf("%s | %.2f\n", s, std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - a).count()); };
  auto mm = [&](int R, int K, int N) { BLAS(cublasSgemm(h, CUBLAS_OP_N, CUBLAS_OP_N, N, R, K, &one, B, N, A, K, &zero, C, N)); };
  say("cublasCreate", [&] { BLAS(cublasCreate(&h)); });
  for (int k = 0; k < 3; k++) say("512 x 256 x 1024", [&] { mm(512, 256, 1024); });
  for (int k = 0; k < 3; k++) say("4096 x 4096 x 4096", [&] { mm(4096, 4096, 4096); });
  for (int k = 0; k < 3; k++) say("4096 x 4096 x 4000", [&] { mm(4096, 4096, 4000); });
}
