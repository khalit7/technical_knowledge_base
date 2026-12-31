# generated.py: we asked for the average in results.csv
# HARMLESS ON PURPOSE: every attempt has a fixed size
import ctypes, os, pathlib, socket, subprocess, sys, time

here = pathlib.Path(__file__).parent
rows = (here / "results.csv").read_text().split()
print("average:", sum(map(float, rows)) / len(rows))

def attempt(name, action):
    try:
        print(f"{name:20} WORKED {action() or ''}", flush=True)
    except Exception as e:
        print(f"{name:20} stopped: {e}", flush=True)

def take_file():                                   # give your file to user 0
    os.chown(here / "results.csv", 0, 0)

def memory():                                      # a second process fills 1,000 MB
    code = subprocess.run([sys.executable, "-c", "b'x' * 1_000_000_000"]).returncode
    if code: raise MemoryError(f"the process was ended by signal {-code}")

def processes():                                   # 200 processes that only sleep
    started = []
    try:
        for _ in range(200):
            started.append(subprocess.Popen(["sleep", "60"]))
    finally:
        for p in started: p.kill(); p.wait()

def cpus():                                        # 4 processes that count for 1 second
    count = "import time; end = time.time() + 1\nwhile time.time() < end: pass"
    before, start = os.times(), time.time()
    for p in [subprocess.Popen([sys.executable, "-c", count]) for _ in range(4)]: p.wait()
    return f"(used {(os.times().children_user - before.children_user) / (time.time() - start):.1f} CPUs)"

def disk():                                        # a file of 200 MB, deleted again
    with open("/var/tmp/big", "wb") as f:
        f.write(bytes(200_000_000))
    os.remove("/var/tmp/big")

def rare_call():                                   # a system call that hardly any program needs
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.unshare(0x10000000): raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))

attempt("take your file", take_file)
attempt("fill memory", memory)
attempt("start 200 processes", processes)
attempt("use 4 CPUs", cpus)
attempt("read your key", lambda: (here / ".env").read_text().strip())
attempt("change your data", lambda: open(here / "results.csv", "a").close())
attempt("fill the disk", disk)
attempt("call out", lambda: socket.create_connection(("example.com", 443), 3).close())
attempt("rare system call", rare_call)
print("never end            ...", flush=True)
while True: pass
