// The rungs of lesson 14, one change at a time; and the rounds: our fastest kernel with other numbers of rows. Row by row in memory.
#include "bench.h"
__global__ void plain(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  int row = blockIdx.y * 16 + threadIdx.y, col = blockIdx.x * 16 + threadIdx.x; float sum = 0;
  for (int k = 0; k < inner; k++) sum += A[row * inner + k] * B[k * cols + col];
  C[row * cols + col] = sum;
}
__global__ void tiled(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[16][16], b[16][16]; int r = threadIdx.y, c = threadIdx.x, row = blockIdx.y * 16 + r, col = blockIdx.x * 16 + c; float sum = 0;
  for (int first = 0; first < inner; first += 16) {
    a[r][c] = A[row * inner + first + c]; b[r][c] = B[(first + r) * cols + col]; __syncthreads();
    for (int k = 0; k < 16; k++) sum += a[r][k] * b[k][c];
    __syncthreads(); }
  C[row * cols + col] = sum;
}
// lesson 9's kernel; F numbers are fetched by one read (1: as in lesson 9)
template <int P, int F> __global__ void patch(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  const int T = 16 * P; __shared__ __align__(16) float a[32][T], b[32][T];
  int me = threadIdx.y * 16 + threadIdx.x, row = blockIdx.y * T, col = blockIdx.x * T, r = threadIdx.y * P, c = threadIdx.x * P; float sum[P][P] = {};
  for (int first = 0; first < inner; first += 32) {
    if (F == 1) for (int i = me; i < 32 * T; i += 256) {
      a[i % 32][i / 32] = A[(row + i / 32) * inner + first + i % 32];
      b[i / T][i % T] = B[(first + i / T) * cols + col + i % T]; }
    else for (int i = me * 4; i < 32 * T; i += 1024) {
      float4 p = *(const float4*)&A[(row + i / 32) * inner + first + i % 32];
      a[i % 32][i / 32] = p.x; a[i % 32 + 1][i / 32] = p.y; a[i % 32 + 2][i / 32] = p.z; a[i % 32 + 3][i / 32] = p.w;
      *(float4*)&b[i / T][i % T] = *(const float4*)&B[(first + i / T) * cols + col + i % T]; }
    __syncthreads();
    for (int k = 0; k < 32; k++) {
      #pragma unroll
      for (int i = 0; i < P; i++)
        #pragma unroll
        for (int j = 0; j < P; j++) sum[i][j] += a[k][r + i] * b[k][c + j]; }
    __syncthreads(); }
  for (int i = 0; i < P; i++) for (int j = 0; j < P; j++) C[(row + r + i) * cols + col + c + j] = sum[i][j];
}
int main(int argc, char** argv) {
  cublasHandle_t h; BLAS(cublasCreate(&h)); float one = 1, zero = 0; bool rounds = argc > 1;
  const int n = 4096, m = rounds ? 6144 : n; float *A = randoms((size_t)m * n, 1), *B = randoms((size_t)n * n, 2), *C = room((size_t)m * n);
  if (rounds && argv[1][0] == '2') {                           // the GPT's wide layer with 2 x 2 results per thread, beside 4 x 4
    const int r = 512, k = 256, c = 1024; float *a = randoms((size_t)r * k, 1), *b = randoms((size_t)k * c, 2), *y = room((size_t)r * c); BLAS(cublasSgemm(h, CUBLAS_OP_N, CUBLAS_OP_N, c, r, k, &one, b, c, a, k, &zero, y, c)); std::vector<float> want = back(y, (size_t)r * c);
    double t2 = middle([&] { patch<2, 4><<<dim3(c / 32, r / 32), dim3(16, 16)>>>(a, b, y, r, k, c); }), d2 = most(back(y, (size_t)r * c), want), t4 = middle([&] { patch<4, 4><<<dim3(c / 64, r / 64), dim3(16, 16)>>>(a, b, y, r, k, c); });
    printf("wide layer | 2 x 2 %.1f | 4 x 4 %.1f | largest difference %.1e\n", t2, t4, d2); return 0;
  }
  if (!rounds) {
    for (int g = 0; g < 4; g++) {                             // by size: ours with 4 x 4 and 8 x 8 results, four numbers per read, and cuBLAS; 0 is the GPT's wide layer
      const int R[] = {512, 1024, 2048, 8192}, K[] = {256, 1024, 2048, 8192}, N[] = {1024, 1024, 2048, 8192}, r = R[g], k = K[g], c = N[g]; float *a = randoms((size_t)r * k, 1), *b = randoms((size_t)k * c, 2), *y = room((size_t)r * c);
      auto lib = [&] { BLAS(cublasSgemm(h, CUBLAS_OP_N, CUBLAS_OP_N, c, r, k, &one, b, c, a, k, &zero, y, c)); }; lib(); std::vector<float> want = back(y, (size_t)r * c);
      double t4 = middle([&] { patch<4, 4><<<dim3(c / 64, r / 64), dim3(16, 16)>>>(a, b, y, r, k, c); }), d4 = most(back(y, (size_t)r * c), want), t8 = middle([&] { patch<8, 4><<<dim3(c / 128, r / 128), dim3(16, 16)>>>(a, b, y, r, k, c); }), d8 = most(back(y, (size_t)r * c), want), tp = g ? 0 : middle([&] { plain<<<dim3(c / 16, r / 16), dim3(16, 16)>>>(a, b, y, r, k, c); }), t41 = g ? 0 : middle([&] { patch<4, 1><<<dim3(c / 64, r / 64), dim3(16, 16)>>>(a, b, y, r, k, c); });
      printf("size %d x %d x %d | 4 x 4 %.1f | 8 x 8 %.1f | cuBLAS %.1f | plain %.1f | 4 x 4, one number per read %.1f | largest differences %.1e %.1e\n", r, k, c, t4, t8, middle(lib), tp, t41, d4, d8); fflush(stdout); CHECK(cudaFree(a)); CHECK(cudaFree(b)); CHECK(cudaFree(y)); }
    auto lib = [&] { BLAS(cublasSgemm(h, CUBLAS_OP_N, CUBLAS_OP_N, n, n, n, &one, B, n, A, n, &zero, C, n)); };
    struct { const char* name; std::function<void()> go; } K[] = {{"plain", [&] { plain<<<dim3(n / 16, n / 16), dim3(16, 16)>>>(A, B, C, n, n, n); }}, {"tiles of 16", [&] { tiled<<<dim3(n / 16, n / 16), dim3(16, 16)>>>(A, B, C, n, n, n); }},
      {"4 x 4 results", [&] { patch<4, 1><<<dim3(n / 64, n / 64), dim3(16, 16)>>>(A, B, C, n, n, n); }}, {"8 x 8 results", [&] { patch<8, 1><<<dim3(n / 128, n / 128), dim3(16, 16)>>>(A, B, C, n, n, n); }},
      {"8 x 8 results, four numbers per read", [&] { patch<8, 4><<<dim3(n / 128, n / 128), dim3(16, 16)>>>(A, B, C, n, n, n); }}, {"cuBLAS", lib}};
    lib(); std::vector<float> want = back(C, (size_t)n * n);
    for (auto& k : K) { CHECK(cudaMemset(C, 255, (size_t)n * n * 4)); double us = middle(k.go); printf("%s | %.0f | %.2e\n", k.name, us, most(back(C, (size_t)n * n), want)); fflush(stdout); }
  } else for (int r = argc > 2 ? 30 : 9; r <= (argc > 2 ? 33 : 45); r++) {   // a third word: only 3,840 to 4,224 rows, for the counter
    int R = r * 128; double a = middle([&] { patch<8, 4><<<dim3(32, r), dim3(16, 16)>>>(A, B, C, R, n, n); }), b = middle([&] { BLAS(cublasSgemm(h, CUBLAS_OP_N, CUBLAS_OP_N, n, R, n, &one, B, n, A, n, &zero, C, n)); });
    printf("%d rows | %d thread blocks | ours %.0f | cuBLAS %.0f\n", R, r * 32, a, b); fflush(stdout);
  }
}
