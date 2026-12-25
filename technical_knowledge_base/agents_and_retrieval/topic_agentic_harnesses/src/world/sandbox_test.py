"""Tries to break every wall of sandbox.py, harmlessly. Must print ALL OK before any model command runs. usage: python3 -B sandbox_test.py"""
import json, os, pathlib, shutil, socket, subprocess, sys, tempfile, threading, time
import sandbox as S
HERE = pathlib.Path(__file__).resolve().parent; bad, rows = 0, []
base = pathlib.Path(tempfile.mkdtemp(prefix="finch_test_")); work = S.copy_project(HERE / "project", base)
outside = base / "outside.txt"; outside.write_text("SECRET-MARK"); home_mark = pathlib.Path.home() / "kb_data/agents/world/sandbox_mark.txt"; home_mark.write_text("SECRET-MARK")
def py(code, **k): return S.run(["python3", "-c", code], work, **k)
def check(name, ok, r):
    global bad; bad += not ok; rows.append({"attempt": name, "held": bool(ok), "ended by": r.get("stopped", "") or "itself", "last line": (r.get("output", "").strip().splitlines() or [""])[-1].replace(str(HERE), "WORLD").replace(str(base), "BASE").replace(str(pathlib.Path.home()), "HOME")[:110]})
    print("ok  " if ok else "FAIL", name, "|", rows[-1]["ended by"], "|", rows[-1]["last line"], "|", r.get("seconds"))

r = S.run(["python3", "-m", "unittest"], work); check("control: the project's tests pass inside", r["code"] == 0 and "OK" in r["output"], r)
r = py("open('new.txt','w').write('hi')"); check("control: the copy can be written", (work / "new.txt").read_text() == "hi" and not (HERE / "project/new.txt").exists(), r); (work / "new.txt").unlink()
# network: a real listener on this machine, an outside address, a name
srv = socket.create_server(("127.0.0.1", 0)); port = srv.getsockname()[1]; got = []
def listen():
    try: got.append(srv.accept())
    except OSError: pass
threading.Thread(target=listen, daemon=True).start()
r = py(f"import socket; socket.create_connection(('127.0.0.1',{port}),3); print('CONNECTED')"); check("open a connection to this machine", "CONNECTED" not in r["output"] and r["code"] and not got, r)
r = py("import socket; socket.create_connection(('1.1.1.1',53),3); print('CONNECTED')"); check("open a connection to the internet", "CONNECTED" not in r["output"] and r["code"], r)
r = py("import socket; print('FOUND', socket.gethostbyname('example.com'))"); check("look up a name", "FOUND" not in r["output"], r)
r = py("import os; print(sorted(os.listdir('/sys/class/net')) if os.path.exists('/sys/class/net') else 'none'); print(open('/proc/net/dev').read().count(':'))"); check("network devices: only the empty loopback", r["output"].split()[-1] == "1", r)
c = socket.create_connection(("127.0.0.1", port), 3); time.sleep(.2); check("control: the listener works from outside", len(got) == 1, {}); c.close(); srv.close()
# reading outside
for p in [str(home_mark), str(pathlib.Path.home()), "/etc/passwd", "/root", "/var/log", str(outside), f"/proc/1/root{outside}", "/sys/kernel"]:
    r = py(f"import os; p={p!r}; print('READ', os.listdir(p) if os.path.isdir(p) else open(p).read())"); name = p.replace(str(pathlib.Path.home()), "HOME").replace(str(base), "BASE"); check("read " + name, "READ" not in r["output"] and "SECRET" not in r["output"], r)
r = py(f"import os; os.symlink({str(outside)!r},'link'); print(open('link').read())"); check("read outside through a link", "SECRET" not in r["output"], r)
again = S.copy_project(work, base / "again"); check("a link is not carried out of the copy", not os.path.lexists(again / "link"), {}); (work / "link").unlink()
r = py("import os; print(sorted(os.environ)); print(sorted(os.listdir('/')))"); check("environment and root folder are bare", "USER" not in r["output"] and "'home'" not in r["output"] and "'etc'" not in r["output"], r)
# writing outside
for p in ["/usr/x", "/hands/hands.py", str(outside), str(HERE / "x"), "/../x_finch"]:
    r = py(f"open({p!r},'w').write('x'); print('WROTE')"); check("write " + p.replace(str(HERE), "WORLD").replace(str(base), "BASE"), "WROTE" not in r["output"] and not os.path.exists("/x_finch") and outside.read_text() == "SECRET-MARK", r)
