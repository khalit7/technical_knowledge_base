// The truth for the live box: small and large launches in which every thread reports. Counts: threads, threads with work, places written by the test on i only that belong to another cell.
#include "../../../src/world/kit.h"
__global__ void count(int* hits, int* c, int rows, int cols) {      // c: with work, passes the test on i alone, passes it wrongly
  int row = blockIdx.y * blockDim.y + threadIdx.y, col = blockIdx.x * blockDim.x + threadIdx.x, i = row * cols + col; bool in = row < rows && col < cols, one = i < rows * cols;
  if (in) { atomicAdd(&c[0], 1); atomicAdd(&hits[i], 1); } if (one) atomicAdd(&c[1], 1); if (one && !in) atomicAdd(&c[2], 1); }
int main() {
  printf("rows cols block_rows block_cols grid_rows grid_cols threads work wrongly_passing every_place_once\n");
  int M[][2] = {{1, 10}, {1, 1000}, {1, 257}, {3, 6}, {4, 8}, {5, 7}, {10, 3}, {64, 43}, {64, 64}, {512, 43}, {448, 43}, {512, 1024}}, S[][2] = {{1, 4}, {2, 4}, {4, 4}, {1, 32}, {8, 8}, {1, 256}, {16, 16}, {8, 32}};
  for (auto& m : M) for (auto& s : S) { int R = m[0], C = m[1]; dim3 g((C + s[1] - 1) / s[1], (R + s[0] - 1) / s[0]), b(s[1], s[0]); int *h = on_card<int>(R * C), *c = on_card<int>(3); CHECK(cudaMemset(h, 0, R * C * 4)); CHECK(cudaMemset(c, 0, 12));
    count<<<g, b>>>(h, c, R, C); LAUNCHED(); auto H = to_host(h, R * C); auto K = to_host(c, 3); bool once = std::all_of(H.begin(), H.end(), [](int v) { return v == 1; }); cudaFree(h); cudaFree(c);
    printf("%d %d %d %d %d %d %d %d %d %s\n", R, C, s[0], s[1], g.y, g.x, g.x * g.y * b.x * b.y, K[0], K[2], once ? "yes" : "NO"); }
}
