/* cost.c: how long one addition, one small system call, one cpuid (and, with an argument, one question to the serial port) take. Middle of 21 repeats. gcc -O2 -Wall */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/io.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static int up(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return (x > y) - (x < y); }
int main(int argc, char **argv) {
    const char *name[] = {"addition", "getppid", "cpuid", "port"}; long times[] = {10000000, 100000, 2000, 500};
    if (argc > 1 && ioperm(0x3f8, 8, 1)) { perror("ioperm"); return 1; }
    for (int k = 0; k < (argc > 1 ? 4 : 3); k++) {
        double r[21];
        for (int j = 0; j < 21; j++) {
            double t = now(); volatile long x = 0;
            for (long i = 0; i < times[k]; i++) {
                if (k == 0) x += i;
                else if (k == 1) syscall(SYS_getppid);
                else if (k == 2) { unsigned a = 0, b, c, d; __asm__ volatile("cpuid" : "+a"(a), "=b"(b), "=c"(c), "=d"(d)); }
                else inb(0x3fd);
            }
            r[j] = (now() - t) / times[k];
        }
        qsort(r, 21, sizeof *r, up); printf("%s %.1f (%.1f to %.1f)\n", name[k], r[10], r[2], r[18]);
    }
    return 0;
}
