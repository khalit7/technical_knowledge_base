// What does a switch cost? One byte goes there and back between two processes on one CPU. usage: pingpong CPU
#define _GNU_SOURCE
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
enum { N = 20000, REPEATS = 21 };
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e6 + t.tv_nsec / 1e3; }
static int cmp(const void *a, const void *b) { double x = *(double *)a - *(double *)b; return x < 0 ? -1 : x > 0; }
int main(int n, char **v) {
    char c = 'x'; int p[2], a[2], b[2]; double alone[REPEATS], pair[REPEATS]; cpu_set_t s; struct rusage u0, u1;
    CPU_ZERO(&s); CPU_SET(n > 1 ? atoi(v[1]) : 0, &s); if (sched_setaffinity(0, sizeof s, &s) || pipe(p) || pipe(a) || pipe(b)) return 1;
    if (!fork()) { close(a[1]); while (read(a[0], &c, 1) == 1) if (write(b[1], &c, 1) != 1) break; _exit(0); }
    getrusage(RUSAGE_SELF, &u0);
    for (int r = 0; r < REPEATS; r++) {
        double t = now();
        for (int i = 0; i < N; i++) if (write(p[1], &c, 1) != 1 || read(p[0], &c, 1) != 1) return 1;   // one process, its own pipe: 2 calls, no switch
        alone[r] = (now() - t) / N; t = now();
        for (int i = 0; i < N; i++) if (write(a[1], &c, 1) != 1 || read(b[0], &c, 1) != 1) return 1;   // there and back: 4 calls, 2 switches
        pair[r] = (now() - t) / N;
    }
    getrusage(RUSAGE_SELF, &u1); close(a[1]); wait(0); qsort(alone, REPEATS, 8, cmp); qsort(pair, REPEATS, 8, cmp);
    double x = alone[REPEATS / 2], y = pair[REPEATS / 2];
    printf("write+read alone %.3f us (%.3f to %.3f)   there and back %.3f us (%.3f to %.3f)   (%.3f - 2 x %.3f) / 2 = %.3f us per switch   switches of this process per round %.3f\n", x, alone[0], alone[REPEATS - 1], y, pair[0], pair[REPEATS - 1], y, x, (y - 2 * x) / 2, (double)(u1.ru_nvcsw + u1.ru_nivcsw - u0.ru_nvcsw - u0.ru_nivcsw) / N / REPEATS);
}
