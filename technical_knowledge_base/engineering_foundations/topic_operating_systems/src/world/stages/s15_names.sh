# Lesson 15: a name, an inode, and blocks; a second name; a file that is deleted while it is open.
# RUN: box -- sh s15_names.sh
cd /tmp; python3 -c "open('ckpt', 'wb').write(bytes(20000))"
echo '-- a name leads to an inode (numbers differ on every machine)'; stat -c '%n: %s bytes, %b blocks of %B bytes, names %h' ckpt
ln ckpt best; echo '-- a second name (ln ckpt best)'; stat -c '%n: names %h' ckpt best; [ $(stat -c %i ckpt) = $(stat -c %i best) ] && echo 'same inode: yes'
rm ckpt; echo '-- after rm ckpt'; stat -c '%n: %s bytes, names %h' best
echo '-- a file with a hole: 1 MB long, one byte written'; python3 -c "f = open('hole', 'wb'); f.seek(999999); f.write(b'x')"; stat -c '%n: %s bytes, %b blocks of %B bytes' hole
echo '-- deleted, but still open: the space comes back only at the end'
python3 - <<'P'
import os
free = lambda: os.statvfs('/dev/shm').f_bavail * os.statvfs('/dev/shm').f_frsize
a = free(); f = open('/dev/shm/log', 'wb'); f.write(bytes(20_480_000)); f.flush(); b = free(); os.remove('/dev/shm/log'); c = free()
print(f'written: {a - b:,} bytes gone; removed: still {a - c:,} gone;', os.readlink(f'/proc/self/fd/{f.fileno()}')); f.close(); print(f'closed: {a - free():,} gone')
P