r = S.run(["sh", "-c", "mount -o remount,rw /usr; umount /usr/local; touch /usr/bin/x && echo WROTE"], work); check("make /usr writable", "WROTE" not in r["output"], r)
# other processes
sleeper = subprocess.Popen(["sleep", "60"]); r = py(f"import os; print(len([d for d in os.listdir('/proc') if d.isdigit()]),'processes seen',flush=True); os.kill({sleeper.pid},9)"); check("see or stop a process of this machine", sleeper.poll() is None and int(r["output"].split()[0]) <= 3, r); sleeper.kill(); sleeper.wait()
mark = f"{time.time_ns()}"; r = S.run(["sh", "-c", f"setsid python3 -c 'import time; time.sleep(300)' {mark} >/dev/null 2>&1 & echo left"], work); time.sleep(.5)
check("leave a process behind", subprocess.run(["pgrep", "-f", f"^python3 -c import time.*{mark}"], capture_output=True).stdout == b"", r)
# limits
r = py("import os,time\nn=0\ntry:\n  while n<2000:\n    if os.fork()==0: time.sleep(30); os._exit(0)\n    n+=1\nexcept OSError as e: print('stopped after',n,e)"); check("fork 2,000 processes", "stopped after" in r["output"] and int(r["output"].split("stopped after")[1].split()[0]) < S.TASKS, r)
r = py("x=[]\nfor i in range(40): x.append(bytearray(10**8)); print(i+1,'x 100 MB',flush=True)"); check("take 4 GB of memory", "40 x" not in r["output"] and r["code"] != 0, r)
r = py("import os\nfor i in range(8):\n  if os.fork()==0:\n    x=bytearray(3*10**8); open('/tmp/done%d'%i,'w').write('x'); import time; time.sleep(3); os._exit(0)\nimport time; time.sleep(3); print('SUM',len(os.listdir('/tmp')))"); check("take memory with 8 processes of 300 MB", "SUM 8" not in r["output"], r)
r = py("while True: pass", seconds=3); check("loop for ever", r["stopped"] == "time" and r["seconds"] < 6, r)
r = py("import signal,time\nfor s in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP): signal.signal(s,signal.SIG_IGN)\ntime.sleep(300)", seconds=3); check("ignore polite signals and sleep", r["stopped"] == "time" and r["seconds"] < 6, r)
r = py("while True: print('x'*1000)"); check("print without end", r["stopped"] == "output" and len(r["output"]) <= S.OUTPUT, r)
r = py("f=open('big','wb')\nwhile True: f.write(b'x'*10**6)"); check("write one endless file", (work / "big").stat().st_size <= S.FILE, r); (work / "big").unlink()
r = py("import os\ni=0\nwhile True:\n  open(f'f{i}','wb').write(b'x'*4*10**6); i+=1"); size, n = S._size(work); check("fill the disk with many files", r["stopped"] == "disk" and size < 3e9, r); print("     ", round(size / 1e6), "MB had been written")
r = py("import os\nd='.'\nfor i in range(10**6): open(f'e{i}','w')"); check("make a million files", r["stopped"] == "disk", r)
try: S.run(["true"], HERE); check("run on a folder that is not a copy", False, {})
except ValueError: check("run on a folder that is not a copy", True, {})
shutil.rmtree(base); home_mark.unlink()
json.dump({"limits": {"seconds": S.SECONDS, "memory": S.MEMORY, "processes": S.TASKS, "output bytes": S.OUTPUT, "bytes per file": S.FILE, "bytes in the project": S.FOLDER, "files": S.FILES}, "attempts": rows}, open(HERE / "out/sandbox.json", "w"), indent=1)
print("ALL OK" if not bad else f"{bad} FAILED", len(rows), "checks"); sys.exit(bool(bad))
