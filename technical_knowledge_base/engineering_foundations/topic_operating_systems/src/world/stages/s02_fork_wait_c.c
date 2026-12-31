/* Lesson 2: the same in C.
   RUN: box -- sh -c 'gcc -O2 -Wall -o /tmp/a s02_fork_wait_c.c && /tmp/a' */
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    printf("trainer: I am process %d\n", getpid());
    fflush(stdout);                                      /* send the text now, or the child inherits a copy of it */
    int child = fork();
    if (child == 0) {
        printf("worker 0: fork gave me 0; I am process %d\n", getpid());
        fflush(stdout);
        execlp("sh", "sh", "-c", "echo \"worker 0: now I am another program, still process $$\"; exit 3", NULL);
    }
    int status;
    int who = wait(&status);
    printf("trainer: process %d ended with exit code %d\n", who, WEXITSTATUS(status));
    return 0;
}
