/* Sections 6 and 7: thread 1 holds the lock for one second (asleep), thread 2 wants it. How much CPU time does thread 2 use while it waits? gcc -O2 -Wall -pthread; -DSPIN: the lock of lock_spin.c, otherwise pthread_mutex */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>
#ifdef SPIN
static atomic_int taken; static void lock(void) { while (atomic_exchange(&taken, 1) == 1) { } } static void unlock(void) { atomic_store(&taken, 0); }
#else
static pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER; static void lock(void) { pthread_mutex_lock(&m); } static void unlock(void) { pthread_mutex_unlock(&m); }
#endif
static double at(clockid_t c) { struct timespec t; clock_gettime(c, &t); return t.tv_sec + t.tv_nsec / 1e9; }
static void *one(void *x) { lock(); sleep(1); unlock(); return x; }
static void *two(void *x) { usleep(100000); double w = at(CLOCK_MONOTONIC), c = at(CLOCK_THREAD_CPUTIME_ID); lock(); printf("thread 2 waited %.2f s and used %.4f s of CPU time\n", at(CLOCK_MONOTONIC) - w, at(CLOCK_THREAD_CPUTIME_ID) - c); unlock(); return x; }
int main(void) { pthread_t a, b; pthread_create(&a, NULL, one, NULL); pthread_create(&b, NULL, two, NULL); pthread_join(a, NULL); pthread_join(b, NULL); return 0; }
