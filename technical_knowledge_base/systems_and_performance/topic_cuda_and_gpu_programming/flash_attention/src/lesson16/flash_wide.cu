// section 8: the kernel of flash.cu with twice as many queries for each warp. To run it, put it into flash.cu in place of flash and launch
//   flash_wide<<<dim3(places / 128, heads), 128>>>
// Longest thread blocks first, over all heads: change two lines of the kernel and the launch
//   int head = blockIdx.x * places * 64;
//   int row = places - 128 - blockIdx.y * 128;
//   flash_wide<<<dim3(heads, places / 128), 128>>>
// 32 queries for each warp, 128 for each thread block. Launch: dim3(places / 128, heads) thread blocks of 128 threads, places a multiple of 128.
__global__ void flash_wide(const bf16* Q, const bf16* K, const bf16* V, float* out, int places) {
  __shared__ __align__(16) bf16 q[128][64], k[64][64], v[64][64];
  int me = threadIdx.x, warp = me / 32, lane = me % 32, g = lane / 4, p = lane % 4 * 2;
  int head = blockIdx.y * places * 64;                  // where my head begins in memory
  int row = blockIdx.x * 128;                           // the first query of my thread block
  for (int j = 0; j < 8; j++) {                         // 128 queries, once
    int at = me * 8 + j * 1024;
    *(float4*)&q[at / 64][at % 64] = *(const float4*)&Q[head + row * 64 + at];
  }
  __syncthreads();
  unsigned a[2][4][4];                                  // my pairs of the 32 queries of my warp: m = 0 or 1 is the upper or lower 16
  for (int m = 0; m < 2; m++)
    for (int part = 0; part < 4; part++) deal_rows(a[m][part], &q[warp * 32 + m * 16 + lane % 16][part * 16 + lane / 16 * 8]);

  float most[4] = {-INFINITY, -INFINITY, -INFINITY, -INFINITY};   // for my four queries (two for each m)
  float sum[4] = {0, 0, 0, 0}, mix[2][8][4] = {};
  for (int tile = 0; tile < row + 128; tile += 64) {         // later tiles are left out
    float4 got_k[4], got_v[4];                          // 1. 64 keys and 64 values
    for (int j = 0; j < 4; j++) {
      int at = me * 8 + j * 1024;
      got_k[j] = *(const float4*)&K[head + tile * 64 + at];
      got_v[j] = *(const float4*)&V[head + tile * 64 + at];
    }
    for (int j = 0; j < 4; j++) {
      int at = me * 8 + j * 1024;
      *(float4*)&k[at / 64][at % 64] = got_k[j];
      *(float4*)&v[at / 64][at % 64] = got_v[j];
    }
    __syncthreads();

    float s[2][8][4] = {};                              // 2. each dealt piece of K serves two tensor core products more
    #pragma unroll
    for (int part = 0; part < 4; part++)
      #pragma unroll
      for (int n = 0; n < 4; n++) {
        unsigned x[4];
        deal_rows(x, &k[n * 16 + lane % 16][part * 16 + lane / 16 * 8]);
        unsigned left[2] = {x[0], x[2]}, right[2] = {x[1], x[3]};
        #pragma unroll
        for (int m = 0; m < 2; m++) {
          tensor_core(s[m][2 * n], a[m][part], left);
          tensor_core(s[m][2 * n + 1], a[m][part], right);
        }
      }

    unsigned w[2][4][4];
    #pragma unroll
    for (int m = 0; m < 2; m++) {                       // 3. to 5. as in flash, once for each m
      float now[2] = {most[2 * m], most[2 * m + 1]}, add[2] = {0, 0};
      #pragma unroll
      for (int n = 0; n < 8; n++)
        for (int i = 0; i < 4; i++) {
          int query = row + warp * 32 + m * 16 + g + i / 2 * 8, key = tile + n * 8 + p + i % 2;
          s[m][n][i] = key > query ? -INFINITY : s[m][n][i] / 8;
          now[i / 2] = fmaxf(now[i / 2], s[m][n][i]);
        }
      for (int r = 0; r < 2; r++) {
        now[r] = max_of_4(now[r]);
        float factor = expf(most[2 * m + r] - now[r]);
        sum[2 * m + r] *= factor;
        for (int n = 0; n < 8; n++) {
          mix[m][n][2 * r] *= factor;
          mix[m][n][2 * r + 1] *= factor;
        }
        most[2 * m + r] = now[r];
      }
      #pragma unroll
      for (int n = 0; n < 8; n++)
        for (int i = 0; i < 4; i++) {
          s[m][n][i] = expf(s[m][n][i] - now[i / 2]);
          add[i / 2] += s[m][n][i];
        }
      for (int r = 0; r < 2; r++) sum[2 * m + r] += sum_of_4(add[r]);
      #pragma unroll
      for (int n = 0; n < 4; n++) {
        float *s0 = s[m][2 * n], *s1 = s[m][2 * n + 1];
        w[m][n][0] = pair(s0[0], s0[1]);
        w[m][n][1] = pair(s0[2], s0[3]);
        w[m][n][2] = pair(s1[0], s1[1]);
        w[m][n][3] = pair(s1[2], s1[3]);
      }
    }

    #pragma unroll
    for (int n = 0; n < 4; n++)                         // 6. each dealt piece of V serves two more, too
      #pragma unroll
      for (int c = 0; c < 4; c++) {
        unsigned y[4];
        deal_columns(y, &v[n * 16 + lane % 16][c * 16 + lane / 16 * 8]);
        #pragma unroll
        for (int m = 0; m < 2; m++) {
          tensor_core(mix[m][2 * c], w[m][n], y);
          tensor_core(mix[m][2 * c + 1], w[m][n], y + 2);
        }
      }
    __syncthreads();
  }
  for (int m = 0; m < 2; m++)                           // divide once, at the end
    for (int n = 0; n < 8; n++)
      for (int i = 0; i < 4; i++)
        out[head + (row + warp * 32 + m * 16 + g + i / 2 * 8) * 64 + n * 8 + p + i % 2] = mix[m][n][i] / sum[2 * m + i / 2];
}
