/* Section 3: how often does the lost addition show? Two threads add 1 to one counter, N times each; 3,000 rounds for each N; counts the rounds with a wrong result.
   Both threads are made anew in every round, as in race.c. gcc -O2 -Wall -pthread */
#include <pthread.h>
#include <stdio.h>
static volatile long steps; static long N;
static void *add(void *x) { for (long i = 0; i < N; i++) steps = steps + 1; return x; }
int main(void) {
    for (N = 10; N <= 1000000; N *= 10) {
        int wrong = 0;
        for (int r = 0; r < 3000; r++) {
            pthread_t a, b; steps = 0;
            pthread_create(&a, NULL, add, NULL); pthread_create(&b, NULL, add, NULL); pthread_join(a, NULL); pthread_join(b, NULL);
            wrong += steps != 2 * N;
        }
        printf("%7ld additions each: %4d of 3000 rounds wrong\n", N, wrong); fflush(stdout);
    }
    return 0;
}
