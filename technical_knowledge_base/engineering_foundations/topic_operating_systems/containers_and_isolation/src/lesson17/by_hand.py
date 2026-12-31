# by_hand.py: a container in ten lines. Needs root: we run it in a virtual machine
import os, socket, subprocess

os.unshare(os.CLONE_NEWPID | os.CLONE_NEWNS | os.CLONE_NEWNET | os.CLONE_NEWUTS)
if os.fork() == 0:
    socket.sethostname("by-hand")
    subprocess.run(["mount", "--make-rprivate", "/"])
    os.chroot("image")
    os.chdir("/")
    subprocess.run(["mount", "-t", "proc", "proc", "/proc"])
    os.execv("/usr/local/bin/python3", ["python3", "/job.py"])
os.wait()
