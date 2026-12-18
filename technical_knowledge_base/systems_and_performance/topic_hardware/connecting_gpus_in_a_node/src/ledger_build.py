"""ledger_build.py: label this page's knowledge ledger (src/ledger.json) after `python3 html_utils/ledger.py init`.
Own units: Reading tab core, Advanced and Further reading depth, the header's sentences fat; each keyed by a snippet of its own text.
Inherited units: the old Interconnects and scaling ledger's units in this lesson's scope (ids 35-106, 172-219, 298-305, 340-347, 363, 367, 368),
each mapped by hand to where it now lives (this page, or still owned by Interconnects and scaling) with "from" naming its old id.
Run: python3 src/ledger_build.py <old ledger json>  (the old ledger as of commit cd54ac2c1)."""
import json, re, sys, html
from pathlib import Path
H = Path(__file__).resolve().parent
units = [u for u in json.load(open(H / "ledger.json")) if not str(u.get("from", "")).startswith("interconnects")]
norm = lambda t: re.sub(r"\s+", " ", html.unescape(t)).strip().lower()
for u in units:
    t = norm(u["text"]); u["label"] = {"t-read": "core", "t-adv": "depth", "t-more": "depth"}.get(u["tab"], "fat")
    u["key"] = "" if u["label"] == "fat" else (t[:60] if len(t) <= 60 else t[max(0, len(t) // 2 - 30):len(t) // 2 + 30]).strip()
    if u["label"] != "fat" and len(u["key"]) < 4: u["label"] = "fat"; u["key"] = ""
IC = "owned:systems_and_performance/topic_hardware/interconnects_and_scaling"
M = {35: "the alpha-beta model charges a message", 36: "the cost of posting the copy", 37: "fixed cost of a message, paid whatever its size", 38: "t(n) = α + n ÷ β",
 39: "the half-bandwidth size", 40: "3.33 µs end to end", 41: "table 5", 42: IC, 43: IC, 44: None, 45: "the bigger a message must be to use it", 46: "1.5 mb",
 47: "buckets (groups of gradients summed together) of 25 mib by default", 48: "they sit on the critical path", 49: IC, 50: IC, 51: IC, 52: IC, 53: IC, 54: IC, 55: None,
 56: "one direction or both added?", 57: IC, 58: "this course quotes one direction unless it says otherwise", 59: "true for an h100's nvlink against pcie 5.0 x16", 60: "900 against 128",
 61: "against the bench's exchange, 450 gb/s each way against 13.1, it is 34 times", 62: None, 63: "pcie: how fast is the wire", 64: "the standard link between a computer's cpu and the cards",
 65: "the standard link between a computer's cpu and the cards", 66: "pcie (pci express)", 67: "each lane is two pairs of wires", 68: "is built for 16 lanes",
 69: "sets how fast each lane signals", 70: "8b/10b (20% overhead)", 71: "15.8", 72: "pci-sig's own figures are both directions added", 73: "years other than 3.0 and 7.0",
 74: "pcie 8.0 targets 256 gt/s", 75: "hang off pcie switches", 76: None, 77: "one gpu reading or writing another gpu's memory directly", 78: "gpudirect rdma",
 79: "still caps an 800 gb/s network card", 80: "the bench's rtx 5090s have no nvlink", 81: "16.06 gb ÷ 13.1 gb/s", 82: "nvlink and nvswitch: what does a datacenter node use",
 83: "why does tensor parallelism stay inside an nvlink node", 84: "a mesh is not a switch", 85: "nvidia's direct link between gpus", 86: "a switch chip that joins the nvlinks of many gpus",
 87: "one nvlink domain", 88: "peer-to-peer always on", 89: "3,000 gb/s (3,600 first announced)", 90: "216 tb/s per rack", 91: "the course world uses 3.0",
 92: "seven dedicated 128 gb/s", 93: "7 infinity fabric links of 128 gb/s", 94: "64 to any one other gpu", 95: "semianalysis attributes", 96: "72 blackwell gpus and 36 grace cpus",
 97: "nine switch trays", 98: "tensor or expert parallelism of up to 72", 99: "in-switch reduction", 100: "nvswitch from hopper on can add inside the switch",
 101: "in-fabric multicast and reductions", 102: "nvls from version 2.17", 103: "1.75 times that cutting each gpu's bytes", 104: "google's tpus join chips directly in a torus",
 105: "nvlink-c2c joins a grace cpu", 106: "ualink is an open scale-up standard", 172: "collectives: what does summing the gradients send", 173: "is an operation that every gpu in a group joins",
 174: "which parallelism calls which collective", 175: "nccl (the nvidia collective communications library)", 176: None, 177: "recursive doubling", 178: "term for the additions is dropped",
 179: "the in-switch row is idealised", 180: "full bandwidth and a logarithmic latency", 181: None, 182: "a chunk's shade counts", 183: None, 184: None, 185: IC, 186: IC, 187: None,
 188: "busbw = algbw", 189: "for a ring, busbw is each wire's rate", 190: "with sharp enabled", 191: "busbw may not represent any", 192: "is nvls or a hierarchy at work", 193: IC,
 194: "bekman, ml engineering", 195: IC, 196: None, 197: "76 to 81%", 198: "1.29 times", 199: IC, 200: "nccl picks algorithm (ring, tree, nvls, collnet, pat)",
 201: "ll sends 4 bytes of data with a 4-byte flag", 202: "tree with ll up to 96 kib", 203: "whose step count grows with log", 204: IC, 205: IC, 206: IC, 207: IC, 208: IC,
 209: None, 210: IC, 211: IC, 212: None, 213: IC, 214: IC, 215: IC, 216: IC, 217: IC, 218: "1.75 times that cutting each gpu's bytes", 219: IC, 298: IC, 299: IC, 300: IC, 301: IC,
 302: IC, 303: IC, 304: IC, 305: IC, 340: "3.0 mb", 341: "n ½ = 64 kb", 342: "1.29 times", 343: IC, 344: IC, 345: IC, 346: "effective bandwidth = n ÷ t(n)",
 347: "64 to any one other gpu", 363: "count the trays", 367: None, 368: "marvell agreed to buy lumentum"}
old = {u["id"]: u for u in json.load(open(sys.argv[1]))}
n = max(u["id"] for u in units)
for oid, v in M.items():
    o = old[oid]; n += 1
    u = {"id": n, "tab": "inherited", "section": o["section"], "text": o["text"], "from": f"interconnects_and_scaling ledger id {oid}"}
    if v is None: u.update(label="fat", key="")
    elif v == IC: u.update(label=IC, key=o["key"])
    elif oid == 368: u.update(label="volatile", key=v)
    else: u.update(label="core" if o["label"] == "core" else "depth", key=v)
    units.append(u)
json.dump(units, open(H / "ledger.json", "w"), indent=1, ensure_ascii=False)
print(len(units), "units")
