# in our virtual machine: files for the small machine (its first program is a shell script that loads drivers and starts act)
R=/tmp/r; mkdir -p $R/bin $R/m $R/proc $R/sys $R/dev; cp /bin/busybox $R/bin/; gcc -O2 -Wall -static -o $R/act /work/act.c
M=/lib/modules/$(uname -r)/kernel
for m in drivers/virtio/virtio_mmio drivers/block/virtio_blk drivers/scsi/scsi_common drivers/scsi/scsi_mod drivers/ata/libata drivers/ata/ata_piix drivers/scsi/sd_mod; do f=$(find $M -name "$(basename $m).ko.xz"); xz -dc $f > $R/m/$(basename $m).ko; done
cat > $R/init <<'I'
#!/bin/busybox sh
export PATH=/bin; B=/bin/busybox
$B mount -t proc proc /proc; $B mount -t devtmpfs dev /dev; $B mount -t sysfs sys /sys
for m in $($B cat /proc/cmdline); do case $m in mods=*) for k in $($B echo ${m#mods=} | $B tr , ' '); do $B insmod /m/$k.ko; done;; esac; done
$B stty -echo < /dev/ttyS0; exec /act < /dev/ttyS0 > /dev/ttyS0 2>&1
I
chmod 755 $R/init; (cd $R; find . | cpio -o -H newc --quiet) > /tmp/small.cpio; ls -la /tmp/small.cpio
