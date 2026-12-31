"""Parse raw/ into parts/22_js_data.js (window.CT_DATA). Every number the page draws comes from here."""
import json, re, pathlib
R = pathlib.Path("raw"); D = {}
txt = lambda n: (R / n).read_text()

def sections(s):
    """Split '### title' sections into [(title, body)]."""
    out = []
    for part in re.split(r"^### ", s, flags=re.M)[1:]:
        head, _, body = part.partition("\n")
        out.append((head.strip(), body.rstrip("\n")))
    return out

D["env_txt"] = txt("env.txt").strip()

# The hand-built container: one view per step
steps = []
for head, body in sections(txt("minictr.txt")):
    m = re.match(r"S(\d+) (.*)", head)
    if not m: continue
    kv, tries, rest = {}, [], []
    for line in body.splitlines():
        t = re.match(r"try (.*?): (.*)$", line)
        if t: tries.append([t[1], t[2]]); continue
        k = re.match(r"^([A-Za-z_]+): (.*)$", line)
        if k and int(m[1]) < 9: kv[k[1]] = k[2]
        else: rest.append(line)
    steps.append(dict(n=int(m[1]), title=m[2], kv=kv, tries=tries, out="\n".join(rest).strip()))
D["mini"] = steps
mt = txt("minictr.txt")
D["mini_upper"] = mt[mt.index("### after:"):].split("\n", 1)[1].strip()

# Namespace creation cost
c = txt("cost.txt"); ns = []
for line in c.splitlines():
    m = re.match(r"^(none|uts|ipc|pid|mnt|cgroup|time|user|net|all but user)\s+([\d.]+)\s+([\d.]+)\s+(\d+)$", line)
    if m: ns.append(dict(k=m[1], med=float(m[2]), p90=float(m[3]), fails=int(m[4])))
D["nscost"] = ns
D["cmdcost"] = [dict(med=float(m[1]), mn=float(m[2]), cmd=m[3]) for m in re.finditer(r"median_ms ([\d.]+) min_ms ([\d.]+)  (.*)", c)]

# docker stop matrix
stop = []
for head, body in sections(txt("stop_matrix.txt")):
    m = re.match(r"(\w+): docker run (.*)", head)
    if not m: D["dash_pid"] = int(body.strip()); continue
    s = re.search(r"stop_to_exit_s ([\d.]+) exit_code (\d+)", body)
    log = [l.strip() for l in body.splitlines() if re.match(r"^\s+[+-][\d.]+ s", l)]
    stop.append(dict(id=m[1], cmd="docker run " + m[2], s=float(s[1]), code=int(s[2]),
                     ckpt=re.search(r"checkpoint file: (.*)", body)[1], log=log,
                     term=any("SIGTERM received" in l for l in log), saved=any("checkpoint saved" in l for l in log)))
D["stop"] = stop

D["image_txt"] = txt("image.txt").strip()
D["runtime_txt"] = txt("runtime.txt").strip()
it = D["image_txt"]
D["copyup"] = [float(x) for x in re.findall(r"write \d: ([\d.]+) ms", it)]
D["starts"] = [float(x) for x in re.findall(r"^(\d+\.\d+)$", D["runtime_txt"], re.M)]

out = "window.CT_DATA=" + json.dumps(D, separators=(",", ":")) + ";\n"
pathlib.Path("parts/22_js_data.js").write_text(out)
print("wrote parts/22_js_data.js", len(out), "bytes")
