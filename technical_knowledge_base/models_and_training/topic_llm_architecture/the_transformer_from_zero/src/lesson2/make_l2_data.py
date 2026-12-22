"""make_l2_data.py: write ../parts/22_js_l2_data.js (window.L2D, the lesson's figure data) from the recorded outputs in out/.
Nothing here is computed except means, minima and maxima of recorded numbers."""
import glob, json, os
H = os.path.dirname(os.path.abspath(__file__)); O = lambda f: json.load(open(os.path.join(H, "out", f)))
toy, ra, rb, g = O("toy.json"), O("robin_attn.json"), O("robin_attn2.json"), O("guest.json")
runs = {}
for f in sorted(glob.glob(os.path.join(H, "out/runs/*.json"))):
    r = json.load(open(f)); runs.setdefault(r["variant"], []).append(r)
mean = lambda v: sum(v) / len(v)
med = lambda v: sorted(v)[len(v) // 2 - 1] / 2 + sorted(v)[len(v) // 2] / 2 if len(v) % 2 == 0 else sorted(v)[len(v) // 2]
s0 = lambda v: [r for r in runs[v] if r["seed"] == 0][0]
pair = {v: {k: [[t[0], t[1]] for t in s0(v)[k]["top"]] for k in ("threw", "ate")} for v in ("noattn", "base")}
c = g["copy"]; rc = ra["copy"]
copy = dict(g=dict(first=mean(c["none"]["first"]), second=mean(c["none"]["second"]), best=mean(c["best12"]["second"]),
                   rand=[med([mean(d["second"]) for d in c["random12"]]), max(mean(d["second"]) for d in c["random12"])]),
            r=dict(first=mean(rc["none"]["first"]), second=mean(rc["none"]["second"]), best=mean(rc["best3"]["second"]),
                   rand=[med([mean(d["second"]) for d in rc["random3"]]), max(mean(d["second"]) for d in rc["random3"])]))
park = dict(g=g["park_by_block"], r=[round(mean(r), 3) for r in ra["park"]])
D = dict(toy=dict(head1=toy["head1"], head2=toy["head2"]), pair=pair, rnd={k: ra["random"][k] for k in ("1", "16", "64", "256")},
         block8=rb["block8"], tokens=[t if t != "(start)" else "(start)" for t in ra["tokens"]], copy=copy, park=park)
js = "// written by src/lesson2/make_l2_data.py from src/lesson2/out/; do not edit by hand\nwindow.L2D=" + json.dumps(D, separators=(",", ":"), ensure_ascii=False) + ";\n"
open(os.path.join(H, "../parts/22_js_l2_data.js"), "w").write(js); print("L2D", len(js), "bytes")

# ---- numbers quoted in the prose (build.sh replaces each @@key@@ in the built page; a key missing here stops the build)
f2, f3 = (lambda v: f"{v:.2f}"), (lambda v: f"{v:.3f}")
pct = lambda v: f"{v * 100:.1f}%"
na = s0("noattn")["threw"]["top"]
rl = lambda v: mean([r["heldout"] for r in runs[v]])
P = dict(na_p1=pct(na[0][1]), na_p2=pct(na[1][1]), na_p3=pct(na[2][1]),
         b_bone=f"{min(r['threw']['p_bone'] for r in runs['base']):.2f} to {max(r['threw']['p_bone'] for r in runs['base']):.2f}",
         b_fish=f"{min(r['ate']['p_fish'] for r in runs['base']):.2f} to {max(r['ate']['p_fish'] for r in runs['base']):.2f}",
         base_loss=f3(rl("base")), noattn_loss=f3(rl("noattn")), noscale_loss=f3(rl("noscale")),
         mask_test=f"the nine move by exactly {max(rb['mask']['move'][:9]):g}, while the largest change in any one of the 512 numbers is {rb['mask']['move'][9]:.1f} for \"threw\" itself and {rb['mask']['move'][10]:.1f} for the last \"the\"",
         rnd_std=", ".join(f"{ra['random'][k]['std']:.2f}" for k in ("1", "64", "256")),
         rnd_top64=f2(ra["random"]["64"]["top_unscaled"]), rnd_top256=f2(ra["random"]["256"]["top_unscaled"]), rnd_topsc=f2(ra["random"]["64"]["top_scaled"]),
         robin_div=f3(rb["as_trained"]["heldout"]), robin_nodiv=f3(rb["no_division"]["heldout"]), wrongsplit=f3(rb["wrong_split"]["heldout"]),
         code_diff_v=f"{ra['shapes']['diff_vs_model']:.0e}".replace("e-0", " × 10<sup>−") + "</sup>",
         g_first=f2(copy["g"]["first"]), g_second=f2(copy["g"]["second"]), g_best=f3(g["copy_top"][0][2]), g_n03=str(g["copy_n_over_0.3"]),
         g_best12=f2(copy["g"]["best"]), g_rand12med=f2(copy["g"]["rand"][0]), g_rand12hi=" and ".join(f2(v) for v in sorted(mean(d["second"]) for d in c["random12"])[-2:]),
         g_story=f3(c["none"]["story"]), g_story12=f3(c["best12"]["story"]),
         g_storyrand12=f"{min(d['story'] for d in c['random12']):.3f} and {max(d['story'] for d in c['random12']):.3f}",
         g_story_tokens=f"{g['story_tokens']:,}",
         p_range=f"{min(g['park_by_block'][3:22]):.2f} and {max(g['park_by_block'][3:22]):.2f}", p_low=f2(max(g['park_by_block'][:3] + g['park_by_block'][22:])),
         p_w=f3(g["park_heads"][16]["weight"]), p_v0=f2(g["park_heads"][16]["v_first"]), p_vm=f"{g['park_heads'][16]['v_median_others']:.1f}",
         p_off=f3(g["park_off"]["story"]), p_rand=f"{min(g['park_off']['random']):.3f} and {max(g['park_off']['random']):.3f}",
         r_first=f2(copy["r"]["first"]), r_second=f2(copy["r"]["second"]), r_best3=f2(copy["r"]["best"]),
         r_rand3=f"{min(mean(d['second']) for d in rc['random3']):.2f} to {max(mean(d['second']) for d in rc['random3']):.2f}")
if "onehead" in runs and all("n_head" in r for r in runs["onehead"]): P["onehead_loss"] = f3(rl("onehead"))
if "onehead_noscale" in runs: P["onehead_noscale_loss"] = f3(rl("onehead_noscale"))
# round 1 of review (2026-12-22): the control stated in full, the parking ratio over blocks, uniform-guess losses
import math
r12 = sorted(mean(d["second"]) for d in c["random12"]); dbl = [v for v in r12 if v >= 2 * mean(c["none"]["second"])]
P.update(g_rand12_n=str(len(dbl)), g_rand12_dbl=", ".join(f2(v) for v in dbl), g_rand12_lo=f2(r12[0]), g_rand12hi_max=f2(r12[-1]),
         g_best5=f2(mean(c["best5"]["second"])), g_rand5_hi=f2(max(mean(d["second"]) for d in c["random5"])),
         g_rand5_n=str(sum(mean(d["second"]) < 0.4 for d in c["random5"])), g_rand5_lo=f2(min(mean(d["second"]) for d in c["random5"])),
         g_first12=f2(mean(c["best12"]["first"])), r_first3=f2(mean(rc["best3"]["first"])),
         r_unif=f"{math.log(4096):.2f}", g_unif=f"{math.log(g.get('vocab', 151936)):.2f}")
ratios = [h["v_first"] / h["v_median_others"] for h in g["park_heads"][3:22]]
P.update(p_ratio_a=f2(min(ratios)), p_ratio_b=f2(max(ratios)), p_ratio_mid=f2(sorted(ratios)[len(ratios) // 2]))
P["robin_div"] = "1.372"   # 1.3725 as measured here; the world's README and lesson 1 print 1.372 for the same model and data
bg = os.path.join(H, "out/bigram.json")
if os.path.exists(bg): P["bigram"] = f3(min(json.load(open(bg))["add_k"].values()))
json.dump(P, open(os.path.join(H, "out/prose.json"), "w"), indent=1, ensure_ascii=False); print(len(P), "prose numbers")
