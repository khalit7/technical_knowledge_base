/* Section 5: 2,000,000 additions under a lock, three ways; how often does a thread fall asleep? ./sleeps T K: T threads together make 2,000,000 additions; K = 1: lock for each addition, K = 0: own sum, one lock at the end, K = 2: no lock (one thread only).
   21 repeats; prints the middle of the sleeps (voluntary switches of the whole process, getrusage) of the time, and of the CPU time that the kernel used for the process (ru_stime). gcc -O2 -Wall -pthread */
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <time.h>
enum { ALL = 2000000, R = 21 };
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER; static volatile long steps; static int T, each;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }
static int up(const void *a, const void *b) { double d = *(double *)a - *(double *)b; return (d > 0) - (d < 0); }
static void *work(void *x) {
    if (each == 2) for (int i = 0; i < ALL / T; i++) steps = steps + 1;
    else if (each) for (int i = 0; i < ALL / T; i++) { pthread_mutex_lock(&lock); steps = steps + 1; pthread_mutex_unlock(&lock); }
    else { volatile long own = 0; for (int i = 0; i < ALL / T; i++) own = own + 1; pthread_mutex_lock(&lock); steps = steps + own; pthread_mutex_unlock(&lock); }
    return x;
}
int main(int c, char **v) {
    T = atoi(v[1]); each = atoi(v[2]); double s[R], t[R], k[R];
    for (int r = 0; r < R; r++) {
        pthread_t th[8]; struct rusage a, b; steps = 0; getrusage(RUSAGE_SELF, &a); double t0 = now();
        for (int i = 0; i < T; i++) pthread_create(&th[i], NULL, work, NULL);
        for (int i = 0; i < T; i++) pthread_join(th[i], NULL);
        t[r] = now() - t0; getrusage(RUSAGE_SELF, &b); s[r] = b.ru_nvcsw - a.ru_nvcsw; k[r] = (b.ru_stime.tv_sec - a.ru_stime.tv_sec) * 1e3 + (b.ru_stime.tv_usec - a.ru_stime.tv_usec) / 1e3; if (steps != ALL) return 1;
    }
    qsort(s, R, sizeof s[0], up); qsort(t, R, sizeof t[0], up); qsort(k, R, sizeof k[0], up);
    printf("threads %d, %s: sleeps %.0f (%.0f to %.0f), time %.1f ms (%.1f to %.1f), CPU time in the kernel %.1f ms (%.1f to %.1f)\n", T, (const char *[]){"own sum, one lock each", "a lock for each addition", "no lock"}[each], s[R / 2], s[0], s[R - 1], t[R / 2], t[0], t[R - 1], k[R / 2], k[0], k[R - 1]);
}
