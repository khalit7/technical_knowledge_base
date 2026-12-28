// Variants of the fifth rung: places of k in a tile, turns of the loop written out, 1 = the next numbers are read before the last ones are used. Line 1 is the page's kernel. Each answer is checked against cuBLAS (largest difference). D must divide 4,096.
#include "bench.h"
const int P=8,T=128;
template <int D,int U,int M> __global__ void patch(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ __align__(16) float a[D][T], b[D][T];
  int me = threadIdx.y * 16 + threadIdx.x, row = blockIdx.y * T, col = blockIdx.x * T, r = threadIdx.y * P, c = threadIdx.x * P; float sum[P][P] = {};
  float xn[P], yn[P];
  for (int first = 0; first < inner; first += D) {
    for (int i = me * 4; i < D * T; i += 1024) {
      float4 p = *(const float4*)&A[(row + i / D) * inner + first + i % D];
      a[i % D][i / D] = p.x; a[i % D + 1][i / D] = p.y; a[i % D + 2][i / D] = p.z; a[i % D + 3][i / D] = p.w;
      *(float4*)&b[i / T][i % T] = *(const float4*)&B[(first + i / T) * cols + col + i % T]; }
    __syncthreads();
    if (M == 0) {
    #pragma unroll U
    for (int k = 0; k < D; k++) {
      #pragma unroll
      for (int i = 0; i < P; i++)
        #pragma unroll
        for (int j = 0; j < P; j++) sum[i][j] += a[k][r + i] * b[k][c + j]; }
    } else {  // read the next 16 before calculating with the last 16
      #pragma unroll
      for (int i = 0; i < P; i++) { xn[i] = a[0][r + i]; yn[i] = b[0][c + i]; }
      #pragma unroll U
      for (int k = 0; k < D; k++) {
        float x[P], y[P];
        #pragma unroll
        for (int i = 0; i < P; i++) { x[i] = xn[i]; y[i] = yn[i]; }
        if (k + 1 < D) 
        #pragma unroll
          for (int i = 0; i < P; i++) { xn[i] = a[k+1][r + i]; yn[i] = b[k+1][c + i]; }
        #pragma unroll
        for (int i = 0; i < P; i++)
          #pragma unroll
          for (int j = 0; j < P; j++) sum[i][j] += x[i] * y[j]; }
    }
    __syncthreads(); }
  for (int i = 0; i < P; i++) for (int j = 0; j < P; j++) C[(row + r + i) * cols + col + c + j] = sum[i][j];
}
int main(){ const int n=4096; float *A=randoms((size_t)n*n,1),*B=randoms((size_t)n*n,2),*C=room((size_t)n*n), one=1, zero=0; cublasHandle_t h; BLAS(cublasCreate(&h));
BLAS(cublasSgemm(h,CUBLAS_OP_N,CUBLAS_OP_N,n,n,n,&one,B,n,A,n,&zero,C,n)); std::vector<float> want=back(C,(size_t)n*n);
#define R(D,U,M) { static_assert(n%D==0); CHECK(cudaMemset(C,255,(size_t)n*n*4)); double us=middle([&]{patch<D,U,M><<<dim3(32,32),dim3(16,16)>>>(A,B,C,n,n,n);}); printf(#D " " #U " " #M " %.0f | %.1e\n", us, most(back(C,(size_t)n*n),want)); fflush(stdout); }
R(32,1,0) R(32,2,0) R(32,4,0) R(32,8,0) R(16,4,0) R(16,16,0) R(16,1,0) R(32,1,1) R(32,2,1) R(32,4,1) R(32,8,1) }
