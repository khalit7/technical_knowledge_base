/* Section 3: race.c that also says whether the two threads overlapped in time and whether they were on the same CPU. -DN=additions; -DONE: the addition is a single instruction, add to memory (inline assembly: gcc 14 makes three out of steps = steps + 1). gcc -O2 -Wall -pthread */
#define _GNU_SOURCE
#include <pthread.h>
#include <sched.h>
#include <stdio.h>
#include <time.h>
#ifndef N
#define N 1000000
#endif
static volatile long steps; static struct { double from, to; int cpu; } r[2];
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e6 + t.tv_nsec / 1e3; }
static void *add(void *p) {
    long k = (long)p; r[k].from = now(); r[k].cpu = sched_getcpu();
#ifdef ONE
    for (int i = 0; i < N; i++) __asm__ volatile("addq $1,%0" : "+m"(steps) : : "cc");
#else
    for (int i = 0; i < N; i++) steps = steps + 1;
#endif
    r[k].to = now(); return NULL;
}
int main(void) {
    pthread_t a, b; pthread_create(&a, NULL, add, (void *)0); pthread_create(&b, NULL, add, (void *)1); pthread_join(a, NULL); pthread_join(b, NULL);
    double o = (r[0].to < r[1].to ? r[0].to : r[1].to) - (r[0].from > r[1].from ? r[0].from : r[1].from);
    printf("%ld %s %s %s\n", steps, steps == 2L * N ? "right" : "wrong", o > 0 ? "overlap" : "one-after-the-other", r[0].cpu == r[1].cpu ? "same-cpu" : "two-cpus"); return 0;
}
