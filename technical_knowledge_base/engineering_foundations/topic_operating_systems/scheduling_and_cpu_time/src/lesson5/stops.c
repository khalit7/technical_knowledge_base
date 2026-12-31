// How often is a busy program stopped? It reads the clock without a pause for 2 s; where the clock jumps by more than 0.5 us, something else ran. usage: stops CPU
#define _GNU_SOURCE
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
static long now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1000000000L + t.tv_nsec; }
static int cmp(const void *a, const void *b) { long x = *(const long *)a - *(const long *)b; return x < 0 ? -1 : x > 0; }
int main(int n, char **v) {
    static long at[100000], len[100000]; cpu_set_t s; CPU_ZERO(&s); CPU_SET(n > 1 ? atoi(v[1]) : 0, &s); if (sched_setaffinity(0, sizeof s, &s)) return 1;
    int k = 0, regular = 0; long t0 = now(), last = t0, t;
    while ((t = now()) - t0 < 2000000000L && k < 100000) { if (t - last > 500) { at[k] = t; len[k++] = t - last; } last = t; }
    // the regular ones: in how many of the 2,000 milliseconds was there a stop at the same point (the same 0.05 ms) of the millisecond?
    for (int i = 0; i < k; i++) { int c = 0; long seen = -1; for (int j = 0; j < k; j++) { long d = at[j] - at[i] + 3000000000L; if (d % 1000000 < 50000 && d / 1000000 != seen) { c++; seen = d / 1000000; } } if (c > regular) regular = c; }
    qsort(len, k, sizeof *len, cmp);
    printf("a regular stop in %d of 2,000 milliseconds; middle length of a stop %.1f us; all stops: %d\n", regular, len[k / 2] / 1e3, k);
}
