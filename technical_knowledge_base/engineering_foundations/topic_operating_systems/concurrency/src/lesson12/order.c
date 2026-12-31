/* Section 7: does a CPU keep the order of the program? Thread 1: x = 1, then read y. Thread 2: y = 1, then read x. In every order of these four steps at least one of them reads 1.
   One million rounds; both start each round together (they spin on a round number), each on its own CPU. Counts the rounds in which both read 0. ./order CPU CPU; -DSC: with sequentially consistent atomics; -DLOCK: under one pthread_mutex. gcc -O2 -Wall -pthread */
#define _GNU_SOURCE
#include <pthread.h>
#include <sched.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
enum { N = 1000000 };
#ifdef SC
#define O memory_order_seq_cst
#else
#define O memory_order_relaxed
#endif
static _Alignas(128) atomic_int x; static _Alignas(128) atomic_int y; static _Alignas(128) atomic_int start; static _Alignas(128) atomic_int done; static int saw[2], cpu[2]; static pthread_mutex_t m __attribute__((unused)) = PTHREAD_MUTEX_INITIALIZER;
static void *side(void *p) {
    long me = (long)p; cpu_set_t s; CPU_ZERO(&s); CPU_SET(cpu[me], &s); sched_setaffinity(0, sizeof s, &s);
    for (int r = 1; r <= N; r++) {
        while (atomic_load_explicit(&start, memory_order_acquire) != r) { }
#ifdef LOCK
        pthread_mutex_lock(&m);
#endif
        if (me) { atomic_store_explicit(&y, 1, O); saw[1] = atomic_load_explicit(&x, O); } else { atomic_store_explicit(&x, 1, O); saw[0] = atomic_load_explicit(&y, O); }
#ifdef LOCK
        pthread_mutex_unlock(&m);
#endif
        atomic_fetch_add(&done, 1);
    }
    return NULL;
}
int main(int c, char **v) {
    cpu[0] = atoi(v[1]); cpu[1] = atoi(v[2]); pthread_t t[2]; long both = 0; pthread_create(&t[0], NULL, side, (void *)0); pthread_create(&t[1], NULL, side, (void *)1);
    for (int r = 1; r <= N; r++) { atomic_store(&x, 0); atomic_store(&y, 0); atomic_store(&done, 0); atomic_store(&start, r); while (atomic_load(&done) != 2) { } both += !saw[0] && !saw[1]; }
    printf("both read 0 in %ld of 1000000 rounds\n", both); return 0;
}
