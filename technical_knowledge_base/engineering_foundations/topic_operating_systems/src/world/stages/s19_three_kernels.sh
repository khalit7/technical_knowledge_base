# Lesson 19: the kernel version, asked in three places.
# RUN: plain bash s19_three_kernels.sh
echo "this PC:       kernel $(uname -r | cut -d- -f1), it sees $(nproc) CPUs"
echo "a container:   kernel $(box -- sh -c 'uname -r' 2>/dev/null | cut -d- -f1), $(box -- sh -c '. /etc/os-release; echo $PRETTY_NAME' 2>/dev/null)"
guest -- '. /etc/os-release; echo "a guest:       kernel $(uname -r | cut -d+ -f1), $PRETTY_NAME, it sees $(nproc) CPUs, $(cat /sys/class/dmi/id/sys_vendor) made its hardware; up for $(cut -d. -f1 /proc/uptime) s"' | grep 'a guest'
