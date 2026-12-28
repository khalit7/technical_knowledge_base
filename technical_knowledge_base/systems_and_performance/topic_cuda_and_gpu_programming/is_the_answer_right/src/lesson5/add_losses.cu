// lesson 4's right kernel, as printed there (mean_right.cu); printed.py puts it into the routine for a sum
__global__ void add_losses(const float* loss, float* sum, int n) {
  __shared__ float s[256];
  int t = threadIdx.x;
  int i = blockIdx.x * blockDim.x + t;
  s[t] = i < n ? loss[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(&sum[0], s[0]);
}
