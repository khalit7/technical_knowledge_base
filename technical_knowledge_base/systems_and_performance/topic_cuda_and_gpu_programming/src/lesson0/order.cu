// In which order do the threads come? Every thread draws a ticket from one shared counter (atomicAdd: nobody can come in between) and writes it down.
#include "../world/kit.h"
__global__ void draw(int* counter, int* ticket, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) ticket[i] = atomicAdd(counter, 1); }
void run(int n, int threads, int show) {
  int *counter = on_card<int>(1), *ticket = on_card<int>(n);
  for (int launch = 1; launch <= 4; launch++) {
    CHECK(cudaMemset(counter, 0, 4)); draw<<<(n + threads - 1) / threads, threads>>>(counter, ticket, n); LAUNCHED();
    std::vector<int> t = to_host(ticket, n), who(n, -1); for (int i = 0; i < n; i++) who[t[i]] = i;
    long later = 0; for (int k = 1; k < n; k++) later += who[k] < who[k - 1];
    printf("%d threads, blocks of %d, launch %d, first to come:", n, threads, launch); for (int k = 0; k < show; k++) printf(" %d", who[k]);
    int blocks = 0, last = -1; printf(" | blocks in order of coming:"); for (int k = 0; k < n && blocks < show; k++) if (who[k] / threads != last) { last = who[k] / threads; printf(" %d", last); blocks++; }
    printf(" | last: %d\n", who[n - 1]);
  }
}
int main() { run(10, 4, 10); run(1000000, 256, 8); }
