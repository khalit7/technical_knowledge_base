/* Section 7: how often does the lock of lock_futex.c call the kernel, and with what result? The same lock with counters, without strace. ./count_futex T: T threads make 2,000,000 additions together; 7 rounds. gcc -O2 -Wall -pthread */
#include <linux/futex.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/syscall.h>
#include <unistd.h>
static atomic_int taken; static volatile long steps; static int T; static _Thread_local long slept, refused, woke, nobody; static atomic_long S, R, W, N;
static void lock(void) {
    int zero = 0; if (atomic_compare_exchange_strong(&taken, &zero, 1)) return;
    while (atomic_exchange(&taken, 2) != 0) { if (syscall(SYS_futex, &taken, FUTEX_WAIT_PRIVATE, 2, NULL, NULL, 0) == 0) slept++; else refused++; }
}
static void unlock(void) { if (atomic_exchange(&taken, 0) == 2) { if (syscall(SYS_futex, &taken, FUTEX_WAKE_PRIVATE, 1, NULL, NULL, 0) > 0) woke++; else nobody++; } }
static void *add(void *x) { for (int i = 0; i < 2000000 / T; i++) { lock(); steps = steps + 1; unlock(); } S += slept; R += refused; W += woke; N += nobody; return x; }
int main(int c, char **v) {
    T = atoi(v[1]);
    for (int r = 0; r < 7; r++) {
        pthread_t t[8]; S = R = W = N = 0; steps = 0; for (int i = 0; i < T; i++) pthread_create(&t[i], NULL, add, NULL); for (int i = 0; i < T; i++) pthread_join(t[i], NULL);
        printf("threads %d, steps %ld: calls %ld, waits that slept %ld, waits refused %ld, wakes that woke %ld, wakes for nobody %ld\n", T, steps, (long)(S + R + W + N), (long)S, (long)R, (long)W, (long)N);
    }
}
