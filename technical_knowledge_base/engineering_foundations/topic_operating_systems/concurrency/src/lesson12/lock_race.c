/* WRONG on purpose: look and take are two steps */
#include <pthread.h>
#include <stdio.h>

volatile int taken = 0;
volatile long steps = 0;

void lock(void) {
    while (taken == 1) { }
    taken = 1;
}
void unlock(void) {
    taken = 0;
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
