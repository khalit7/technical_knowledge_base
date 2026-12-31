#include <stdio.h>

int main(void) {
    char *text = "hello";
    printf("%c\n", text[0]);
    fflush(stdout);
    text[0] = 'J';
    printf("%s\n", text);
    return 0;
}
