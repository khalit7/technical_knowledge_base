"""parse_nccl_choice.py: which algorithm and protocol NCCL chose for each collective and size in m_coll.py's default run.

  python3 parse_nccl_choice.py      # reads ~/kb_data/hardware/logs/l8_nccl_default.*.log (NCCL_DEBUG_SUBSYS=TUNING lines)
Writes ../runs/l8_nccl_choice.json: rows {op, bytes as NCCL logs them, algo, proto, channels}, and the transport lines
(host names stripped). NCCL logs the bytes of one rank's input: for all-gather that is half of the gathered output with 2 ranks.
"""
import glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = glob.glob(os.path.expanduser("~/kb_data/hardware/logs/l8_nccl_default.*.log"))
rows, trans = {}, set()
for f in LOGS:
    for line in open(f, errors="ignore"):
        line = re.sub(r"^\S+:\d+:\d+ ", "", line.strip())
        m = re.search(r"(AllReduce|AllGather|ReduceScatter|Broadcast): (\d+) Bytes -> Algo (\w+) proto (\w+) channel\{Lo\.\.Hi\}=\{(\d+)\.\.(\d+)\}", line)
        if m:
            k = (m.group(1), int(m.group(2)))
            rows[k] = {"op": m.group(1), "bytes": int(m.group(2)), "algo": m.group(3), "proto": m.group(4),
                       "channels": int(m.group(6)) - int(m.group(5)) + 1}
        if re.search(r"via SHM|P2P is disabled|Pattern|coll channels", line):
            trans.add(re.sub(r"^\[\d\] ", "", line)[:160])
out = {"what": "NCCL 2.30.7's choice per collective and size (TUNING log of the default run); bytes = one rank's input",
       "logs": len(LOGS), "rows": sorted(rows.values(), key=lambda r: (r["op"], r["bytes"])), "transport": sorted(trans)}
p = os.path.join(HERE, "../runs/l8_nccl_choice.json")
json.dump(out, open(p, "w"), indent=1)
print("wrote", p, len(out["rows"]), "rows")
for r in out["rows"]:
    if r["op"] == "AllReduce":
        print(r)
print("\n".join(out["transport"]))
