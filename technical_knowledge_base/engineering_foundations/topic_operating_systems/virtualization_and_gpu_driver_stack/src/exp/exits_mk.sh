R=/tmp/r; mkdir -p $R/bin $R/proc $R/sys $R/dev $R/m; cp /bin/busybox $R/bin/; gcc -O2 -Wall -static -o $R/act /work/myact.c
xz -dc $(find /lib/modules/$(uname -r) -name virtio_blk.ko.xz) > $R/m/virtio_blk.ko
cat > $R/init <<'I'
#!/bin/busybox sh
B=/bin/busybox
$B mount -t proc proc /proc; $B mount -t devtmpfs dev /dev; $B mount -t sysfs sys /sys; $B insmod /m/virtio_blk.ko
$B stty -echo < /dev/ttyS0; exec /act < /dev/ttyS0 > /dev/ttyS0 2>&1
I
chmod 755 $R/init; (cd $R; find . | cpio -o -H newc --quiet) > /tmp/small.cpio; truncate -s 64M /tmp/b.img
