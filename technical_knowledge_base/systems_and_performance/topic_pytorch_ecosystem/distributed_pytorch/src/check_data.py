"""After the build: (1) the page embeds exactly what build_data.py makes from inputs/ now; (2) every number written
in prose (not filled by JavaScript) equals the recorded value; (3) no private paths, no em dashes.
    python3 check_data.py"""
import json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
I = os.path.join(H, "inputs")
J = lambda n: json.load(open(os.path.join(I, n + ".json")))
page = open(os.path.join(H, "..", "index.html"), encoding="utf-8").read()
bad = 0

# (1) embedded data
before = open(os.path.join(H, "parts", "22_dpt_data.js")).read()
subprocess.run([sys.executable, os.path.join(H, "build_data.py")], check=True, capture_output=True)
after = open(os.path.join(H, "parts", "22_dpt_data.js")).read()
emb = re.search(r"window\.DPT=(\{.*?\});\n</script>", page, re.S)
ok1 = before == after and emb and after.strip() == ("window.DPT=" + emb.group(1) + ";")
print("embedded data = inputs:", bool(ok1)); bad |= not ok1
D = json.loads(emb.group(1))
C3 = J("compose3d")["ranks"]

# (2) prose numbers against data
# A5 to A8 and A10 are lesson 20's Advanced tab (../../dtensor) since 2026-12-24; their recordings are still here, so their sentences are checked there.
moved = open(os.path.join(H, "..", "..", "dtensor", "index.html"), encoding="utf-8").read()
def has(s):
    return s in page or s in moved
chk = []
def c(lit, val, cond=True):
    chk.append((lit, val, cond and has(lit)))
r0 = lambda n: J(n)["ranks"][0]
fs = {m: r0("fsdpm_" + m) for m in ("fsdp4", "hsdp", "raf2", "ddp4")}
c("3,187,200", fs["fsdp4"]["mem"]["state"]["params"], fs["fsdp4"]["mem"]["state"]["params"] == 3187200)
c("6,374,400", fs["hsdp"]["mem"]["state"]["params"], fs["hsdp"]["mem"]["state"]["params"] == 6374400)
c("14: 9 all-gathers, 5 gradient reductions", len(fs["fsdp4"]["steps"][1]["coll"]), len(fs["fsdp4"]["steps"][1]["coll"]) == 14)
tp = {m: r0("tp_" + m) for m in ("tp", "tp1", "tpsp")}
c("24 all-reduces of 524,288 bytes", len(tp["tp"]["steps"][0]["coll"]), len(tp["tp"]["steps"][0]["coll"]) == 24 and all(e["in"] == 524288 for e in tp["tp"]["steps"][0]["coll"]))
c("<b>16</b> with the second", len(tp["tp1"]["steps"][0]["coll"]), len(tp["tp1"]["steps"][0]["coll"]) == 16)
c("18 all-gathers of 262,144 B, 16 reduce-scatters", tp["tpsp"]["steps"][0]["comm_debug_total"], tp["tpsp"]["steps"][0]["comm_debug_total"] == {"all_gather_into_tensor": 18, "reduce_scatter_tensor": 16})
c("from 22.17 MB to 20.06 MB", (tp["tp1"]["steps"][0]["saved_activation_bytes"], tp["tpsp"]["steps"][0]["saved_activation_bytes"]), round(tp["tp1"]["steps"][0]["saved_activation_bytes"] / 1e6, 2) == 22.17 and round(tp["tpsp"]["steps"][0]["saved_activation_bytes"] / 1e6, 2) == 20.06)
c("47.41 MB", tp["tp"]["saved_activation_bytes_one_process"], round(tp["tp"]["saved_activation_bytes_one_process"] / 1e6, 2) == 47.41)
c("3.801371, 3.187931, 3.167831", [s["loss"] for s in tp["tp1"]["steps"]], [s["loss"] for s in tp["tp1"]["steps"]] == [s["ref_loss"] for s in tp["tp1"]["steps"]] == [3.801371, 3.187931, 3.167831])
c("agree to 2.1e-6", max(s["max_grad_diff"] for s in tp["tp"]["steps"]), "%.1e" % max(s["max_grad_diff"] for s in tp["tp"]["steps"]) == "2.1e-06")
c("one process to 1.7e-6", max(s["max_grad_diff"] for s in tp["tpsp"]["steps"]), "%.1e" % max(s["max_grad_diff"] for s in tp["tpsp"]["steps"]) == "1.7e-06")
ct2 = J("coll_time_w2")["ops"]
c("Broadcast, 10.7 ms against 25.7 ms for all-reduce and 26.9 ms", [ct2[k][-1]["median_s"] for k in ("broadcast", "all_reduce", "all_gather_into_tensor")],
  [round(ct2[k][-1]["median_s"] * 1e3, 1) for k in ("broadcast", "all_reduce", "all_gather_into_tensor")] == [10.7, 25.7, 26.9])
