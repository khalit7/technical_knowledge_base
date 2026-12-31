"""Lesson 17: a container made by hand, in Python: private views (namespaces), a limit (cgroup), files of its own (layers). Needs root, so it runs in the guest.
RUN: guest -- 'python3 s17_by_hand.py'"""
import ctypes, os, socket, subprocess

libc = ctypes.CDLL(None, use_errno=True)


def mount(what, where, kind='', flags=0, options=''):
    if libc.mount(what.encode(), where.encode(), kind.encode() or None, flags, options.encode() or None): raise OSError(ctypes.get_errno(), f'mount {where}')


def view(who):                                           # what does this program see?
    seen = [p for p in os.listdir('/proc') if p.isdigit()]
    print(f"{who:22} I am process {os.getpid():3}; processes {len(seen):3}; name {socket.gethostname():9}; network {[n for _, n in socket.if_nameindex()]}; memory limit {limit()}; /secret {'there' if os.path.exists('/secret') else 'not there'}", flush=True)


def limit():
    group = open('/proc/self/cgroup').read().strip().split('::')[1]
    try: return open(f'/sys/fs/cgroup{group}/memory.max').read().strip()
    except OSError: return 'none' if group == '/' else 'not visible'


open('/secret', 'w').write('key'); view('outside')
# 1. a limit: a folder in /sys/fs/cgroup is a group; its files are its limits
open('/sys/fs/cgroup/cgroup.subtree_control', 'w').write('+memory +pids'); os.mkdir('/sys/fs/cgroup/job')
open('/sys/fs/cgroup/job/memory.max', 'w').write('300000000'); open('/sys/fs/cgroup/job/pids.max', 'w').write('100')
# 2. files of its own: the image is only read; changes go into another folder on top
for d in ('image', 'changes', 'work', 'root'): os.makedirs('/tmp/c/' + d)
subprocess.run("cp -a /usr /tmp/c/image/; cd /tmp/c/image; ln -s usr/bin bin; ln -s usr/lib lib; ln -s usr/lib64 lib64; mkdir proc tmp sys", shell=True, check=True)
mount('overlay', '/tmp/c/root', 'overlay', 0, 'lowerdir=/tmp/c/image,upperdir=/tmp/c/changes,workdir=/tmp/c/work')
r, w = os.pipe()
if os.fork() == 0:
    open('/sys/fs/cgroup/job/cgroup.procs', 'w').write(str(os.getpid()))
    # 3. private views: process numbers, mounts, network, name, shared memory
    os.unshare(os.CLONE_NEWPID | os.CLONE_NEWNS | os.CLONE_NEWNET | os.CLONE_NEWUTS | os.CLONE_NEWIPC)
    inside = os.fork()                                   # the first process born in the new view of process numbers is number 1 there
    if inside: os.write(w, str(inside).encode()); os.waitpid(inside, 0); os._exit(0)
    MS_REC, MS_PRIVATE, MNT_DETACH = 16384, 1 << 18, 2
    mount('none', '/', '', MS_REC | MS_PRIVATE)          # our mounts are nobody else's business
    socket.sethostname('container'); os.chdir('/tmp/c/root'); os.mkdir('old')
    if libc.syscall(155, b'.', b'old'): raise OSError(ctypes.get_errno(), 'pivot_root')      # 155: pivot_root on x86-64; the new files become "/"
    os.chdir('/'); mount('proc', '/proc', 'proc'); libc.umount2(b'/old', MNT_DETACH); os.rmdir('/old')
    view('inside'); open('/tmp/result', 'w').write('made inside'); os.execv('/usr/bin/python3', ['python3', '-c', "print('inside: any program of the image runs here:', __import__('sys').version.split()[0])"])
os.wait()
print('outside, the same process had the number', os.read(r, 20).decode())
print(f"its group: limit {open('/sys/fs/cgroup/job/memory.max').read().strip()} bytes, most used {open('/sys/fs/cgroup/job/memory.peak').read().strip()}")
print('what it wrote is in the layer of changes:', open('/tmp/c/changes/tmp/result').read(), '; in the image:', os.path.exists('/tmp/c/image/tmp/result'))
print('kinds of private views this kernel has:', ' '.join(sorted(n for n in os.listdir('/proc/self/ns') if 'for_children' not in n)))
