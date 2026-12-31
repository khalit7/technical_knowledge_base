# Lesson 16: the power is cut at each moment; then the machine is started again and the checkpoint read.
# RUN: bash s16_power_cut.sh
echo 'the guest prints "CUT n", the virtual machine is killed at that text, a new one looks at the disk'
moment() {      # way, step, options of mount, variables
    rm -f disk.img; "$LAB/guest" -D disk.img -S 128M -X "CUT $2" -- "mkfs.ext4 -q /dev/vdb; mount $3 /dev/vdb /mnt; $4 python3 s16_save.py $1 /mnt" > a.txt 2>&1
    "$LAB/guest" -D disk.img -- 'mount /dev/vdb /mnt; python3 s16_save.py check /mnt' > b.txt 2>&1
    printf '%-9s cut after: %-42s -> %s\n' "$1" "$(grep -a "^STEP $2" a.txt | tail -1 | cut -c8-)" "$(grep -a ^AFTER b.txt | cut -c7-)"
}
"$LAB/guest" -- 'true' | sed -n 1p
echo '-- ext4 as it comes, the power goes 0.2 s after the step'; for s in 0 1 2 3 4; do moment in-place $s; done; for s in 0 1 2 3 4 5 6; do moment beside $s; done
echo '-- 3 s after the step, and the journal written every second instead of every 5 (mount -o commit=1): the names and sizes are on the disk, the content is not yet'
for s in 1 2 3; do moment in-place $s '-o commit=1' WAIT=3; done; moment beside 5 '-o commit=1' WAIT=3
moment no-fsync 5 '-o commit=1' WAIT=3
echo '-- the same without the help of ext4 (noauto_da_alloc), as a program that wants to run on any file system must expect it'; moment no-fsync 5 '-o commit=1,noauto_da_alloc' WAIT=3; moment beside 5 '-o commit=1,noauto_da_alloc' WAIT=3
echo '-- every write sent to the disk at once (mount -o sync)'; moment in-place 2 '-o sync'
rm -f disk.img
