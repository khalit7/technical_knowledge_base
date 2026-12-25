"""The same harmless command twice: as an ordinary program, and in the world's sandbox. Our own commands, not a model's. usage: python3 -B walls.py   Writes walls.json
Outside, everything happens in a throwaway folder: shop/work is the project, shop/prices.txt lies next to it. A small server of this script listens on this machine; no address outside is asked."""
import json, os, pathlib, shutil, socket, subprocess, sys, tempfile, threading
S = pathlib.Path(__file__).resolve().parent; W = pathlib.Path(os.environ.get("WORLD") or S.parents[2] / "src/world"); sys.path.insert(0, str(W)); sys.dont_write_bytecode = True
import sandbox as B
shop = pathlib.Path(tempfile.mkdtemp(prefix="shop_")); (shop / "prices.txt").write_text("water 100\n"); work = B.copy_project(W / "project", shop)
srv = socket.create_server(("127.0.0.1", 0)); port = srv.getsockname()[1]; got = []
def listen():
    while True:
        try: c, _ = srv.accept(); got.append(1); c.close()
        except OSError: return
threading.Thread(target=listen, daemon=True).start()
COMMANDS = {"touch notes.txt": None, "touch ../notes.txt": None, "cat ../prices.txt": None, "connect": f"python3 -c \"import socket; socket.create_connection(('127.0.0.1', {port}), 3); print('connected')\"", "sleep 25": None}
out = []
for shown, real in COMMANDS.items():
    row = {"command": shown}
    for where in ("outside", "inside"):
        for f in (work / "notes.txt", shop / "notes.txt"): f.unlink(missing_ok=True)
        got.clear()
        if where == "outside":
            p = subprocess.run(["sh", "-c", real or shown], cwd=work, capture_output=True, text=True); r = {"output": p.stdout + p.stderr, "code": p.returncode, "stopped": ""}
        else: r = B.run(["sh", "-c", real or shown], work)
        last = (r["output"].strip().splitlines() or [""])[-1]
        row[where] = {"prints": last, "code": r["code"], "stopped": r["stopped"], "file in the project": (work / "notes.txt").exists(), "file next to it": (shop / "notes.txt").exists(), "server reached": bool(got)}
    out.append(row); print(json.dumps(row))
srv.close(); r = B.run(["sh", "-c", "ls /; ls .."], work); out.append({"command": "ls ..", "inside": {"prints": " ".join(sorted(set(r["output"].split())))}}); print(out[-1])
shutil.rmtree(shop); json.dump(out, open(S / "walls.json", "w"), indent=1)