c("in 25.7 ms, about 2.6 GB/s", 67108864 / ct2["all_reduce"][-1]["median_s"], round(67108864 / ct2["all_reduce"][-1]["median_s"] / 1e9, 1) == 2.6)
pp = {k: J("pps_" + k) for k in ("ZBVZeroBubble_w2_m4", "1F1B_w2_m4")}
zb = [round(r["median"]["bubble"], 2) for r in pp["ZBVZeroBubble_w2_m4"]["ranks"]]; ob = [round(r["median"]["bubble"], 2) for r in pp["1F1B_w2_m4"]["ranks"]]
c("ZBVZeroBubble idled 0.08 and 0.07 of the step at m = 4 against 1F1B's 0.19 and 0.10", (zb, ob), zb == [0.08, 0.07] and ob == [0.19, 0.10])
dd = J("ddp_buckets")["steps"]
c("all-reduced 30.7 ms into backward", dd[0]["allreduce"], [round(a[1], 1) for a in dd[0]["allreduce"]] == [30.7] and dd[0]["allreduce"][0][0] == 12747776)
c("all-reduced at 1.0 and 17.25 ms", dd[1]["allreduce"], [round(a[1], 2) for a in dd[1]["allreduce"]] == [1.0, 17.25] and [a[0] for a in dd[1]["allreduce"]] == [1051648, 11696128])
hk = {v["name"]: v for v in D["hooks"]["2"]}
c("6,373,888 bytes per step instead of 12,747,776, gradient error 2.8e-4", hk["fp16_compress_hook"]["s"][5], hk["fp16_compress_hook"]["s"][5][2] == 6373888 and "%.1e" % hk["fp16_compress_hook"]["s"][5][1] == "2.8e-04")
c("327,344 bytes at rank 4, 39 times fewer", hk["powerSGD rank 4"]["s"][5][2], hk["powerSGD rank 4"]["s"][5][2] == 327344 and round(12747776 / 327344) == 39)
c("(pp 2 &times; dp 2 &times; tp 2), drawn to scale: [1024, 256] in the model, [512, 256] after", [[p["global"], p["local"]] for p in C3[0]["params"] if p["name"] == "blocks.0.mlp.fc.weight"][0], [[p["global"], p["local"]] for p in C3[0]["params"] if p["name"] == "blocks.0.mlp.fc.weight"][0] == [[1024, 256], [256, 256]])
c("one process on the same 16 sequences to 1.8e-7", max(r["max_grad_diff"] for r in C3), "%.1e" % max(r["max_grad_diff"] for r in C3) == "1.8e-07")
gmax = max(r["max_grad_diff_untied"] for f in os.listdir(I) if f.startswith("pps_") for r in J(f[:-5])["ranks"])
c("largest difference 1.3e-7 on the untied", gmax, "%.1e" % gmax == "1.3e-07")
tl = [r["tied_grad_diff"] for f in os.listdir(I) if f.startswith("pps_") and not ("ZBV" in f or "DualPipe" in f) for r in J(f[:-5])["ranks"] if r["tied_grad_diff"] is not None]
c("largest difference 1.6e-7 over these runs", max(tl), "%.1e" % max(tl) == "1.6e-07")
c("0.37 of the right one", pp["ZBVZeroBubble_w2_m4"]["ranks"][0]["tied_grad_ratio_to_reference"], round(pp["ZBVZeroBubble_w2_m4"]["ranks"][0]["tied_grad_ratio_to_reference"], 2) == 0.37)
c("1,051,648 and 11,696,128 bytes", fs["ddp4"]["steps"][1]["coll"], [e["in"] for e in fs["ddp4"]["steps"][1]["coll"] if e["op"] == "all_reduce"] == [1051648, 11696128])
# step lists of the 3D stages (2026-11-12): numbers written in static HTML
c("ready 12.53 ms into backward", dd[0]["ready"][3][1], round(dd[0]["ready"][3][1], 2) == 12.53)
c("tok.weight is ready at 30.64 ms", max(q[1] for q in dd[0]["ready"]), round(max(q[1] for q in dd[0]["ready"]), 2) == 30.64)
c("tok.weight is ready at 17.23 ms", max(q[1] for q in dd[1]["ready"]), round(max(q[1] for q in dd[1]["ready"]), 2) == 17.23)
c("backward() returns, 41.78 ms", dd[0]["bwd_end_ms"], round(dd[0]["bwd_end_ms"], 2) == 41.78)
c("backward() returns, 30.94 ms", dd[1]["bwd_end_ms"], round(dd[1]["bwd_end_ms"], 2) == 30.94)
c("Each block adds 3,159,040 bytes", sum(q[3] for q in dd[1]["ready"] if q[0].startswith("blocks.2.")), sum(q[3] for q in dd[1]["ready"] if q[0].startswith("blocks.2.")) == 3159040)
mm = [x for x in r0("dtensor_prop")["cases"] if x["op"] == "mm" and x["inputs"] == ["S1", "S0"]][0]
c("full-shape (4, 8) partial product", mm, [mm["out"], mm["comms"], mm["local_shape"]] == [["P(sum)"], {}, [4, 8]])
for lit, val, ok in chk:
    print(("ok  " if ok else "BAD ") + lit + "  <- " + str(val)[:80]); bad |= not ok

# (3) privacy and dashes over everything that will be committed
priv = re.compile("/Us" + "ers/|Us" + "ers-|kha" + "lid|gl" + "pat|sk-" + "ant|@gm" + "ail|Mac" + "Book|claude-" + "502")
for root, _, files in os.walk(os.path.join(H, "..")):
    if ".shots" in root: continue
    for f in files:
        p = os.path.join(root, f)
        try: t = open(p, encoding="utf-8").read()
        except Exception: continue
        if priv.search(t): print("PRIVATE string in", os.path.relpath(p, H), priv.search(t).group(0)); bad = 1
        if chr(0x2014) in t: print("EM DASH in", os.path.relpath(p, H)); bad = 1
print("FAIL" if bad else "OK"); sys.exit(bad)
