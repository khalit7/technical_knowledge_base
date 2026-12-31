modprobe kvm_amd; cd /work
grep -E 'PARAVIRT_TIME|VIRT_CPU_ACC|TICK_CPU|IRQ_TIME' /boot/config-$(uname -r) || find / -xdev -name 'config-6*'
cat /sys/module/kvm_amd/parameters/npt; cat /proc/cpuinfo | grep -m1 -o -w -E 'tsc_deadline_timer|x2apic'; cat /sys/devices/system/clockevents/clockevent0/current_device; cat /sys/kernel/mm/transparent_hugepage/enabled
for i in 1 2 3; do python3 page_tiny.py; done; bpftrace -e 'tracepoint:kvm:kvm_exit { @[args.exit_reason] = count(); }' -c '/usr/bin/python3 page_tiny.py' | grep '^@'
sh mk.sh; python3 ex.py
