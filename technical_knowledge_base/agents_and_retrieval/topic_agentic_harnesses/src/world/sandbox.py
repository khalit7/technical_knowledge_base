"""The only place where a model's commands run. Nothing else in the world may start one.

run(argv, project) starts argv inside bubblewrap: no network, no home folder, no view of other processes. Only `project`, a throwaway
copy, can be written (it is /work inside); /usr and finch's own hands (/hands) can be read. A systemd scope caps memory and processes.
"""
import os, pathlib, shutil, signal, subprocess, tempfile, threading, time

HERE = pathlib.Path(__file__).resolve().parent
SECONDS, MEMORY, TASKS = 20, "512M", 64             # per command: wall time, memory in all, processes in all
OUTPUT, FILE, FOLDER, FILES = 1_000_000, 5_000_000, 50_000_000, 2_000     # bytes printed, bytes per file, bytes and files in the project
SLOTS = threading.Semaphore(4)                      # at most four commands at a time on this machine


def copy_project(source, folder=None):
    """A throwaway copy; only plain files are taken, never a link."""
    target = pathlib.Path(folder or tempfile.mkdtemp(prefix="finch_")) / "work"
    for root, dirs, files in os.walk(source, followlinks=False):
        dirs[:] = [d for d in dirs if d != "__pycache__" and not os.path.islink(os.path.join(root, d))]
        to = target / os.path.relpath(root, source); to.mkdir(parents=True, exist_ok=True)
        for f in files:
            p = os.path.join(root, f)
            if os.path.isfile(p) and not os.path.islink(p): shutil.copyfile(p, to / f)
    return target


def _size(folder):
    n = size = 0
    for root, dirs, files in os.walk(folder, followlinks=False):
        n += len(files) + len(dirs)
        for f in files:
            try: size += os.lstat(os.path.join(root, f)).st_size
            except OSError: pass
    return size, n


def command(argv, project, extra=()):
    return ["systemd-run", "--user", "--scope", "--quiet", "--collect", "-p", f"MemoryMax={MEMORY}", "-p", "MemorySwapMax=0", "-p", f"TasksMax={TASKS}", "--",
            "nice", "-n", "15", "prlimit", f"--fsize={FILE}", "--core=0", "--nofile=256", "--",
            "bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--cap-drop", "ALL", "--hostname", "kiosk", "--clearenv",
            "--setenv", "PATH", "/usr/bin", "--setenv", "HOME", "/tmp", "--setenv", "LANG", "C.UTF-8", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
            "--ro-bind", "/usr", "/usr", "--tmpfs", "/usr/local", "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--ro-bind", str(HERE / "hands.py"), "/hands/hands.py", *extra,
            "--bind", str(project), "/work", "--remount-ro", "/", "--chdir", "/work", *argv]


def run(argv, project, stdin="", seconds=SECONDS, extra=()):
    """Returns {output, code, seconds, stopped}. stopped names the limit that ended it, or is ''."""
    project = pathlib.Path(project).resolve()
    if project.name != "work" or not project.is_dir(): raise ValueError("only a throwaway copy made by copy_project may be used")
    with SLOTS:
        start, stopped, data, over = time.time(), [], bytearray(), threading.Event()
        p = subprocess.Popen(command(argv, project, extra), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)

        def stop(why):
            if not stopped: stopped.append(why)
            try: os.kill(p.pid, signal.SIGKILL)     # bwrap dies, and with it everything inside (--die-with-parent, own process space)
            except ProcessLookupError: pass

        def watch():
            while not over.wait(0.1):
                if time.time() - start > seconds: return stop("time")
                size, n = _size(project)
                if size > FOLDER or n > FILES: return stop("disk")

        def feed():
            try: p.stdin.write(stdin.encode()); p.stdin.close()
            except OSError: pass
        for f in (watch, feed): threading.Thread(target=f, daemon=True).start()
        while chunk := os.read(p.stdout.fileno(), 65536):
            data += chunk[:OUTPUT - len(data)]
            if len(data) >= OUTPUT: stop("output"); break
        p.stdout.close(); code = p.wait(); over.set()
        return {"output": data.decode("utf-8", "replace"), "code": code, "seconds": round(time.time() - start, 3), "stopped": "".join(stopped)}
