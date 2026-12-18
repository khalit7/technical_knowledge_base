"""sass_inflight.py: how many 16-byte loads each thread of m_inside.py's read kernel really keeps in flight.

  sh ../../../src/world/gpu.sh hw-l2 $P sass_inflight.py        # a few seconds; one tiny launch per variant

Launches read_sum exactly as m_inside.py inflight does (same arguments, so Triton compiles the same specialisation), takes
the compiled cubin, disassembles it with the cuobjdump that ships with Triton, and counts the global loads (LDG) in the main
loop body, the block that ends with the loop's backward branch. ptxas unrolls the source loop by 4, so U = 1 in the
source becomes 4 loads in flight per thread and U = 4
becomes 16. Writes ../runs/l2_inflight_sass.json.
"""
import json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import torch  # noqa: E402
import triton  # noqa: E402
import m_inside as M  # noqa: E402
M.W.require_lock()

BIN = os.path.join(os.path.dirname(triton.__file__), "backends", "nvidia", "bin")
out = {"what": "16-byte global loads (LDG.E.128) in the main loop of m_inside.read_sum, per thread, after ptxas unrolls it",
       "triton": triton.__version__, "rows": []}
x = torch.randn(512 * 2**20 // 4, device="cuda")
n = x.numel()
for U in (1, 4):
    per = n // 170
    per -= per % (32 * 4 * U)
    o = torch.empty(170 * 32 * 4, device="cuda")
    k = M.read_sum[(170,)](x, o, per, U=U, V=4, THREADS=32, num_warps=1, num_stages=1)
    torch.cuda.synchronize()
    with tempfile.TemporaryDirectory() as td:
        c = os.path.join(td, "k.cubin")
        open(c, "wb").write(k.asm["cubin"])
        sass = subprocess.run([os.path.join(BIN, "cuobjdump"), "-sass", c], capture_output=True, text=True).stdout
    lines = sass.splitlines()
    # the main loop: from the first LDG to the first backward branch after it
    addr = lambda l: int(re.search(r"/\*([0-9a-f]{4})\*/", l).group(1), 16)
    body, started = [], False
    for l in lines:
        if "LDG" in l:
            started = True
        if started:
            body.append(l)
            m = re.search(r"BRA(?:\.U)?\s+(?:!?U?P\d+,\s*)?0x([0-9a-f]+)", l)
            if m and int(m.group(1), 16) < addr(l):
                break
    nl = sum("LDG.E.128" in l for l in body)
    out["rows"].append({"U_in_source": U, "loads_in_flight_per_thread": nl, "bytes_in_flight_per_warp": nl * 16 * 32,
                        "ptx_loads_per_iteration": k.asm["ptx"].count("ld.global"), "ldg_total": sass.count("LDG")})
    print(out["rows"][-1])
p = os.path.join(HERE, "../runs/l2_inflight_sass.json")
open(p, "w").write(json.dumps(out, indent=1) + "\n")
print("wrote", os.path.abspath(p))
