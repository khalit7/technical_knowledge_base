# in_guest.sh [count|time|share|start]: the parts that run in our virtual machine, as root, called by run.sh
exec 2>&1; modprobe kvm_amd; cd /work
case $1 in
count) sh mkinit.sh > /dev/null; echo "=== tiny"; python3 tiny_vm.py; echo "=== maps"; python3 maps.py; echo "=== tiny_why"; bpftrace -e 'tracepoint:kvm:kvm_exit { @[args.exit_reason] = count(); }' -c '/usr/bin/python3 tiny_vm.py' | grep '^@'
  for i in 1 2; do echo "=== count$i"; python3 count.py pc; done;;
time) gcc -O2 -Wall -o /tmp/cost cost.c; for i in 1 2 3; do echo "=== cost_guest$i"; taskset -c 2 /tmp/cost port; done;;
share) sh mkinit.sh > /dev/null; echo "=== steal"; python3 steal.py; echo "=== see_guest"; sh see.sh; cat /sys/class/dmi/id/sys_vendor; echo "=== detect_guest"; systemd-detect-virt; systemd-detect-virt --vm; echo "=== virtio"; for d in /sys/bus/virtio/devices/*; do echo "$(cat $d/device) $(basename $(readlink $d/driver))"; done;;
start) for i in 1 2 3; do echo "=== start$i"; python3 start.py 20; done;;
esac
