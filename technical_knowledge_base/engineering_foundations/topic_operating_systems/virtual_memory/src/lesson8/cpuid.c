/* what the processor says about its own TLB (CPUID leaves 0x80000005, 0x80000006, 0x80000019 of AMD) */
#include <cpuid.h>
#include <stdio.h>
int main(void) { unsigned a, b, c, d; unsigned L[] = {0x80000005, 0x80000006, 0x80000019, 0x80000008, 0x80000021}; for (int i = 0; i < 5; i++) { __cpuid(L[i], a, b, c, d); printf("%#x eax %08x ebx %08x ecx %08x edx %08x\n", L[i], a, b, c, d); } return 0; }
