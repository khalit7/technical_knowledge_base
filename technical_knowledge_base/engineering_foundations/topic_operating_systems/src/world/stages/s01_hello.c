#include <unistd.h>                       /* the declarations of the system calls: write */

int main(void) {
    write(1, "hello\n", 6);               /* to place number 1 (the screen), these letters, 6 of them */
    return 0;                             /* the exit code: 0 means everything went well */
}
