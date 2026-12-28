// each number has its own count of turns
__global__ void follow(const float* x, float* y, const int* turns, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i >= n) return;
  float v = x[i];
  for (int k = 0; k < turns[i]; k++) v = v * 0.99f + 0.01f;
  y[i] = v;
}
