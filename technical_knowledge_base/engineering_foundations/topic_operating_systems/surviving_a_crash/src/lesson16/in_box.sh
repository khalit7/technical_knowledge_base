# in the box: what torch.save asks the kernel for, two checkpoints kept, a flipped bit, a rename across file systems
cd /tmp; cp /work/*.py .
cat > a.py <<'P'
import torch
torch.save({f'layer {i}': torch.ones(250_000) for i in range(10)}, 'ckpt.pt')
P
strace -f -e trace=openat,close,fsync,fdatasync,sync,syncfs,rename,renameat,renameat2 -o t.txt python3 a.py
echo "calls of fsync, fdatasync, sync or syncfs: $(awk "\$2 ~ /^(fsync|fdatasync|sync|syncfs)[(]/" t.txt | wc -l)"; grep -A1 "\"ckpt.pt\"" t.txt | cut -d" " -f2-
echo '== keep_two'; python3 keep_two.py; echo '== flip'; python3 flip.py; echo '== second run'; python3 second_run.py; echo '== cross'; python3 cross.py 2>&1 | tail -1
python3 -c "import sys,torch;print(sys.version.split()[0],torch.__version__)"
