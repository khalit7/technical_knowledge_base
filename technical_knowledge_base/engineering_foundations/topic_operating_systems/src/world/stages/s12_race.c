/* Lesson 12: two threads add 1 to one counter, 10,000,000 times each: without a lock (WRONG on purpose), with a lock, with one indivisible addition.
   RUN: box -c 2 -C 8-9 -- sh -c 'gcc -O2 -Wall -pthread -o /tmp/race s12_race.c && for i in 1 2 3; do /tmp/race; done; echo "-- the addition as the CPU sees it (objdump):"; objdump -d --no-show-raw-insn /tmp/race | grep -A8 "<wrong>:"; echo "-- questions to the kernel, two threads, the version with a lock:"; strace -f -c -e trace=futex /tmp/race 2>&1 | grep futex' */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>

enum { TIMES = 10000000 };
static volatile long counter;                              /* volatile: really read and write memory each time */
static _Atomic long exact;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

static void *wrong(void *x)  { for (int i = 0; i < TIMES; i++) counter = counter + 1; return x; }
static void *locked(void *x) { for (int i = 0; i < TIMES; i++) { pthread_mutex_lock(&lock); counter = counter + 1; pthread_mutex_unlock(&lock); } return x; }
static void *atomic(void *x) { for (int i = 0; i < TIMES; i++) atomic_fetch_add(&exact, 1); return x; }

static void two(const char *name, void *(*work)(void *)) {
    pthread_t a, b; counter = 0; exact = 0;
    pthread_create(&a, NULL, work, NULL); pthread_create(&b, NULL, work, NULL);
    pthread_join(a, NULL); pthread_join(b, NULL);
    printf("%-10s %'11ld of %'d\n", name, counter + exact, 2 * TIMES);
}

int main(void) { two("no lock", wrong); two("lock", locked); two("atomic", atomic); return 0; }
