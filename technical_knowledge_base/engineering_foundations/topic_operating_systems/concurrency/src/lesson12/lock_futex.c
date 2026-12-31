#include <linux/futex.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <sys/syscall.h>
#include <unistd.h>

atomic_int taken = 0;
volatile long steps = 0;

void futex(atomic_int *word, int what, int value) {
    syscall(SYS_futex, word, what, value, NULL, NULL, 0);
}

void lock(void) {
    int zero = 0;
    if (atomic_compare_exchange_strong(&taken, &zero, 1)) return;
    while (atomic_exchange(&taken, 2) != 0)
        futex(&taken, FUTEX_WAIT_PRIVATE, 2);
}
void unlock(void) {
    if (atomic_exchange(&taken, 0) == 2)
        futex(&taken, FUTEX_WAKE_PRIVATE, 1);
}

void *add(void *unused) {
    for (int i = 0; i < 1000000; i++) {
        lock();
        steps = steps + 1;
        unlock();
    }
    return NULL;
}

int main(void) {
    pthread_t thread_1, thread_2;
    pthread_create(&thread_1, NULL, add, NULL);
    pthread_create(&thread_2, NULL, add, NULL);
    pthread_join(thread_1, NULL);
    pthread_join(thread_2, NULL);
    printf("%ld\n", steps);
    return 0;
}
