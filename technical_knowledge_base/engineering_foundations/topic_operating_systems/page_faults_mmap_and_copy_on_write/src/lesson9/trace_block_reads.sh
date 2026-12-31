uname -r; cat /sys/block/vda/queue/read_ahead_kb
export PYTHONDONTWRITEBYTECODE=1
cat > /tmp/t.bt <<'B'
kprobe:filemap_fault { @in[tid]=1; }
kretprobe:filemap_fault { delete(@in[tid]); }
tracepoint:syscalls:sys_enter_read,tracepoint:syscalls:sys_enter_pread64 { @rd[tid]=1; }
tracepoint:syscalls:sys_exit_read,tracepoint:syscalls:sys_exit_pread64 { delete(@rd[tid]); }
tracepoint:block:block_bio_queue /comm=="python3" && @in[tid]/ { @fault_bytes=sum(args->nr_sector*512); @fault_bios=count(); }
tracepoint:block:block_bio_queue /comm=="python3" && @rd[tid] && !@in[tid]/ { @read_bytes=sum(args->nr_sector*512); @read_bios=count(); }
tracepoint:block:block_bio_queue /comm=="python3" && !@rd[tid] && !@in[tid]/ { @other_bytes=sum(args->nr_sector*512); @other_bios=count(); }
END { clear(@in); clear(@rd); }
B
cp torch_faults.py rows.py /tmp; cd /tmp
sync; echo 3 > /proc/sys/vm/drop_caches; python3 torch_faults.py
for i in 1 2; do
bpftrace /tmp/t.bt > /tmp/o 2>&1 & p=$!; sleep 8
sync; echo 3 > /proc/sys/vm/drop_caches; python3 torch_faults.py
kill -INT $p; wait $p; cat /tmp/o; done
strace -f -e trace=read,pread64 -o /tmp/s python3 torch_faults.py; grep -oP '= \K\d+$' /tmp/s | awk '{s+=$1}END{print "returned by read calls",s,NR}'
