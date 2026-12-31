/* What one of each costs, in ns. A line per start: the median of 21 repeats of 1,000,000. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/syscall.h>
#define N 1000000
__attribute__((noinline)) long add(long a) { __asm__ volatile(""); return a + 1; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static int cmp(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return (x > y) - (x < y); }
int main(void) {
    int f = open("cost.bin", O_CREAT | O_WRONLY | O_TRUNC, 0600); struct timespec t; volatile long s = 0; double r[4][21];
    for (int k = 0; k < 21; k++) {
        double a = now(); for (int i = 0; i < N; i++) s = add(s);
        double b = now(); for (int i = 0; i < N; i++) clock_gettime(CLOCK_REALTIME, &t);
        double c = now(); for (int i = 0; i < N; i++) syscall(SYS_getppid);
        double d = now(); for (int i = 0; i < N; i++) if (pwrite(f, "x", 1, i % 100000) != 1) return 1;
        double e = now(); r[0][k] = (b - a) / N; r[1][k] = (c - b) / N; r[2][k] = (d - c) / N; r[3][k] = (e - d) / N;
    }
    for (int j = 0; j < 4; j++) qsort(r[j], 21, sizeof(double), cmp);
    printf("function %.2f   clock (vDSO) %.1f   getppid %.1f   write of 1 byte %.1f\n", r[0][10], r[1][10], r[2][10], r[3][10]); return 0;
}
