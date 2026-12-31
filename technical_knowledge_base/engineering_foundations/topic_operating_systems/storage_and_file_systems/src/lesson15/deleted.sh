# the disk that stays full: /dev/vdb is a disk of 100 MB here, /mnt/logs the folder on it
cd /mnt/logs
python3 -B /work/noisy.py & sleep 1
df -H --output=size,used,avail,pcent /mnt/logs > /tmp/1; du -sh --si /mnt/logs >> /tmp/1
echo '$ df -H /mnt/logs; du -sh --si /mnt/logs'; cat /tmp/1
echo '$ rm /mnt/logs/train.log'; rm /mnt/logs/train.log
echo '$ df -H /mnt/logs; du -sh --si /mnt/logs'; df -H --output=size,used,avail,pcent /mnt/logs; du -sh --si /mnt/logs
echo '$ lsof +L1'; lsof +L1 2>/dev/null
p=$(pgrep -f noisy.py); echo '$ ls -l /proc/PID/fd'; ls -l /proc/$p/fd
echo '$ find'; find /proc/[0-9]*/fd -lname '*(deleted)' 2>/dev/null
echo '$ : > /proc/PID/fd/3'; : > /proc/$p/fd/3; df -H --output=size,used,avail,pcent /mnt/logs
kill $p; wait 2>/dev/null; echo 'after its end'; df -H --output=size,used,avail,pcent /mnt/logs
echo '--- the same, but the program is ended instead'
python3 -B /work/noisy.py & sleep 1; rm /mnt/logs/train.log; df --output=pcent /mnt/logs; kill $!; wait 2>/dev/null; df --output=pcent /mnt/logs
echo '--- and with the disk really full'
python3 -B - <<'P'
f = open('/mnt/logs/fill', 'wb', buffering=0)
try:
    while True: f.write(bytes(1_000_000))
except OSError as e: print(type(e).__name__ + ':', e)
P
