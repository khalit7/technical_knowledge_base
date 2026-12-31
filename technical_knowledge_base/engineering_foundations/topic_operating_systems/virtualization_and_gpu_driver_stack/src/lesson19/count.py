"""count.py: in our virtual machine (Linux 6.12, root): starts a small second machine with QEMU and counts its VM exits (the kernel's counters in /sys/kernel/debug/kvm and the tracepoint kvm_userspace_exit) while it does one thing at a time."""
import os, subprocess, sys, time, glob
K = '/sys/kernel/debug/kvm/'
def cnt(): return {k: int(open(K + k).read()) for k in ('exits', 'io_exits', 'mmio_exits', 'halt_exits', 'irq_exits')}
T = '/sys/kernel/tracing/'
open(T + 'events/kvm/kvm_userspace_exit/trigger', 'w').write('hist:keys=reason'); open(T + 'events/kvm/kvm_exit/trigger', 'w').write('hist:keys=exit_reason:size=4096')
def hist(ev):
    out = {}
    for l in open(T + f'events/kvm/{ev}/hist'):
        if l.startswith('{'): k, v = l.strip('{ \n').split('} hitcount:'); out[k.split(':')[1].strip()] = int(v)
    return out
subprocess.run('truncate -s 64M /tmp/a.img; cp /tmp/a.img /tmp/b.img; dd if=/dev/urandom of=/tmp/a.img bs=1M count=16 conv=notrunc status=none; cp /tmp/a.img /tmp/b.img', shell=True)
env = dict(os.environ, LD_LIBRARY_PATH='/work/q/lib')
machine = sys.argv[1] if len(sys.argv) > 1 else 'pc'
cmd = ['/work/q/qemu-system-x86_64', '-L', '/work/q/share', '-enable-kvm', '-cpu', 'host', '-m', '256', '-smp', '1', '-display', 'none', '-nic', 'none', '-no-reboot', '-M', machine, '-kernel', '/work/q/vmlinuz', '-initrd', '/tmp/small.cpio',
 '-append', 'console=ttyS0 quiet loglevel=3 rdinit=/init mods=virtio_blk,scsi_common,scsi_mod,libata,ata_piix,sd_mod', '-serial', 'stdio', '-serial', 'null', '-device', 'virtio-serial-pci', '-chardev', 'null,id=n', '-device', 'virtconsole,chardev=n',
 '-drive', 'file=/tmp/a.img,if=ide,format=raw', '-drive', 'file=/tmp/b.img,if=virtio,format=raw', '-name', 'small,debug-threads=on']
p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, text=True, bufsize=1)
def until(s):
    while True:
        l = p.stdout.readline()
        if not l: sys.exit('the small machine ended')
        if s in l: return l.strip()
        if os.environ.get('V'): print('  |', l.rstrip())
until('ready'); print('boot:', cnt(), 'to QEMU:', sum(hist('kvm_userspace_exit').values())); time.sleep(1)
print('threads:', *[open(t).read().strip() for t in glob.glob(f'/proc/{p.pid}/task/*/comm')], sep=' | '); print([l.strip() for l in open(f'/proc/{p.pid}/status') if l.startswith(('VmRSS', 'VmSize'))])
def do(w, n):
    a, u, e = cnt(), hist('kvm_userspace_exit'), hist('kvm_exit'); p.stdin.write(f'{w} {n}\n'); p.stdin.flush(); l = until('done')
    b, v, f = cnt(), hist('kvm_userspace_exit'), hist('kvm_exit'); d = lambda x, y: {k: y[k] - x.get(k, 0) for k in y if y[k] - x.get(k, 0)}
    print(f'{w:8} {n:10} exits {b["exits"]-a["exits"]:7}  to QEMU {sum(d(u, v).values()):6}  {l[5:]}'); print('        ', 'why:', d(e, f), 'qemu:', d(u, v), flush=True)
for w, n in [('nothing', 0)] * 3 + [('add', 10**8)] * 2 + [('call', 10**5)] * 2 + [('cpuid', 10**4)] * 2 + [('touch', 10**4), ('untouch', 10**4)] * 2 + [('sleep', 100)] * 2 + [('serial', 1000), ('virtcon', 1000)] * 2 + [('ide', 1000), ('virtio', 1000)] * 2 + [('nothing', 0)]: do(w, n)
p.stdin.write('off 0\n'); p.stdin.flush(); p.wait()
