#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    int answer = fork();
    if (answer < 0) {
        return 1;
    }
    if (answer == 0) {
        execlp("sh", "sh", "-c", "exit 3", NULL);
        _exit(127);
    }
    int status;
    int who = wait(&status);
    if (WIFEXITED(status)) {
        printf("%d ended with %d\n", who, WEXITSTATUS(status));
    }
    return 0;
}
