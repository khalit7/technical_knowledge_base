// section 7's loop in CUDA C++ for Python (loops.py), any size of thread block: as in turns.cu, and with finished numbers held still, as Triton's tl.where does
#include "turns.cu"
__device__ int warp_max(int v) { for (int d = 16; d > 0; d /= 2) v = max(v, __shfl_xor_sync(0xffffffff, v, d)); return v; }
__global__ void follow_held(const float* x, float* y, const int* turns, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  bool inside = i < n;
  float v = inside ? x[i] : 0;
  int left = inside ? turns[i] : 0, most = warp_max(left);
  for (int k = 0; k < most; k++) v = k < left ? v * 0.99f + 0.01f : v;
  if (inside) y[i] = v;
}
extern "C" void run_turns(const float* x, float* y, const int* turns, int n, int block) { follow<<<(n + block - 1) / block, block>>>(x, y, turns, n); }
extern "C" void run_turns_held(const float* x, float* y, const int* turns, int n, int block) { follow_held<<<(n + block - 1) / block, block>>>(x, y, turns, n); }
