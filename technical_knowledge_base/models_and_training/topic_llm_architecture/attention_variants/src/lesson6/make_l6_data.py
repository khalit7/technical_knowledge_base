"""make_l6_data.py: the lesson's numbers, from lesson6/out/, for the page.
Writes parts/22_js_l6_data.js (window.L6D, the figures' data) and lesson6/out/prose.json (each @@key@@ in the Reading tab).
Every number is read from a run's output file; a run not done yet shows as PENDING (the build then warns).
  python3 lesson6/make_l6_data.py   (run by build.sh)"""
import glob, json, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
J = lambda p: json.load(open(os.path.join(O, p))) if os.path.exists(os.path.join(O, p)) else None
PEND = "PENDING"
toy, code, guest, rank, mlac = J("toy.json"), J("guest_code.json"), J("guest.json"), J("lowrank.json"), J("mla_check.json")
f3, f4 = (lambda v: f"{v:.3f}"), (lambda v: f"{v:.4f}")
fint = lambda v: f"{v:,}"
P = {}

# section 1: bytes (toy.py, from the two configs)
B = toy["bytes"]
P.update(robin_kib=fint(B["robin"]["bytes"] // 1024), guest_kib=fint(B["guest"]["bytes"] // 1024), guest_mha_kib=fint(B["guest"]["mha_bytes"] // 1024),
         guest_mha_bytes=fint(B["guest"]["mha_bytes"]), guest_ctx=fint(B["guest_ctx"]), guest_ctx_mib=fint(B["guest_ctx_bytes"] // 2**20),
         guest_ctx_mha_gib=f"{B['guest_ctx_mha_bytes'] / 2**30:.2f}")
if guest:
    assert guest["config"]["max_position_embeddings"] == B["guest_ctx"], "the guest's longest text differs from toy.py's"
P["code_diff"] = f"{code['max_abs_diff']:.1e}".replace("e-0", " × 10<sup>−").replace("e-", " × 10<sup>−") + "</sup>" if code else PEND

# section 4: wren runs, three seeds each
RUNS = {}
for p in glob.glob(os.path.join(O, "runs", "*_s*.json")):
    r = json.load(open(p))
    if "steps" in r: RUNS.setdefault(r["variant"], {})[r["seed"]] = r
NAMES = [("mha", "MHA, 8 key-value heads"), ("gqa4", "GQA, 4"), ("gqa2", "GQA, 2"), ("mqa", "MQA, 1"), ("mla128", "MLA, latent 128"), ("mla64", "MLA, latent 64")]
def three(v):
    R = RUNS.get(v, {}); return [R[s] for s in (0, 1, 2) if s in R] if all(s in R for s in (0, 1, 2)) else None
rows, runs_js = [], []
for v, nm in NAMES[:4]:
    t = three(v)
    if not t: rows.append(f"<tr><td>{nm}</td><td class=\"n\" colspan=\"4\">{PEND}</td></tr>"); continue
    ls = [x["heldout"] for x in t]; m = st.mean(ls)
    rows.append(f"<tr><td>{nm}</td><td class=\"n\">{t[0]['cached_per_layer']}</td><td class=\"n\">{fint(t[0]['params'])}</td><td class=\"n\">{f3(m)}</td><td class=\"n\">{f3(min(ls))} to {f3(max(ls))}</td></tr>")
    runs_js.append(dict(name=nm.split(",")[0] + ("" if v in ("mha", "mqa") else " " + nm.split(", ")[1]), kept=t[0]["cached_per_layer"], losses=ls))
P["cost_rows"] = "\n".join(rows)
mean = lambda v: (lambda t: st.mean(x["heldout"] for x in t) if t else None)(three(v))
P["mha_loss"] = f3(mean("mha")) if mean("mha") else PEND
P["mqa_loss"] = f3(mean("mqa")) if mean("mqa") else PEND
P["mla64_loss"] = f3(mean("mla64")) if mean("mla64") else PEND
P["mla128_loss"] = f3(mean("mla128")) if mean("mla128") else PEND
P["gqa2_loss"] = f3(mean("gqa2")) if mean("gqa2") else PEND
P["gqa4_loss"] = f3(mean("gqa4")) if mean("gqa4") else PEND
spread = lambda v: (lambda t: f"{f3(min(x['heldout'] for x in t))} to {f3(max(x['heldout'] for x in t))}" if t else PEND)(three(v))
for v in ("mha", "gqa4", "gqa2", "mqa", "mla64", "mla128"): P[v + "_range"] = spread(v)
P["mlarope_loss"] = f3(RUNS["mlarope"][0]["heldout"]) if "mlarope" in RUNS else PEND
P["main_steps"] = fint(RUNS["mha"][0]["steps"])
ts = [x["train_s"] for v in RUNS for x in RUNS[v].values()]
P["wren_s"] = str(round(st.median(ts) / 5) * 5)

# uptraining
UP = {}
for p in glob.glob(os.path.join(O, "runs", "up_kv*_s*.json")):
    r = json.load(open(p)); UP.setdefault((r["kv_heads"], r["extra_steps"], r.get("lr", "lo") if r["extra_steps"] else ""), {})[r["seed"]] = r
up_js, up_steps = [], None
for kv, nm in ((8, "MHA (control)"), (2, "GQA, 2"), (1, "MQA")):
    a = UP.get((kv, 0, ""), {}); b = {k: v for (k2, n, lr), d in UP.items() if k2 == kv and n > 0 and lr == "lo" for k, v in d.items()}
    c = {k: v for (k2, n, lr), d in UP.items() if k2 == kv and n > 0 and lr == "hi" for k, v in d.items()}
    if len(a) == 3 and len(b) == 3:
        up_steps = next(iter(b.values()))["extra_steps"]
        up_js.append(dict(name=nm, before=st.mean(x["heldout_before"] for x in a.values()), after=st.mean(x["heldout"] for x in b.values()),
                          after_hi=st.mean(x["heldout"] for x in c.values()) if len(c) == 3 else None,
                          before_runs=[a[s]["heldout_before"] for s in (0, 1, 2)], after_runs=[b[s]["heldout"] for s in (0, 1, 2)],
                          after_hi_runs=[c[s]["heldout"] for s in (0, 1, 2)] if len(c) == 3 else None))
P["up_steps"] = str(up_steps) if up_steps else PEND
for u, k in zip(up_js, ("mha", "gqa", "mqa")):
    P["up_before_" + k] = f3(u["before"]); P["up_after_" + k] = f3(u["after"]); P["up_hi_" + k] = f3(u["after_hi"]) if u["after_hi"] else PEND

# section 5: low rank
rk_js = None
if rank:
    rk_js = {}
    for k in ("robin", "guest"):
        R = rank[k]; a = R["first"] if k == "robin" else R["a"]
        rk_js[k] = dict(ranks=R["ranks"], full=a["full"], loss={int(r): a[str(r)] for r in R["ranks"]})
    ro, gu = rank["robin"], rank["guest"]
    P.update(lr_robin_full=f4(ro["first"]["full"]), lr_robin_512=f4(ro["first"]["512"]), lr_robin_128=f4(ro["first"]["128"]), lr_robin_64=f4(ro["first"]["64"]),
             lr_guest_full=f4(gu["a"]["full"]), lr_guest_128=f4(gu["a"]["128"]), lr_guest_64=f4(gu["a"]["64"]), lr_guest_tokens=fint(gu["a"]["tokens"]),
             lr_robin_256=f4(ro["first"]["256"]), lr_guest_192=f4(gu["a"]["192"]), lr_robin_full2=f4(ro["second"]["full"]), lr_robin_256_2=f4(ro["second"]["256"]),
             lr_robin_128_2=f4(ro["second"]["128"]), lr_guest_full2=f4(gu["b"]["full"]), lr_guest_128_2=f4(gu["b"]["128"]), lr_guest_64_2=f4(gu["b"]["64"]))
    d = lambda part, r: f"{part[str(r)] - part['full']:.3f}"
    P.update(lr_d_robin_256=d(ro["first"], 256), lr_d_guest_128=d(gu["a"], 128), lr_d_guest_64=d(gu["a"], 64))
    rows = []
    for nm, R, parts, lab in (("robin", ro, ("first", "second"), ("first 2,048 windows", "next 2,048")), ("the guest", gu, ("a", "b"), ("24 stories", "24 other stories"))):
        for pt, lb in zip(parts, lab):
            rows.append(f"<tr><td>{nm}, {lb}</td><td class=\"n\">{f4(R[pt]['full'])}</td>" + "".join(f"<td class=\"n\">{r}: {f4(R[pt][str(r)])}</td>" for r in R["ranks"]) + "</tr>")
    P["lr_table"] = "\n".join(rows)
else:
    for k in ("lr_robin_full", "lr_robin_512", "lr_robin_128", "lr_robin_64", "lr_guest_full", "lr_guest_128", "lr_guest_64", "lr_guest_tokens", "lr_robin_256", "lr_guest_192", "lr_robin_full2", "lr_robin_256_2", "lr_robin_128_2", "lr_guest_full2", "lr_guest_128_2", "lr_guest_64_2", "lr_d_robin_256", "lr_d_guest_128", "lr_d_guest_64", "lr_table"): P[k] = PEND

# section 6: absorption check
P["absorb_diff"] = (f"{mlac['worst']:.0e}".replace("e-0", " × 10<sup>−").replace("e-", " × 10<sup>−") + "</sup>") if mlac else PEND

# section 7: the guest
ov_js = sw_js = None
if guest:
    a, b = guest["a"], guest["b"]; m_ = st.mean
    P.update(ov_same=f3(m_(a["overlap_same"])), ov_diff=f3(m_(a["overlap_diff"])), ov_same_nf=f3(m_(a["overlap_same_nofirst"])), ov_diff_nf=f3(m_(a["overlap_diff_nofirst"])),
             ov_same_b=f3(m_(b["overlap_same"])), ov_diff_b=f3(m_(b["overlap_diff"])), ov_same_nf_b=f3(m_(b["overlap_same_nofirst"])), ov_diff_nf_b=f3(m_(b["overlap_diff_nofirst"])),
             g_base=f4(a["base"]), g_tokens=f"{fint(a['tokens'])} and {fint(b['tokens'])}")
    sw = lambda d, i: m_(r[2 + i] for r in d["swap"])
    P.update(sw_mate=f4(sw(a, 0)), sw_other=f4(sw(a, 1)), sw_zero=f4(sw(a, 2)),
             sw_b=f"on the second set, groupmate {f4(sw(b, 0))}, other group {f4(sw(b, 1))}, switched off {f4(sw(b, 2))} (untouched {f4(b['base'])})")
    med = lambda d, i: st.median(r[2 + i] for r in d["swap"])
    P.update(sw_med_mate_a=f4(med(a, 0)), sw_med_zero_a=f4(med(a, 2)), sw_med_mate_b=f4(med(b, 0)), sw_med_zero_b=f4(med(b, 2)))
    h = next(r for r in a["swap"] if r[0] == 2 and r[1] == 5); P.update(sw_l3h6_zero=f"{h[4]:.2f}", sw_l3h6_mate=f"{h[2]:.4f}".replace("-", "−"))
    P["sw_ratio_a"] = f"{sw(a, 0) / sw(a, 2):.2f}"; P["sw_ratio_b"] = f"{sw(b, 0) / sw(b, 2):.2f}"
    P["sw_share_a"] = f"{round(100 * m_(r[2] < r[3] for r in a['swap']))}%"; P["sw_share_b"] = f"{round(100 * m_(r[2] < r[3] for r in b['swap']))}%"
    ov_js = dict(same=a["overlap_same_nofirst"], diff=a["overlap_diff_nofirst"])
    sw_js = dict(a=[sw(a, i) for i in range(3)], b=[sw(b, i) for i in range(3)])
else:
    for k in ("ov_same", "ov_diff", "ov_same_nf", "ov_diff_nf", "ov_same_b", "ov_diff_b", "ov_same_nf_b", "ov_diff_nf_b", "g_base", "g_tokens", "sw_mate", "sw_other", "sw_zero", "sw_b"): P[k] = PEND

# the readings: sentences that state what the numbers show, written after the runs (see README, Rebuilt as lesson 6)
READ = json.load(open(os.path.join(H, "readings.json"))) if os.path.exists(os.path.join(H, "readings.json")) else {}
for k in ("cost_read", "cost_title", "cost_recap", "up_read", "up_check", "mla64_read", "ov_read", "sw_read", "tr_recap", "sum_cost", "sum_trained", "RTIME", "up_neg", "up_hi_read"):
    P[k] = READ.get(k, PEND)
for k in list(P):
    if k not in READ: continue
for k, v in READ.items():                           # a reading may quote a number by its key: {key}
    P[k] = v.format(**{a: b for a, b in P.items()})

json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=1, ensure_ascii=False)
D = dict(toy=dict(mqa=dict(head1=toy["mqa"]["head1"], head2=toy["mqa"]["head2"])),
         sizes=[dict(name="robin", note="8 heads of 64", kept=1024, row=512), dict(name="the guest", note="2 key-value heads", kept=256, row=896),
                dict(name="guest as MHA", note="if 14 of its own", kept=1792, row=896, hyp=True)],
         guest=dict(heads=14, kv_heads=2), runs=runs_js, up=up_js, up_steps=up_steps or 0, rank=rk_js, overlap=ov_js, swap=sw_js)
open(os.path.join(H, "..", "parts", "22_js_l6_data.js"), "w").write("// written by src/lesson6/make_l6_data.py from src/lesson6/out/; do not edit\nwindow.L6D=" + json.dumps(D, separators=(",", ":")) + ";\n")
pend = [k for k, v in P.items() if PEND in str(v)]
print("prose keys", len(P), "pending", len(pend), pend[:12])
