/* Lesson 12: what a lock costs when nobody else wants it, beside one indivisible addition and one system call. Rough times: the middle of 21 repeats, three starts.
   RUN: gcc -O2 -Wall -pthread -static -o price s12_price.c && $LAB/timelock $LAB/box -c 1 -C 9 -- sh -c './price; ./price; ./price; echo "futex calls in 42 million locks and unlocks: $(strace -f --seccomp-bpf -e trace=futex ./price 2>&1 | grep -c futex)"' */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

enum { TIMES = 1000000, REPEATS = 21 };
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static volatile long n;
static _Atomic long a;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static int less(const void *x, const void *y) { double d = *(double *)x - *(double *)y; return (d > 0) - (d < 0); }

#define MEASURE(name, what) do { double t[REPEATS]; for (int r = 0; r < REPEATS; r++) { double s = now(); for (int i = 0; i < TIMES; i++) { what; } t[r] = (now() - s) / TIMES; } \
    qsort(t, REPEATS, sizeof t[0], less); printf("%s %.1f ns (%.1f to %.1f)   ", name, t[REPEATS / 2], t[0], t[REPEATS - 1]); } while (0)

static void *nothing(void *x) { return x; }
int main(void) {
    pthread_t t; pthread_create(&t, NULL, nothing, NULL); pthread_join(t, NULL);
    MEASURE("plain addition", n = n + 1);
    MEASURE("atomic addition", atomic_fetch_add(&a, 1));
    MEASURE("lock, add, unlock", pthread_mutex_lock(&lock); n = n + 1; pthread_mutex_unlock(&lock));
    MEASURE("system call (getppid)", syscall(SYS_getppid));
    printf("\n"); return 0;
}
