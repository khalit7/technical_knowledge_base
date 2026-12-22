"""check_l0_data.py: the numbers lesson 0's prose prints, recomputed from out/*.json (and the older trained-without runs) and looked up
in the built Reading tab. python3 check_l0_data.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(H, f)))
r, g, p, t = J("out/robin.json"), J("out/guest.json"), J("out/pushes.json"), J("out/toy.json")
s = open(os.path.join(H, "../../index.html")).read(); s = s[s.index('id="t-read"'):s.index('id="t-adv"')]
s = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<(style|script).*?</\1>", "", s, flags=re.S))))
m, th = r["main"], r["objects"]; P = lambda x: f"{100 * x:.0f}%"; bad = 0
hide = {w: {a: c for a, _, c in top} for w, _, top in r["off"]["hide"]}; rows = r["params"]; b = p["bone"]
late = sum(x[2] for x in b["parts"] if x[1] == "attention" and x[0] > 5); R, G = r["lens_study"]["depths"], g["lens_study"]["depths"]
fr = next(f for f in g["facts"] if "France" in f["text"]); run = lambda n: J(f"../../the_transformer_from_zero/src/train/out/runs/{n}.json")["final_val"]
want = {"p bone, ball": f"probability {m['top'][0][2]:.2f}", "ball": f"with {m['top'][1][2]:.2f}", "head": f"{r['attn_last']['heads'][0]['row'][5]:.3f} on \"bone\"",
        "hide bone": f"from {m['p_target']:.2f} to {hide[' bone'][' bone']:.2f}", "ball rises": f"rises to {hide[' bone'][' ball']:.2f}", "scores": f"\"bone\" scores {r['logits_top'][0][1]:.2f} and \"ball\" {r['logits_top'][1][1]:.2f}",
        "lens 6": f"{m['lens'][6]['rank']}st after block 6", "lens 7": f"{m['lens'][7]['rank']}th after block 7", "attention": f"+{b['attention']:.2f}", "ffn": f"−{-b['feed_forward']:.2f}", "late": f"+{late:.2f}", "early": f"take {late - b['attention']:.2f} back",
        "gap": f"leaves \"bone\" {b['gap']:.2f} ahead", "robin half": P(R[4]["plain_same"]) + P(R[4]["trans_same"]) + P(R[0]["trans_same"]), "guest half": f"{100 * G[12]['plain_same']:.1f}%" + P(G[12]["trans_same"]) + P(G[0]["trans_same"]),
        "France": f"only {fr['lens'][20]['rank']}nd", "length 0": f"length {r['stream_len_last'][0]:.1f}", "att 1": f"length {r['part_len'][0][2]:.1f}", "lengths": f"now {r['stream_len_last'][1]:.1f} long", "l4": f"Length {r['stream_len_last'][4]:.1f}", "l8": f"up to {r['stream_len_last'][8]:.1f}",
        "losses": f"reached {run('tz_base'):.2f}", "no ffn": f"(2.7 million) {run('tz_noffn'):.2f}", "no att": f"{run('tz_noattn'):.2f}.", "to": f"\"to\" with {P(r['every_position'][3][1][0][1])}", "total": f"{rows['total']:,}", "ffn n": f"{rows['ffn_dense']:,}",
        "att n": f"{rows['attention']:,}", "emb": f"{rows['embedding']:,}", "toy": f"{t['p']['bone']:.3f}", "toy no ffn": f"{t['p_without_ffn']['bone']:.3f} instead", "toy score": f"{t['scores']['bone']:.2f}"}
hd, pu, pa = J("out/heads.json"), J("out/heads.json")["push"], J("out/guest_paris.json")[0]["translated"]; f2 = lambda v: f"{'−' if v < 0 else '+'}{abs(v):.2f}"
bo = {k: next(x for x in hd["heads"][k] if x["thing"] == "bone") for k in ("5.8", "8.4")}; avg = lambda k: f2(sum(v[k][1] for v in pu.values()) / 16)
want |= {"A stopped": f"rises, to {bo['5.8']['noread']:.2f}", "B stopped": f"0.45 to {bo['8.4']['noread']:.2f}", "B weight": f"(layer 8) {bo['8.4']['weight']:.3f}", "Paris translated": f"after 20 blocks says {pa['20'][0]}th", "start": f"row {f2(b['start'])}",
         "averages": f"({avg('named')} on average), with the thing hidden ({avg('hidden')}) and after \"ate the\" ({avg('ate')})", "average ordinary": f"average is {avg('ordinary')}", **{"row " + k: f2(pu["bone"][k][0]) + f2(pu["bone"][k][1]) for k in ("named", "hidden", "ordinary")}, "ate, bone": f"{f2(pu['bone']['ate'][0])} and {f2(pu['bone']['ate'][1])}", "toy split": "+2+2.79+2.407.19"}
for k, v in want.items():
    if v not in s: bad += 1; print("NOT ON THE PAGE", k, repr(v))
th = [o for _, o in th]; claims = {"16 things": len(th) == 16 and all(th), "ball first after block 6 in all": all(o["top_by_depth"][6] == " ball" for o in th), "named first in 8": sum(o["rank_by_depth"][8] == 1 for o in th) == 8,
     "second in the rest, behind ball": all(o["rank_by_depth"][8] == 1 or (o["rank_by_depth"][8] == 2 and o["top"] == " ball") for o in th), "attention for the thing, feed-forward for ball, all 16": len(p) == 16 and all(v["attention"] > 0 > v["feed_forward"] for v in p.values()),
     "threw hidden: cat": max(hide[" threw"], key=hide[" threw"].get) == " cat", "continuation": "threw the bone. The bone flew up in the air and landed on the ground" in r["continuation"]}
claims |= {"head A works through later layers": hd["headA"]["own_piece"] >= 0 and hd["headA"]["totals_silent"][0] > hd["headA"]["totals"][0], "toy gap adds up": abs(t["scores"]["bone"] - t["scores"]["dog"] - 7.19) < .006 and abs(2 + 2.79 + 2.40 - 7.19) < 1e-9, "about half is spread": .4 < (hd["spread"]["ffn_hidden_at_named_spread"] - hd["spread"]["ffn_hidden"]) / (hd["spread"]["ffn_named"] - hd["spread"]["ffn_hidden"]) < .6, "toy split adds up": abs(2 * (1 + t["average"][0] + t["ffn_adds"][0]) - t["scores"]["bone"]) < .006, "B hardly matters for six": sum(x["p"] - x["noread"] < .02 for x in hd["heads"]["8.4"]) == 6, "B's look helps bone most": min(hd["noread64"], key=lambda x: x[2])[:2] == [8, 4],
           "head A's look hurts the thing, 16 of 16": all(x["noread"] > x["p"] for x in hd["heads"]["5.8"]), "head B's look helps it, 16 of 16": all(x["noread"] < x["p"] for x in hd["heads"]["8.4"]),
           "attention for the thing when readable, for ball when hidden": all(v["named"][0] > 0 > v["hidden"][0] for v in pu.values()), "feed-forward for ball: named, hidden, ate": all(v[k][1] < 0 for v in pu.values() for k in ("named", "hidden", "ate")),
           "ordinary: 15 of 16": sum(v["ordinary"][1] < 0 for v in pu.values()) == 15, "it leads after 5 and 7": all(m["lens"][k]["top"][0][0] == " it" for k in (5, 7)), "threw hidden: bone gone too": hide[" threw"].get(" bone", 0) < .01}
for k, v in claims.items():
    if not v: bad += 1; print("FALSE", k)
print(len(want), "numbers,", len(claims), "claims, problems", bad); sys.exit(bool(bad))
