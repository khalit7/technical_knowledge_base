# what a machine says about itself: read only, no root needed
grep -m1 -o -w hypervisor /proc/cpuinfo || echo "no flag hypervisor"
lscpu | grep Hypervisor || echo "no line Hypervisor"
echo "CPUs: $(nproc)"; grep MemTotal /proc/meminfo; uname -r
