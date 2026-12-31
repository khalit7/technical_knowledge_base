# in the course's virtual machine (its own kernel 6.12), as root; image.tar = docker export of a container of python:3.13-slim
cd /tmp; mkdir image; tar -xf /work/image.tar -C image; cp /work/job.py image/; cp /work/by_hand.py /work/view.py /work/layers.sh .
echo "=== by_hand"; uname -r; hostname; python3 by_hand.py & sleep 2; pgrep -af job.py; pkill -9 -of 'python3 /job.py'; sleep 0.5
echo "=== steps"; python3 /work/steps.py & sleep 2; echo "--"; pgrep -af job.py; t=$(pgrep -of 'python3 /job.py'); grep NSpid /proc/$t/status
echo "=== steps_end"; kill -9 $t; sleep 0.5; echo "left: $(pgrep -fc 'python3 /job.py')"; hostname
echo "=== first_child"; python3 -c '
import os, subprocess
os.unshare(os.CLONE_NEWPID)
subprocess.run(["true"])
os.fork()' 2>&1 | tail -1
echo "=== layers"; mkdir l; cd l; sh ../layers.sh; ls all; python3 all/train.py; echo -- ; echo 'print("saving")' >> all/train.py; rm all/notes.txt; ls all; python3 all/train.py; echo --; cat debian/train.py; ls torch; echo --; ls -l change | tail -n +2 | awk '{print $1, ($1 ~ /^c/ ? $5 " " $6 : $5), $NF}'
echo "=== truncate"; for k in a b c; do head -c 100000000 /dev/zero > debian/big_$k; done; umount all; rm -rf work change; mkdir work change; mount -t overlay overlay -o lowerdir=torch:debian,upperdir=change,workdir=work all
echo x >> all/big_a; echo x > all/big_b; python3 -c 'open("all/big_c", "r+").close()'; stat -c '%n %s' change/big_a change/big_b change/big_c; umount all; cd ..
echo "=== chroot_only"; mkdir b; cd b; mv ../image rootfs; umount rootfs/proc 2>/dev/null; cp ../view.py rootfs/; runc spec; sed -i 's/"terminal": true/"terminal": false/; s/"sh"/"python3","\/view.py"/' config.json
strace -f -o tr -e trace=unshare,mount,pivot_root,sethostname,execve,umount2 runc run c1 > view.txt; cat view.txt
echo "=== runc"; grep -E 'unshare|private|rprivate|MS_PRIVATE|MS_SLAVE|pivot|sethostname|execve\("/usr/local|"proc", 0|umount2' tr; echo "mounts $(grep -c 'mount(' tr)"; cd ..
echo "=== rootless"; cat /proc/sys/kernel/unprivileged_userns_clone /proc/sys/user/max_user_namespaces 2>/dev/null; setpriv --reuid 1000 --regid 1000 --clear-groups sh -c 'id -u; unshare --user --map-root-user --pid --fork --mount-proc sh -c "id -u; ps -eo pid,args"'
echo "=== end"
