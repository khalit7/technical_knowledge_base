/* far.c MB: jumps through memory in a random order, one jump per page of 4,096 bytes, each address read from the last one; ns per jump, middle of 21 repeats. gcc -O2 -Wall */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <time.h>
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static int up(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return (x > y) - (x < y); }
int main(int argc, char **argv) {
    for (int huge = 0; huge < 2; huge++) {
        long n = atol(argv[1]) * 256, *o = malloc(n * sizeof *o); srand48(1);
        char *m0 = mmap(0, (n + 512) * 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0), *m = (char *)(((long)m0 + (2 << 20) - 1) & -(2L << 20));
        madvise(m, n * 4096, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE);
        for (long i = 0; i < n; i++) o[i] = i;
        for (long i = n - 1; i > 0; i--) { long j = drand48() * i, t = o[i]; o[i] = o[j]; o[j] = t; }
        /* the place in the page varies, so that not all jumps compete for the same few places of the CPU's caches */
        #define AT(p) ((void **)(m + (p) * 4096 + ((p) * 2654435761UL % 64) * 64))
        for (long i = 0; i < n; i++) *AT(o[i]) = AT(o[(i + 1) % n]);
        double r[21]; void **p = AT(o[0]); for (long i = 0; i < n; i++) p = *p;
        for (int j = 0; j < 21; j++) { double t = now(); for (long i = 0; i < 1000000; i++) p = *p; r[j] = (now() - t) / 1e6; }
        qsort(r, 21, sizeof *r, up); printf("%s pages %.1f (%.1f to %.1f)%s\n", huge ? "huge" : "small", r[10], r[2], r[18], p ? "" : " "); munmap(m0, (n + 512) * 4096); free(o);
    }
    return 0;
}
