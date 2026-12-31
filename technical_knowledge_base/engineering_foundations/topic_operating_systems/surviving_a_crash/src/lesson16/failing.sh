mkfs.ext4 -q /dev/vdb; modprobe dm-mod; N=$(blockdev --getsz /dev/vdb)
echo "0 $N linear /dev/vdb 0" | dmsetup create --noudevsync bad; dmsetup mknodes; mount /dev/mapper/bad /mnt; cd /mnt
python3 -c "open('ckpt','wb').write(b'old!'*250000)"; sync
B=$(debugfs -R 'blocks ckpt' /dev/mapper/bad 2>/dev/null); BS=$(stat -f -c %S .); A=$(( $(echo $B | cut -d' ' -f1) * BS / 512 )); L=$(( $(echo $B | wc -w) * BS / 512 ))
table(){ dmsetup suspend --noflush --nolockfs bad; printf "$1" | dmsetup load bad; dmsetup resume --noudevsync bad; }
mkfifo /tmp/p; python3 -u /work/again.py < /tmp/p & exec 3>/tmp/p; sleep 1
table "0 $A linear /dev/vdb 0\n$A $L error\n$((A+L)) $((N-A-L)) linear /dev/vdb $((A+L))\n"; echo go >&3; wait
table "0 $N linear /dev/vdb 0\n"; echo "file begins with (page cache): $(head -c 4 ckpt)"; echo 3 > /proc/sys/vm/drop_caches; echo "file begins with (disk): $(head -c 4 ckpt)"
