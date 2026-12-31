/* A walk from page to page in a shuffled order: each read finds the address of the next one, so no read can start before the last has ended.
   far PAGES small|huge READS REPEATS   prints the time for one read (median of the repeats) */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static int cmp(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return (x > y) - (x < y); }

int main(int argc, char **argv) {
    long pages = atol(argv[1]), reads = atol(argv[3]), repeats = atol(argv[4]);
    size_t bytes = pages * 4096, big = 2097152;
    char *raw = mmap(NULL, bytes + big, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    char *m = (char *)(((unsigned long)raw + big - 1) / big * big);
    madvise(m, bytes, !strcmp(argv[2], "huge") ? MADV_HUGEPAGE : MADV_NOHUGEPAGE);
    int *order = malloc(pages * sizeof(int));
    for (long i = 0; i < pages; i++) order[i] = i;
    srand(8);
    for (long i = pages - 1; i > 0; i--) { long j = rand() % (i + 1); int t = order[i]; order[i] = order[j]; order[j] = t; }
#define AT(i) (void **)(m + (long)order[i] * 4096 + (order[i] % 64) * 64)          /* one place in each page, not always the same one */
    for (long i = 0; i < pages; i++) *AT(i) = AT((i + 1) % pages);
    double t[101]; void **p = AT(0);
    for (long i = 0; i < (reads ? pages : 0); i++) p = *(void *volatile *)p;             /* once round before the clock starts */
    for (long k = 0; k < repeats; k++) { double t0 = now(); for (long i = 0; i < reads; i++) p = *(void *volatile *)p; t[k] = reads ? (now() - t0) / reads : 0; }
    qsort(t, repeats, sizeof(double), cmp);
    long hugekb = 0; char line[256]; FILE *f = fopen("/proc/self/smaps_rollup", "r");
    while (fgets(line, sizeof line, f)) sscanf(line, "AnonHugePages: %ld", &hugekb);
    printf("%ld pages, %s, %ld reads: median %.2f ns (%.2f to %.2f, %ld repeats); %ld KiB in huge pages\n", pages, argv[2], reads, t[repeats / 2], t[0], t[repeats - 1], repeats, hugekb);
    return p == NULL;
}
