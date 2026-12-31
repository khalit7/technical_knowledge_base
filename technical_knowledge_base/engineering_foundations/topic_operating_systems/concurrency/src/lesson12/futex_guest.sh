# Section 7, in the lab's virtual machine (perf needs root): all futex calls of mutex.c (the C library's lock), counted without strace, three starts; then with one thread
gcc -O2 -Wall -pthread -o /tmp/m mutex.c; gcc -O2 -Wall -pthread -o /tmp/s sleeps.c
uname -r; for i in 1 2 3; do perf stat -e syscalls:sys_enter_futex /tmp/m 2>&1 | grep -E '^2000000|futex'; done
sed 's/^    pthread_create(&thread_2.*//; s/^    pthread_join(thread_2.*//; s/i < 1000000/i < 2000000/; s/thread_1, thread_2/thread_1/' mutex.c > /tmp/a.c; gcc -O2 -Wall -pthread -o /tmp/a /tmp/a.c; echo "- one thread, two million rounds"; perf stat -e syscalls:sys_enter_futex /tmp/a 2>&1 | grep -E '^2000000|futex'
