/* The puzzle's deadlock in C: WRONG on purpose. gcc -O2 -Wall -g -pthread -o two two.c */
#include <pthread.h>
#include <unistd.h>

pthread_mutex_t model = PTHREAD_MUTEX_INITIALIZER, log_lock = PTHREAD_MUTEX_INITIALIZER;

void *saver_thread(void *unused) {
    pthread_mutex_lock(&log_lock);
    usleep(100000);
    pthread_mutex_lock(&model);
    return NULL;
}

int main(void) {
    pthread_t saver;
    pthread_create(&saver, NULL, saver_thread, NULL);
    pthread_mutex_lock(&model);
    usleep(100000);
    pthread_mutex_lock(&log_lock);
    pthread_join(saver, NULL);
    return 0;
}
