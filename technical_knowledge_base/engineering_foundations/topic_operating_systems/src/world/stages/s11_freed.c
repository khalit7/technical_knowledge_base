/* Lesson 11: 100,000 blocks of 1,000 bytes, freed in different patterns. Freed is not the same as given back.
   RUN: box -t 120 -- sh s11_freed.sh */
#include <malloc.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static double resident(void) {                              /* MB in frames now: second number of /proc/self/statm, in pages */
    long all, in; FILE *f = fopen("/proc/self/statm", "r");
    if (fscanf(f, "%ld %ld", &all, &in) != 2) exit(1);
    fclose(f); return in * 4096 / 1e6;
}

enum { N = 100000 };
static char *block[N];

int main(int argc, char **argv) {
    int keep = atoi(argv[1]);                              /* keep every keep-th block; 0: none; -1: only the last */
    double r0 = resident();
    for (int i = 0; i < N; i++) { block[i] = malloc(1000); memset(block[i], 1, 1000); }
    double r1 = resident(); int kept = 0;
    for (int i = 0; i < N; i++) {
        if ((keep > 0 && i % keep == 0) || (keep == -1 && i == N - 1)) kept++;
        else free(block[i]);
    }
    double r2 = resident();
    if (argc > 2) sleep(atoi(argv[2]));                    /* some allocators give back later */
    double r3 = resident(); malloc_trim(0);
    printf("kept %5d blocks (%5.1f MB): resident +%.0f MB when full, +%.0f after free", kept, kept * 1000 / 1e6, r1 - r0, r2 - r0);
    if (argc > 2) printf(", +%.0f after %s s\n", r3 - r0, argv[2]); else printf(", +%.0f after malloc_trim\n", resident() - r0);
    return 0;
}
