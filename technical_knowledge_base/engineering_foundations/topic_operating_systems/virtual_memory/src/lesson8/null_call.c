/* wrong on purpose: jumps to address 0, a function that was never set; what does the kernel's log say? */
int main(void) {
    void (*volatile work)(void) = 0;
    work();
    return 0;
}
