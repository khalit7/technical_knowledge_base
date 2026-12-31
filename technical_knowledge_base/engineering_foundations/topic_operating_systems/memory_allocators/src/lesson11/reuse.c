#include <stdio.h>
#include <stdlib.h>

int main(void) {
    char *a = malloc(100);
    char *b = malloc(100);
    printf("a begins at %p\n", a);
    printf("b begins at %p, %ld bytes later\n", b, b - a);
    free(a);
    char *c = malloc(90);
    printf("c begins at %p\n", c);
    return 0;
}
