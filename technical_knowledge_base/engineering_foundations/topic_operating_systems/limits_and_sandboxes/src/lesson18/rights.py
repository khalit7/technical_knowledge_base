# rights.py: what may this process do?
import os

def attempt(name, action):
    try:
        action(); print(f"{name:32} yes")
    except OSError as e:
        print(f"{name:32} no: {e.strerror}")

for line in open("/proc/self/status"):
    if line.startswith(("CapEff", "NoNewPrivs")): print(line.strip())
attempt("read a private file of user 1000", lambda: open("/work/private.txt").read())
attempt("give that file to user 0", lambda: os.chown("/work/private.txt", 0, 0))
attempt("write into /etc", lambda: open("/etc/new", "w").close())
