/* l9_membw.c: how fast can the desk's CPU read its own memory (DDR5)? A read-only stream over a 4 GiB array.
   Built and run by l9_runs.py (step membw):  gcc -O3 -march=native -fopenmp l9_membw.c -o membw ; ./membw <threads> <repeats>
   Each thread sums its own contiguous share of the array (first touched by the same thread, so its pages are its own);
   one pass reads 4 GiB; GB/s = bytes read / 1e9 / seconds. Prints one JSON line: threads, every pass's GB/s. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <omp.h>
#define N (512ull * 1024 * 1024) /* 512 Mi uint64 = 4 GiB */
int main(int argc, char **argv) {
  int th = argc > 1 ? atoi(argv[1]) : 8, rep = argc > 2 ? atoi(argv[2]) : 5;
  omp_set_num_threads(th);
  uint64_t *a = aligned_alloc(64, N * sizeof(uint64_t));
  if (!a) return 1;
#pragma omp parallel for schedule(static)
  for (uint64_t i = 0; i < N; i++) a[i] = i;
  volatile uint64_t sink = 0;
  printf("{\"threads\": %d, \"bytes\": %llu, \"gbs\": [", th, (unsigned long long)(N * sizeof(uint64_t)));
  for (int r = 0; r < rep + 1; r++) {          /* pass 0 is a warm-up, not printed */
    double t0 = omp_get_wtime();
    uint64_t s = 0;
#pragma omp parallel for schedule(static) reduction(+:s)
    for (uint64_t i = 0; i < N; i++) s += a[i];
    double t = omp_get_wtime() - t0;
    sink += s;
    if (r) printf("%s%.2f", r > 1 ? ", " : "", N * sizeof(uint64_t) / 1e9 / t);
  }
  printf("]}\n");
  free(a);
  return (int)(sink & 0);
}
