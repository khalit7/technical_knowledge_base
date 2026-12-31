#include <liburing.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    struct io_uring ring;
    int answer = io_uring_queue_init(8, &ring, 0);
    printf("io_uring: %s\n", strerror(-answer));
    return 0;
}
