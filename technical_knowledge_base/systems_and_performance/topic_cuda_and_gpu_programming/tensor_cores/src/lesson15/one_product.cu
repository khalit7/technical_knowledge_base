// one matmul of (16 x 16) @ (16 x 8) numbers with one instruction of one warp
#include <cstdio>
#include <cstdlib>
#include <cuda_bf16.h>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

typedef __nv_bfloat16 bf16;      // CUDA's name for a bfloat16, made shorter

// C += A @ B, for A 16 x 16, B 16 x 8, C 16 x 8. All 32 lanes of a warp call it together.
// c: my 4 numbers of C.  a: my 8 numbers of A, two in each.  b: my 4 numbers of B, two in each.
__device__ void tensor_core(float* c, const unsigned* a, const unsigned* b) {
  asm volatile(
      "mma.sync.aligned.m16n8k16.row.col.f32.bf16.bf16.f32 "
      "{%0, %1, %2, %3}, {%4, %5, %6, %7}, {%8, %9}, {%0, %1, %2, %3};"
      : "+f"(c[0]), "+f"(c[1]), "+f"(c[2]), "+f"(c[3])
      : "r"(a[0]), "r"(a[1]), "r"(a[2]), "r"(a[3]), "r"(b[0]), "r"(b[1]));
}

// two numbers of 16 bits side by side in one register
__device__ unsigned pair(bf16 low, bf16 high) {
  __align__(4) bf16 two[2] = {low, high};
  return *(unsigned*)two;
}

// wrong: every lane takes the next numbers in memory
__global__ void as_one_would_guess(const bf16* A, const bf16* B, float* C) {
  int lane = threadIdx.x;
  unsigned a[4], b[2];
  for (int i = 0; i < 4; i++) a[i] = pair(A[lane * 8 + 2 * i], A[lane * 8 + 2 * i + 1]);
  for (int i = 0; i < 2; i++) b[i] = pair(B[lane * 4 + 2 * i], B[lane * 4 + 2 * i + 1]);
  float c[4] = {0, 0, 0, 0};
  tensor_core(c, a, b);
  for (int i = 0; i < 4; i++) C[lane * 4 + i] = c[i];
}

__global__ void one_product(const bf16* A, const bf16* B, float* C) {
  int lane = threadIdx.x;
  int g = lane / 4;              // my group of four, 0 to 7
  int p = lane % 4 * 2;          // my pair: 0, 2, 4 or 6
  unsigned a[4], b[2];
  a[0] = pair(A[g * 16 + p], A[g * 16 + p + 1]);                      // row g
  a[1] = pair(A[(g + 8) * 16 + p], A[(g + 8) * 16 + p + 1]);          // row g + 8
  a[2] = pair(A[g * 16 + p + 8], A[g * 16 + p + 9]);                  // row g, 8 columns further
  a[3] = pair(A[(g + 8) * 16 + p + 8], A[(g + 8) * 16 + p + 9]);      // row g + 8, 8 columns further
  b[0] = pair(B[p * 8 + g], B[(p + 1) * 8 + g]);                      // column g
  b[1] = pair(B[(p + 8) * 8 + g], B[(p + 9) * 8 + g]);                // column g, 8 rows further
  float c[4] = {0, 0, 0, 0};
  tensor_core(c, a, b);
  C[g * 8 + p] = c[0];                                                // row g
  C[g * 8 + p + 1] = c[1];
  C[(g + 8) * 8 + p] = c[2];                                          // row g + 8
  C[(g + 8) * 8 + p + 1] = c[3];
}

int main() {
  bf16 A[256], B[128];
  float C[128], right[128];
  for (int i = 0; i < 256; i++) A[i] = __float2bfloat16(i * 37 % 256 - 100);   // 256 different whole numbers
  for (int i = 0; i < 128; i++) B[i] = __float2bfloat16(i * 29 % 128 - 50);    // 128 different ones
  for (int r = 0; r < 16; r++)                    // the slow and clear way
    for (int c = 0; c < 8; c++) {
      right[r * 8 + c] = 0;
      for (int k = 0; k < 16; k++)
        right[r * 8 + c] += __bfloat162float(A[r * 16 + k]) * __bfloat162float(B[k * 8 + c]);
    }
  bf16 *cA, *cB;
  float* cC;
  CHECK(cudaMalloc(&cA, sizeof(A)));
  CHECK(cudaMalloc(&cB, sizeof(B)));
  CHECK(cudaMalloc(&cC, sizeof(C)));
  CHECK(cudaMemcpy(cA, A, sizeof(A), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cB, B, sizeof(B), cudaMemcpyHostToDevice));

  for (int what = 0; what < 2; what++) {
    CHECK(cudaMemset(cC, 255, sizeof(C)));        // old results must not look right
    if (what == 0) as_one_would_guess<<<1, 32>>>(cA, cB, cC);
    if (what == 1) one_product<<<1, 32>>>(cA, cB, cC);
    CHECK(cudaGetLastError());
    CHECK(cudaMemcpy(C, cC, sizeof(C), cudaMemcpyDeviceToHost));
    int wrong = 0;
    for (int i = 0; i < 128; i++) wrong += !(C[i] == right[i]);
    printf("%-19s C starts with %6.0f %6.0f %6.0f, right is %6.0f %6.0f %6.0f. Wrong: %d of 128\n",
           what == 0 ? "as one would guess:" : "one_product:", C[0], C[1], C[2], right[0], right[1], right[2], wrong);
  }
}
