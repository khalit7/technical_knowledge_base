# view.py: what does this program see?
import os, platform, socket

seen = [p for p in os.listdir("/proc") if p.isdigit()]
print("my number     ", os.getpid())
print("processes     ", len(seen))
print("host name     ", socket.gethostname())
print("network       ", *[name for _, name in socket.if_nameindex()])
print("folder /      ", *sorted(os.listdir("/")))
print("system files  ", platform.freedesktop_os_release()["PRETTY_NAME"])
print("user number   ", os.getuid())
print("kernel        ", platform.release())
print("CPUs          ", os.cpu_count())
print("memory        ", open("/proc/meminfo").readline().split()[1], "kB")
