# steps.py: by_hand.py again, saying after each line what the process can see (for the figure of section 4)
import fcntl, os, socket, struct, subprocess

def look(line):
    try: seen = len([p for p in os.listdir("/proc") if p.isdigit()])
    except OSError: seen = "none"
    with_image = os.path.exists("/job.py")
    with socket.socket() as s: up = struct.unpack("16xh", fcntl.ioctl(s, 0x8913, struct.pack("16s2x", b"lo") + bytes(14))[:18])[0] & 1
    print(f"{line} | {os.getpid()} | {seen} | {socket.gethostname()} | {'image' if with_image else 'machine'} | {len(socket.if_nameindex())} card, {'up' if up else 'down'}", flush=True)

look("start")
os.unshare(os.CLONE_NEWPID | os.CLONE_NEWNS | os.CLONE_NEWNET | os.CLONE_NEWUTS)
look("unshare")
if os.fork() == 0:
    look("fork")
    socket.sethostname("by-hand")
    look("sethostname")
    subprocess.run(["mount", "--make-rprivate", "/"])
    os.chroot("image")
    os.chdir("/")
    look("chroot")
    subprocess.run(["mount", "-t", "proc", "proc", "/proc"])
    look("proc")
    os.execv("/usr/local/bin/python3", ["python3", "/job.py"])
os.wait()
