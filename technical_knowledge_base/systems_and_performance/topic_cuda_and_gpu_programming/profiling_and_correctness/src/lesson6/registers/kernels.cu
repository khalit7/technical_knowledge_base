extern "C" __global__ void work_order(const float* x, float* y, float a, float b, int steps) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; float v = x[i];
  #pragma unroll 64
  for (int k = 0; k < steps; k++) v = v * a + b;
  y[i] = v; }
extern "C" __global__ void work(const float* x, float* y, int steps, float a, float b) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; float v = x[i];
  #pragma unroll 64
  for (int k = 0; k < steps; k++) v = v * a + b;
  y[i] = v; }
