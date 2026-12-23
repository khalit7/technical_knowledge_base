"""check_l10.py: the claims the lesson makes from its runs, checked against the recorded outputs (run after build.sh).
Each line prints OK or FAIL with the numbers; exit status 1 on any FAIL. Claims are the page's, in the page's words."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
J = lambda n: json.load(open(os.path.join(O, n)))
bad = 0


def ok(c, msg):
    global bad
    print(("OK   " if c else "FAIL ") + msg); bad += 0 if c else 1


runs = {}
for f in os.listdir(os.path.join(O, "runs")):
    r = json.load(open(os.path.join(O, "runs", f))); runs.setdefault(r["name"], []).append(r["heldout"])
mean = {k: sum(v) / len(v) for k, v in runs.items()}; sp = {k: max(v) - min(v) for k, v in runs.items()}
ok(all(len(v) == 3 for v in runs.values()), f"3 seeds per design: { {k: len(v) for k, v in runs.items()} }")
# s2: both hybrids beat both pure designs, by more than every seed spread involved
for h in ("r4", "r8mid"):
    for p in ("attn", "gate"):
        ok(max(runs[h]) < min(runs[p]), f"s2 every {h} seed below every {p} seed: {max(runs[h]):.4f} < {min(runs[p]):.4f}")
ok(abs(mean["r4"] - mean["r8mid"]) < max(sp["r4"], sp["r8mid"]) + 0.001, f"s3 1 in 4 and 1 in 8 within seed spread: {mean['r4']:.4f} {mean['r8mid']:.4f}")
# s4: attention first no better than none, worse than middle and last by more than 10x their spreads
ok(abs(mean["r8first"] - mean["gate"]) < 0.003, f"s4 attention first ~ all fixed-size: {mean['r8first']:.4f} {mean['gate']:.4f}")
ok(min(runs["r8first"]) > max(runs["r8mid"] + runs["r8last"]), f"s4 attention first worse than middle and last in every seed: {min(runs['r8first']):.4f} > {max(runs['r8mid'] + runs['r8last']):.4f}")
ok(abs(mean["r8last"] - mean["r8mid"]) <= max(sp["r8mid"], sp["r8last"]), f"s4 middle = last within spread: {mean['r8mid']:.4f} {mean['r8last']:.4f}")
w = J("wren_probe10.json")["runs"]
nb = lambda k, d: [ [n for n in w[f"{k}_s{s}"]["names"] if n["d"] == d][0]["benefit"] for s in range(3)]
ok(min(nb("r4", 192)) > max(nb("gate", 192)), f"s2 names at 192: every r4 seed above every fixed-size seed {nb('r4', 192)} {nb('gate', 192)}")
ok(sum(nb("r4", 192)) >= sum(nb("attn", 192)), f"s2 names at 192: r4 at least all attention (means) {nb('r4', 192)} {nb('attn', 192)}")
ok(sum(nb("gate", 16)) / 3 - sum(nb("gate", 192)) / 3 > 1.0, f"s2 fixed-size falls with distance {nb('gate', 16)} -> {nb('gate', 192)}")
sv = lambda k: [w[f"{k}_s{s}"]["split"] for s in range(3)]
ok(max(x["seen"] for x in sv("attn")) < min(x["seen"] for x in sv("gate")), "s2 repeats: attention better than fixed-size in every seed")
ok(max(x["new"] for x in sv("gate")) < min(x["new"] for x in sv("attn")), "s2 new tokens: fixed-size better than attention in every seed")
ok(max(x["seen"] for x in sv("r4")) < min(x["seen"] for x in sv("attn")) and max(x["new"] for x in sv("r4")) < min(x["new"] for x in sv("gate")), "s2 1 in 4 best on both, every seed")
# s6: switching off the best heads against random ones; removal of the attention layer against a middle fixed-size layer
for s in range(3):
    r = w[f"r4_s{s}"]; best = r["headoff"]["best"]["benefit128"]; rnd = [x["benefit128"] for x in r["headoff"]["random"]]
    ok(best < min(rnd), f"s6 seed {s}: best 4 heads off {best:.2f} below every random draw (min {min(rnd):.2f})")
    r = w[f"r8mid_s{s}"]; att = [x for x in r["remove"] if x["kind"] == "a"][0]; mid = [x for x in r["remove"] if x["block"] in (2, 3, 5, 6)]
    ok(att["benefit128"] < 0.1 * min(x["benefit128"] for x in mid), f"s6 seed {s}: removing attention {att['benefit128']:.2f} vs middle fixed-size min {min(x['benefit128'] for x in mid):.2f}")
    ok(min(x["loss500"] for x in mid) <= att["loss500"] <= max(x["loss500"] for x in mid), f"s6 seed {s}: attention removal loss {att['loss500']} inside the middle fixed-size range")
ft = max(max(v["score"]) for s in range(3) for v in w[f"r8first_s{s}"]["name_heads"].values())
ok(ft < 0.3, f"s4 attention at block 1 copy scores at most {ft}")
g = J("granite_probe.json")
ok(min(c["acc"] for c in g["copy"]) > 0.9, f"s6 Granite copies > 90% at every length: {[c['acc'] for c in g['copy']]}")
rm = {r["block"] + 1: r for r in g["remove"]}
ok(rm[13]["acc"] < 0.75 and rm[27]["acc"] < 0.75, f"s6 Granite: removing Mamba-2 blocks 13 and 27 hurts copying: {rm[13]['acc']} {rm[27]['acc']}")
# no placeholder left, no number on the page without a source: the build fails on an unfilled @@key@@; check the built page too
page = open(os.path.join(H, "../../index.html")).read()
ok("@@" not in page, "no unfilled number on the page")
c = J("cache_math.json")["guest"]["rows"]
ok(c[0]["cache_mib_32768"] == 384 and c[1]["cache_mib_32768"] == 96 and c[2]["cache_mib_32768"] == 48, "s1 cache sums 384 / 96 / 48 MiB")
G = J("cache_math.json")["guest"]
ok(G["fixed_bytes_per_layer"] == 16640 and c[1]["equal_at_tokens"] == 98 and c[2]["equal_at_tokens"] == 228 and c[1]["fixed_mib"] == 0.29 and c[2]["fixed_mib"] == 0.33,
   "s1 fixed memory as lesson 9 (2 S and z per layer): 16,640 B, 0.29 / 0.33 MiB, equal at 98 / 228 tokens")
# round 1 (2026-12-23)
ok(min(nb("r4", 16)) > max(nb("attn", 16) + nb("gate", 16)), f"s2 names at 16: every r4 seed above every pure seed {nb('r4', 16)}")
for h in ("r4", "r8mid"):
    ok(max(x["seen"] for x in sv(h)) < min(x["seen"] for x in sv("attn")) and max(x["new"] for x in sv(h)) < min(x["new"] for x in sv("gate")), f"s2 {h} best on repeats and new, every seed")
ok(min(nb("r8first", 128)) > max(nb("gate", 128)) and max(nb("r8first", 128)) < min(nb("r8mid", 128)), "s4 names at 128: attention first between none and middle, ranges apart")
ok(min(nb("r8first", 192)) > max(nb("gate", 192)), "s4 names at 192: attention first above none, ranges apart")
ok(max(x["seen"] for x in sv("r8first")) < min(x["seen"] for x in sv("gate")), "s4 repeats: attention first just below all fixed-size in every seed")
for s_ in range(3):
    r = w[f"r4_s{s_}"]["headoff"]; ok(r["best"]["loss500"] > max(x["loss500"] for x in r["random"]), f"s6 seed {s_}: best 4 off raise loss more than any random 4")
    r = w[f"r8last_s{s_}"]["remove"]; a = [x for x in r if x["kind"] == "a"][0]["loss500"]; f = max(x["loss500"] for x in r if x["kind"] != "a" and x["block"] >= 2)
    ok(a > f, f"s6 seed {s_}: attention-last removal {a} above every fixed block from 3 ({f})")
for k, v in g["headoff"].items():
    wi = [r["acc"] for r in v["random"] if [10, 4] in r["heads"]]; wo = [r["acc"] for r in v["random"] if [10, 4] not in r["heads"]]
    ok(wi and max(wi) < min(wo) and min(wo) >= 0.925, f"s6 Granite {k} off: sets with block 11 head 4 {wi} below every set without (min {min(wo)})")
ok(g["heads"]["10"]["score"][4] < 0.01, "s6 Granite block 11 head 4 copy score ~0")
ok(g["headoff"]["4"]["best"]["story_loss"] > max(r["story_loss"] for r in g["headoff"]["4"]["random"]), "s6 Granite best 4 off: story loss above every random 4")
ok(rm[10]["acc"] > 0.9 and rm[17]["acc"] > 0.95, f"s6 Granite: blocks 10 and 17 below attention barely matter: {rm[10]['acc']} {rm[17]['acc']}")
cf = json.load(open(os.path.join(H, "../inputs/configs.json")))
sh = [v["n_attn"] / v["n"] for v in cf.values()]
ok(max(sh) < 0.27 and min(sh) == 0.1, f"s3 released share of attention layers {min(sh):.3f} to {max(sh):.3f}: about one in four to one in ten")
# round 2
for s_ in (1, 2):
    r = w[f"r4_s{s_}"]["remove"]; a = [x["loss500"] for x in r if x["kind"] == "a" and x["block"] == 7][0]; f = max(x["loss500"] for x in r if x["kind"] != "a" and x["block"] >= 2)
    ok(a > f, f"s6 one-in-four seed {s_}: removing attention block 8 ({a:.3f}) above every fixed block from 3 ({f:.3f})")
r = w["r4_s0"]["remove"]; ok([x["loss500"] for x in r if x["kind"] == "a" and x["block"] == 7][0] < max(x["loss500"] for x in r if x["kind"] != "a" and x["block"] >= 2), "s6 one-in-four seed 0: not above (so 'two seeds of 3')")
ok(max(rm[b]["story_loss"] for b in (11, 14, 18, 28)) < sorted(v["story_loss"] for k, v in rm.items() if k not in (11, 14, 18, 28))[-5], "s6 Granite: attention removal costs less than many Mamba-2 blocks (below the 5th costliest)")
# round 3
for s_ in range(3):
    r = w[f"r4_s{s_}"]["remove"]; a4 = [x["loss500"] for x in r if x["block"] == 3][0]
    ok(a4 < min(x["loss500"] for x in r if x["block"] != 3), f"s6 one-in-four seed {s_}: attention block 4 the cheapest block to remove ({a4:.3f})")
    r = w[f"r8last_s{s_}"]["remove"]; a = [x["loss500"] for x in r if x["kind"] == "a"][0]
    ok(a > max(x["loss500"] for x in r if x["kind"] != "a" and x["block"] >= 2), f"s6 attention-last seed {s_}: attention removal above every fixed-size removal from block 3")
up = [(s_, x["block"]) for s_ in range(3) for x in w[f"r8mid_s{s_}"]["remove"] if x["kind"] != "a" and x["block"] >= 2
      and x["benefit128"] > [n["benefit"] for n in w[f"r8mid_s{s_}"]["names"] if n["d"] == 128][0]]
ok(len(up) > 0, f"s6 removing a fixed-size layer sometimes raises the name benefit in the same seed: {up}")
att_sl = max(rm[b]["story_loss"] for b in (11, 14, 18, 28)); ma = [v["story_loss"] for k, v in rm.items() if k not in (11, 14, 18, 28)]
ok(sum(1 for v in ma if v > att_sl) == 12 and len(ma) == 28, "s6 Granite: 12 of 28 Mamba-2 removals cost more than any attention removal")
# round 4
import statistics
med = statistics.median(ma)
ok(abs(att_sl - med) < 0.01 and att_sl > med, f"s6 Granite: costliest attention removal {att_sl:.3f} about the Mamba-2 median {med:.3f} (just above)")
# round 5
for nm in ("r8mid", "r8last", "r4"):
    for s_ in range(3):
        r = w[f"{nm}_s{s_}"]["remove"]; b1 = [x["loss500"] for x in r if x["block"] == 0][0]; b2 = [x["loss500"] for x in r if x["block"] == 1][0]
        ok(b2 > max(x["loss500"] for x in r if x["block"] >= 2 and x["kind"] != "a"), f"s6 {nm} seed {s_}: block 2 above every later fixed-size layer")
        ok(b1 == max(x["loss500"] for x in r), f"s6 {nm} seed {s_}: block 1 the costliest")
r = w["r8last_s2"]["remove"]; ok([x["loss500"] for x in r if x["block"] == 1][0] > [x["loss500"] for x in r if x["kind"] == "a"][0], "s6 attention-last seed 2: block 2 costs more than attention (1.883 > 1.860)")
sys.exit(1 if bad else 0)
