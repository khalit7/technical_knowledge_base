G=~/kb_data/os/lab/guest
go(){ # tag size mkfs+mount  py-args  slow(0/1) oldMB after-extra
 mkdir -p w_$1; cp st.py lk.py w_$1/; W=$PWD/w_$1; rm -f $W/d.img
 local s=; [ "$5" = 1 ] && s='echo "+io +memory" > /sys/fs/cgroup/cgroup.subtree_control; mkdir /sys/fs/cgroup/slow; echo "$(cat /sys/block/vdb/dev) wbps=10000000" > /sys/fs/cgroup/slow/io.max; echo $$ > /sys/fs/cgroup/slow/cgroup.procs;'
 (cd $W; $G -d $W -D $W/d.img -S $2 -X CUTNOW -t 120 -- "$3; cd /mnt; python3 -c \"open('ckpt','wb').write(b'old!'*int(250000*$6))\"; sync; sleep 1; $s python3 /work/st.py $4") 2>&1 | tr -d '\r' > $W/a.txt
 grep -a -v "^GUEST\|^\[" $W/a.txt | grep -a . | head -${8:-1}
 (cd $W; $G -d $W -D $W/d.img -t 60 -- "mount /dev/vdb /mnt; cd /mnt; python3 /work/lk.py; ${7:-true}") 2>&1 | tr -d '\r' | grep -a -v "^GUEST\|^\[" 
 rm -f $W/d.img; }
E4='mkfs.ext4 -q -b 4096 /dev/vdb; mount /dev/vdb /mnt'; E4L='mkfs.ext4 -q -b 4096 /dev/vdb; mount -o dioread_lock /dev/vdb /mnt'; X='mkfs.xfs -q /dev/vdb; mount /dev/vdb /mnt'
