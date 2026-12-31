/* Lesson 19: the smallest virtual machine: one CPU, one page of memory, a program of 26 bytes. The program adds 100,000 times (no exit), then sends three letters to a device (three exits), then halts.
   RUN: guest -- 'modprobe kvm_amd || modprobe kvm_intel; gcc -O2 -Wall -o /tmp/vm s19_tiny_vm.c && /tmp/vm && echo "-- all exits, also those that the kernel answers alone:" && bpftrace -e "tracepoint:kvm:kvm_exit { @exits = count(); }" -c /tmp/vm | grep exits' */
#include <fcntl.h>
#include <linux/kvm.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>

static const uint8_t program[] = {
    0x66, 0xb9, 0xa0, 0x86, 0x01, 0x00,       /*       mov ecx, 100000      */
    0x40,                                     /* again: inc ax              */
    0x66, 0x49,                               /*       dec ecx              */
    0x75, 0xfb,                               /*       jnz again            */
    0x89, 0xc3,                               /*       mov bx, ax           keep the sum */
    0xba, 0xf8, 0x03,                         /*       mov dx, 0x3f8        the serial port, a device */
    0xb0, 'H', 0xee,                          /*       mov al, 'H'; out dx, al */
    0xb0, 'i', 0xee,
    0xb0, '\n', 0xee,
    0xf4 };                                   /*       hlt                  */

int main(void) {
    int kvm = open("/dev/kvm", O_RDWR);
    if (kvm < 0) { perror("/dev/kvm"); return 1; }
    int vm = ioctl(kvm, KVM_CREATE_VM, 0);                                  /* a machine without anything */
    uint8_t *memory = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    memcpy(memory, program, sizeof program);
    struct kvm_userspace_memory_region r = { .guest_phys_addr = 0x1000, .memory_size = 4096, .userspace_addr = (uint64_t)memory };
    ioctl(vm, KVM_SET_USER_MEMORY_REGION, &r);                              /* our page is its memory from 0x1000 on */
    int cpu = ioctl(vm, KVM_CREATE_VCPU, 0);                                /* its one CPU */
    struct kvm_run *run = mmap(NULL, ioctl(kvm, KVM_GET_VCPU_MMAP_SIZE, 0), PROT_READ | PROT_WRITE, MAP_SHARED, cpu, 0);
    struct kvm_sregs s; ioctl(cpu, KVM_GET_SREGS, &s); s.cs.base = 0; s.cs.selector = 0; ioctl(cpu, KVM_SET_SREGS, &s);
    struct kvm_regs g = { .rip = 0x1000, .rflags = 2 }; ioctl(cpu, KVM_SET_REGS, &g);      /* start at 0x1000 */
    for (int n = 1; ; n++) {
        ioctl(cpu, KVM_RUN, 0);                                             /* the guest runs on the real CPU until it needs us */
        if (run->exit_reason == KVM_EXIT_IO) printf("exit %d: the guest sends byte %3d to port 0x%x\n", n, *((uint8_t *)run + run->io.data_offset), run->io.port);
        else if (run->exit_reason == KVM_EXIT_HLT) { ioctl(cpu, KVM_GET_REGS, &g); printf("exit %d: the guest halts; it has counted to %llu (= 100,000 - 65,536: its counter has 16 bits)\n", n, g.rbx & 0xffff); return 0; }
        else { printf("exit %d: reason %d\n", n, run->exit_reason); return 1; }
    }
}
