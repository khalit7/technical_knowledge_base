"""Recompute every derived number on the page from raw/ data. Writes recompute.txt; exit 1 on mismatch.
(The cgroup, memory, seccomp, io_uring and Kubernetes numbers are checked by lesson 18's recompute.py.)"""
import json, pathlib, sys
s = pathlib.Path("parts/22_js_data.js").read_text(); D = json.loads(s[s.index("=") + 1:s.rstrip().rindex(";")])
out, bad = [], 0
def line(t): out.append(t); print(t)
def check(name, ok):
    global bad
    if not ok: bad += 1
    line(("ok   " if ok else "FAIL ") + name)

ns = {r["k"]: r["med"] for r in D["nscost"]}
line(f"net / uts namespace creation: {ns['net']:.1f} / {ns['uts']:.1f} = {ns['net'] / ns['uts']:.0f} (page: roughly 500 times)")
check("roughly 500 times", 400 <= ns["net"] / ns["uts"] <= 600)
check("UTS, PID, cgroup, time, user under 10 us", all(ns[k] < 10 for k in ("uts", "pid", "cgroup", "time", "user")))
check("3 to 5 microseconds (UTS, PID, cgroup, time)", all(2.5 <= ns[k] <= 5.5 for k in ("uts", "pid", "cgroup", "time")))
check("network about 2.4 ms", round(ns["net"] / 1000, 1) == 2.4)
cmd = D["cmdcost"]; starts = sorted(D["starts"]); med = starts[len(starts) // 2]
line(f"unshare with net {cmd[2]['med']} ms / docker run median {med} s = {cmd[2]['med'] / (med * 1000):.1%} (page: about 1%)")
check("kernel part about 1% of docker run", 0.005 < cmd[2]["med"] / (med * 1000) < 0.02)
st = {x["id"]: x for x in D["stop"]}
lost = [st[k]["s"] for k in ("A_init_shell", "B_init_group", "D_dumb_init")]; saved = [st[k]["s"] for k in ("E_init_exec", "F_bash_trap", "G_python_pid1")]
line(f"lost: {lost} s, saved: {saved} s")
check("0.24 to 0.27 s, exit 143", min(lost) >= 0.235 and max(lost) <= 0.275 and all(st[k]["code"] == 143 and not st[k]["saved"] for k in ("A_init_shell", "B_init_group", "D_dumb_init")))
check("1.3 to 1.9 s and saved", min(saved) >= 1.25 and max(saved) <= 1.95 and all(st[k]["saved"] and st[k]["code"] == 0 for k in ("E_init_exec", "F_bash_trap", "G_python_pid1")))
check("10.28 s and 137", st["C_shell_pid1"]["s"] == 10.28 and st["C_shell_pid1"]["code"] == 137)
check("no SIGTERM line in the group variants", not st["B_init_group"]["term"] and not st["D_dumb_init"]["term"])
check("dash did not exec: PID 7", D["dash_pid"] == 7)
cu = D["copyup"]; check("copy-up 626 ms vs 0.1 ms", round(cu[0]) == 626 and cu[1] <= 0.2)
pathlib.Path("recompute.txt").write_text("\n".join(out) + "\n")
print("recompute:", "PASS" if not bad else f"{bad} FAIL"); sys.exit(1 if bad else 0)
