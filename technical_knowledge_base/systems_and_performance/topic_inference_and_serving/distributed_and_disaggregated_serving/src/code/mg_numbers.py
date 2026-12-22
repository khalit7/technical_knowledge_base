"""mg_numbers.py: every number lesson 11's Reading tab prints, from this page's runs (src/runs/mg_*.json, made by mg_run.py and
mg_link.py) and the course world's numbers.json. Writes out/l11.json ({"fill": {key: text as printed}}) and
parts/28_js_l11_data.js (window.L11, for the figures). build.sh replaces each @@key@@ in the page with fill[key]; an unknown key
or a failed assert (a claim the text makes) stops the build. Sums are done with the rounded numbers the page prints.
usage: python3 src/code/mg_numbers.py
"""
import json, os, statistics, sys
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); RUNS = os.environ.get("MG_RUNS", os.path.join(SRC, "runs"))
W = {k: v["value"] for k, v in json.load(open(os.path.join(SRC, "..", "..", "src", "world", "numbers.json"))).items() if isinstance(v, dict) and "value" in v}


def f(v, d=0):                                     # half-up, thousands separated
    return f"{Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP):,.{max(d, 0)}f}"


R = lambda v, d: float(f(v, d).replace(",", ""))   # the number as printed
load = lambda n: json.load(open(os.path.join(RUNS, f"mg_{n}.json")))
med = statistics.median
fill, data = {}, {}


def lv(run, c, k, stat=None):                      # median over the 3 repeats, and all three
    v = [r["summary"][k] if stat is None else r["summary"][k][stat] for r in run[f"c{c}"]["repeats"]]
    return med(v), v


tok = lambda run, c: lv(run, c, "out_tok_s")[0]
tpt = lambda run, c: lv(run, c, "tpot_ms", "median")[0]
ttf = lambda run, c: lv(run, c, "ttft_ms", "median")[0]
pro = lambda run, n: med(r["summary"]["ttft_ms"]["median"] for r in run[f"prompt{n}"]["repeats"])
L = load("link"); one, tp2, rep2, sock, pp2 = (load(n) for n in ("one", "tp2", "rep2", "tp2sock", "pp2"))
b14pp, b14fp, b14tpp = load("b14pp2"), load("b14fp8"), load("b14tp2")
PD, PDS = load("pd"), load("pdsweep")
for run in (one, tp2, rep2, sock, pp2, b14pp, b14fp, b14tpp, PDS):
    for k, x in run.items():
        if isinstance(x, dict) and "repeats" in x:
            assert len(x["repeats"]) == 3 and all(not r["summary"]["errors"] for r in x["repeats"]), k

# ---- the two models
BW, READ7, READ14 = 1684, 14.14, W["model.14B.multiplied_gb"]
floor7, floor14 = READ7 / BW * 1e3, READ14 / BW * 1e3
HID7, HID14 = 3584, 5120
fill |= {"bw": f(BW), "floor7": f(floor7, 2), "hid7": f(HID7), "hid7b": f(2 * HID7), "tok7mb": f(57 * 2 * HID7 / 1e6, 2), "ar2048": f(2048 * 2 * HID7 / 1e6, 1)}

# ---- section 2's small matrices
x = [1, 2]; A = [[2, 0, 1, 1], [1, 1, 0, 2]]; B = [[1, 0], [2, 1], [0, 1], [1, 1]]
mm = lambda v, M: [sum(v[i] * M[i][j] for i in range(len(v))) for j in range(len(M[0]))]
A0, A1, B0, B1 = [r[:2] for r in A], [r[2:] for r in A], B[:2], B[2:]
h, h0, h1 = mm(x, A), mm(x, A0), mm(x, A1); p0, p1 = mm(h0, B0), mm(h1, B1)
assert h == h0 + h1 == [4, 2, 1, 5] and (p0, p1) == ([8, 2], [5, 6]) and [a + b for a, b in zip(p0, p1)] == mm(h, B) == [13, 8]
data["hand"] = {"x": [x], "A": A, "B": B, "h": [h], "out": [mm(h, B)], "A0": A0, "A1": A1, "B0": B0, "B1": B1, "h0": [h0], "h1": [h1], "p0": [p0], "p1": [p1]}

# ---- section 1
o1, t1, r1 = tpt(one, 1), tpt(tp2, 1), tpt(rep2, 2)
fill |= {"one1": f(o1, 2), "tp1": f(t1, 2), "tp_x1": f(R(o1, 2) / R(t1, 2), 2), "rep256": f(tok(rep2, 256)), "one256": f(tok(one, 256)), "tp256": f(tok(tp2, 256))}
fill["puz_rows"] = "\n".join(f'<tr><td>{n}</td><td class="n">{a}</td><td class="n">{b}</td></tr>' for n, a, b in (
    ("one card", f(o1, 2), f(tok(one, 256))), ("two cards, a copy on each", f(o1, 2), f(tok(rep2, 256))), ("two cards, one copy cut in half", f(t1, 2), f(tok(tp2, 256)))))
cell = lambda run, c: f'<td class="n">{f(tok(run, c))}; {f(tpt(run, c), 1)}</td>'
fill["cur_rows"] = "\n".join(f'<tr><td class="n">{c}</td>{cell(one, c)}' + (cell(rep2, c) if c > 1 else f'<td class="n">{f(tok(one, 1))}; {f(o1, 1)}</td>') + cell(tp2, c) + "</tr>" for c in (1, 16, 64, 256))
assert abs(r1 / o1 - 1) < .02, (r1, o1)            # one user a card: the same token time as one card alone
assert abs(tok(tp2, 256) / tok(one, 256) - 1) < .03 and 1.8 < tok(rep2, 256) / tok(one, 256) < 2.0
assert tok(tp2, 16) > tok(rep2, 16) > tok(one, 16) and tpt(tp2, 16) < tpt(rep2, 16) and tok(tp2, 64) / tok(one, 64) < 1.05
assert 1.8 < tok(rep2, 256) / tok(one, 256) < 2
data["puz"] = [{"t": "One user: ms per token", "d": 1, "rows": [{"k": "one", "n": "one card", "v": o1}, {"k": "rep2", "n": "two copies", "v": o1}, {"k": "tp2", "n": "cut in half", "v": t1}]},
               {"t": "256 users: tokens a second", "d": 0, "rows": [{"k": "one", "n": "one card", "v": tok(one, 256)}, {"k": "rep2", "n": "two copies", "v": tok(rep2, 256)}, {"k": "tp2", "n": "cut in half", "v": tok(tp2, 256)}]}]
pts = lambda run, cs: [[c, tpt(run, c), tok(run, c)] for c in cs]
data["cur"] = [{"k": "one", "n": "one card", "p": pts(one, (1, 16, 64, 256)), "lab": [16, 64], "dy": 16}, {"k": "rep2", "n": "two replicas", "p": pts(rep2, (2, 16, 64, 256, 512)), "lab": [2, 16, 64, 256, 512], "dy": -9},
               {"k": "tp2", "n": "one split model", "p": pts(tp2, (1, 16, 64, 256)), "lab": [1, 16, 64, 256], "dy": -9}]
data["curmax"] = 9500

# ---- section 3
ar = {int(k[3:]): v for k, v in L["allreduce_shm"].items() if k.startswith("7B_")}
so = {int(k[3:]): v for k, v in L["allreduce_socket"].items() if k.startswith("7B_")}
assert L["p2p"] is False and ar[2048]["bytes"] == 57 // 57 * 2048 * 2 * HID7
cols = (1, 16, 64, 256, 1024, 2048)
sz = lambda b: f"{f(b / 1e3)} KB" if b < 1e6 else f"{f(b / 1e6, 1)} MB"
fill |= {"ar_h": "".join(f'<th class="n">{f(n)}</th>' for n in cols), "ar_b": "".join(f'<td class="n">{sz(ar[n]["bytes"])}</td>' for n in cols), "ar_t": "".join(f'<td class="n">{f(ar[n]["us"], 1 if ar[n]["us"] < 100 else 0)}</td>' for n in cols),
         "ar1": f(ar[1]["us"], 1), "ar2048t": f(ar[2048]["us"]), "ar2048ms": f(ar[2048]["us"] / 1e3, 1), "ar_gbs": f(ar[2048]["bytes"] / ar[2048]["us"] / 1e3, 0), "nvl_x": f(450 / R(ar[2048]["bytes"] / ar[2048]["us"] / 1e3, 0))}
rest = R(o1, 2) - R(floor7, 2); cr1 = R(57 * R(ar[1]["us"], 1) / 1e3, 2); half = R(floor7, 2) / 2
fill |= {"rest7": f(rest, 2), "half7": f(half, 2), "cr1": f(cr1, 2), "pred1": f(half + rest + cr1, 2)}
P1, PT, PS = pro(one, 2048), pro(tp2, 2048), pro(sock, 2048)
lo, hi = R(so[1]["min"], 1), R(so[1]["max"], 1)
tl = R(t1, 2) - R(o1, 2) / 2
fill |= {"sock_lo": f(lo, 1), "sock_hi": f(hi, 1), "sock_addlo": f(57 * (lo - R(ar[1]["us"], 1)) / 1e3, 2), "sock_addhi": f(57 * (hi - R(ar[1]["us"], 1)) / 1e3, 2),
         "tw_half": f(round(R(o1, 2) / 2, 4), 2), "tw_lost": f(round(tl, 4), 2), "tw_rest": f(round(rest / 2, 4), 2), "tw_un": f(round(tl, 4) - round(rest / 2, 4) - cr1, 2)}
assert float(fill["sock_addlo"]) < tpt(sock, 1) - t1 < float(fill["sock_addhi"])
assert abs(sum(float(fill[k]) for k in ("tw_rest", "cr1", "tw_un")) - float(fill["tw_lost"])) < .001
cr2 = R(57 * R(ar[2048]["us"], 0) / 1e3, 0)
fill |= {"p2048_one": f(P1), "p2048_half": f(R(P1, 0) / 2, 1), "cr2048": f(cr2), "p2048_pred": f(R(P1, 0) / 2 + cr2, 0), "p2048_tp": f(PT), "chk80": f(161 * R(ar[1]["us"], 1) / 1e3, 1)}
assert abs((R(P1, 0) / 2 + cr2) / PT - 1) < .06 and abs((half + rest + cr1) / t1 - 1) < .06, "the two hand predictions"
s1 = tpt(sock, 1)
fill |= {"sock2048": f(so[2048]["us"]), "sock_padd": f(57 * (R(so[2048]["us"], 0) - R(ar[2048]["us"], 0)) / 1e3), "ps2048": f(PS), "sock_pgot": f(R(PS, 0) - R(PT, 0)),
         "sock1": f(so[1]["us"], 1), "sock_add": f(57 * (R(so[1]["us"], 1) - R(ar[1]["us"], 1)) / 1e3, 2), "tps1": f(s1, 2), "sock_got": f(R(s1, 2) - R(t1, 2), 2), "sock64": f(tok(sock, 64)), "tp64": f(tok(tp2, 64))}
assert abs(57 * (so[1]["us"] - ar[1]["us"]) / 1e3 / (s1 - t1) - 1) < .15 and 1 < (PS - PT) / (57 * (so[2048]["us"] - ar[2048]["us"]) / 1e3) < 1.4 and PS > P1
data["cross"] = [{"t": "One token for one user", "d": 1, "rows": [{"n": "one card", "s": [["half", floor7], ["other", o1 - floor7]]}, {"n": "two, predicted", "s": [["half", half], ["other", rest], ["cross", cr1]]}, {"n": "two, measured", "s": [["meas", t1]]}]},
                 {"t": "A prompt of 2,048 tokens", "d": 0, "rows": [{"n": "one card", "s": [["half", R(P1, 0)]]}, {"n": "two, predicted", "s": [["half", R(P1, 0) / 2], ["cross", cr2]]}, {"n": "two, measured", "s": [["meas", PT]]}]}]

# ---- section 4
lg = lambda run: (run["server"] if isinstance(run["server"], dict) else run["server"][0])["from_log"]
CARD, CAP = 31.36, 28.22                           # GiB, vLLM's log: "Desired GPU memory utilization is (0.9, 28.22 GiB)", (1.0, 31.36 GiB)
kv = {"7one": lg(one)["kv_tokens"], "7tp": lg(tp2)["kv_tokens"], "7rep": sum(x["from_log"]["kv_tokens"] for x in rep2["server"]), "14tp": lg(b14tpp)["kv_tokens"], "14pp": lg(b14pp)["kv_tokens"], "14fp": lg(b14fp)["kv_tokens"]}
wg = {"7one": lg(one)["weights_gib"], "7tp": lg(tp2)["weights_gib"], "14one": W["big14.one_gpu.default_context.weights_gib"], "14tp": lg(b14tpp)["weights_gib"], "14fp": lg(b14fp)["weights_gib"]}
assert kv["7rep"] == 2 * kv["7one"]
fill |= {"w14gib": f(wg["14one"], 1), "cardgib": f(CARD, 1), "capgib": f(CAP, 1), "w14half": f(wg["14tp"], 1), "kv14": f(kv["14tp"]), "conv14": f(kv["14tp"] // 768 // 10 * 10), "kv_x": f(kv["7tp"] / kv["7one"], 1), "w14fp8": f(wg["14fp"], 1), "kv14fp8": f(kv["14fp"]),
         "kv7": f(kv["7one"]), "kv7r": f(kv["7rep"]), "kv7t": f(kv["7tp"])}
row = lambda n, w, k: f'<tr><td>{n}</td><td class="n">{w}</td><td class="n">{k}</td></tr>'
fill["fit_rows"] = "\n".join([row("The 7B, one card", f(wg["7one"], 1) + " GiB", f(kv["7one"]) + " tokens"),
                              row("The 7B, two replicas", f(wg["7one"], 1) + " GiB", f(kv["7rep"]) + " tokens"), row("The 7B, cut over two cards", f(wg["7tp"], 1) + " GiB", f(kv["7tp"]) + " tokens")])
gib = lambda t, b: t * b / 2 ** 30
data["room"] = [{"t": "The 14B (192 KiB of cache a token)", "rows": [{"n": "one card", "w": wg["14one"], "kv": 0}, {"n": "cut: each card", "w": wg["14tp"], "kv": gib(kv["14tp"], 196608 / 2)}, {"n": "fp8, one card", "w": wg["14fp"], "kv": gib(kv["14fp"], 196608)}]},
                {"t": "The 7B (56 KiB of cache a token)", "rows": [{"n": "one card", "w": wg["7one"], "kv": gib(kv["7one"], 57344)}, {"n": "cut: each card", "w": wg["7tp"], "kv": gib(kv["7tp"], 57344 / 2)}]}]
data["roomcap"], data["roommax"] = CAP, CARD
# the memory sums of the 14B in bf16, two decimals so that they close as printed. From the logs: one card, "Available KV cache memory: -1.07 GiB";
# the whole card, 0.74 GiB, "estimated maximum model length is 4032"; two cards, CUDA graphs 1.73 GiB and 0.90 GiB kept for activations on each
G2 = lambda v: f(round(v, 4), 2)
c2 = R(gib(kv["14tp"], 196608 / 2), 2); wo, wt = wg["14one"], wg["14tp"]
runs3 = [round(CAP - wo + 1.07, 2), round(CARD - wo - .74, 2), round(CAP - wt - c2, 2)]
assert runs3 == [1.73, 3.06, 2.94] and 48 * 2 * 8 * 128 * 2 == 196608 and abs(c2 * 2 * 2 ** 30 / 196608 / kv["14tp"] - 1) < .001, runs3
mrow = lambda n, v, b=0: "<tr><td>" + (f"<b>{n}</b>" if b else n) + "</td>" + "".join(f'<td class="n">{x}</td>' for x in v) + "</tr>"
fill["mem_rows"] = "\n".join([mrow("vLLM may use", [G2(CAP), G2(CAP)]), mrow("&minus; weights", [G2(wo), G2(wt)]), mrow("&minus; running the model and reserves", [G2(runs3[0]), G2(runs3[2])]),
                              mrow("= left for the cache", ["&minus;1.07", G2(c2)], 1), mrow("Tokens of cache, all cards", ["none", f(kv["14tp"])])])
fill |= {"run_graph": "1.73", "run_act": "0.90", "run_small": f(runs3[2] - 1.73 - .90, 2)}
T14 = lambda c, k, s=None: W[f"big14.tp2.c{c}.{k}" + (f".{s}" if s else "")]
c14 = lambda c: f'<td class="n">{f(T14(c, "out_tok_s"))}; {f(T14(c, "tpot_ms", "median"), 1)}</td>'
LV = (1, 16, 64, 256)
fill["c14_rows"] = "\n".join(f'<tr><td class="n">{c}</td>{cell(b14fp, c)}{c14(c)}</tr>' for c in LV)
fill["pp_rows"] = "\n".join(f'<tr><td class="n">{c}</td>{c14(c)}{cell(b14pp, c)}</tr>' for c in LV)
P14 = lambda run: pts(run, LV)
data["c14"] = [{"k": "b14tp2", "n": "bf16, tensor parallelism", "p": [[c, T14(c, "tpot_ms", "median"), T14(c, "out_tok_s")] for c in LV], "lab": [1, 64, 256], "dy": 17}, {"k": "b14pp2", "n": "bf16, pipeline", "p": P14(b14pp), "lab": [1, 64, 256], "dy": -9}, {"k": "b14fp8", "n": "fp8, one card", "p": P14(b14fp), "lab": [64, 256], "dy": -9}]
data["c14max"] = 1.12 * max(p[2] for s_ in data["c14"] for p in s_["p"])

# ---- section 5
fill |= {"hid14": f(HID14), "hid14b": f(2 * HID14 / 1e3, 1), "tp14_1": f(97 * 2 * HID14 / 1e6, 2), "tp14_2048": f(97 * 2048 * 2 * HID14 / 1e9, 2), "pp14_1": f(2 * HID14 / 1e6, 2), "pp14_2048": f(2048 * 2 * HID14 / 1e9, 2),
         "pp7_1": f(tpt(pp2, 1), 2), "pp7_256": f(tok(pp2, 256))}

# ---- section 7
DOC = 12040; mb = DOC * 57344 / 1e6
cp = L["copies"]["doc_12040_card_to_card"]; assert cp["bytes"] == DOC * 57344
fill |= {"doc_tok": f(DOC), "doc_mb": f(mb), "copy_gbs": f(cp["gb_s"], 1), "copy_ms": f(cp["ms"], 1), "nic_ms": f(mb / 50, 1), "nvl_ms": f(mb / 450, 1), "kv14_gb": f(DOC * 196608 / 1e9, 2), "kv14_ms": f(R(DOC * 196608 / 1e9, 2) * 1e3 / 50)}
rp = {m: PD[m]["repeats"] for m in ("rep2", "pd")}
g = lambda m, a, k, s_: [r[a]["summary"][k][s_] for r in rp[m]]
three = lambda v: ", ".join(f(x) for x in v[:2]) + " and " + f(v[2])
pre = med(r["docs"]["prefill_ms"]["median"] for r in rp["pd"]); dp = med(g("pd", "docs", "ttft_ms", "median"))
hand = med(r["docs"]["summary"]["ttft_ms"]["median"] - r["docs"]["prefill_ms"]["median"] for r in rp["pd"])
fill |= {"pd_max_r": three(g("rep2", "chat", "itl_ms", "max")), "pd_max_p": three(g("pd", "chat", "itl_ms", "max")), "pd_med_r": f(med(g("rep2", "chat", "itl_ms", "median")), 1), "pd_med_p": f(med(g("pd", "chat", "itl_ms", "median")), 1),
         "pd_ttft_r": f(med(g("rep2", "chat", "ttft_ms", "median"))), "pd_ttft_p": f(med(g("pd", "chat", "ttft_ms", "median"))), "pd_doc_r": f(med(g("rep2", "docs", "ttft_ms", "median"))), "pd_doc_p": f(dp), "pd_pre": f(pre), "pd_hand": f(hand, 0), "pd_handx": f(hand / cp["ms"]),
         "pd_first": f(max(g("pd", "chat", "itl_ms", "max"))), "pd_post0": f(1e3 * rp["pd"][0]["nixl"]["nixl_post_time_seconds"]["sum"]), "pd_post1": f(1e3 * max(r["nixl"]["nixl_post_time_seconds"]["sum"] for r in rp["pd"][1:])), "pd_rate": f(1e3 / pre, 1)}
sw = PDS["c1"]["repeats"]; xg = sum(r["nixl"]["nixl_bytes_transferred"]["sum"] for r in sw) / sum(r["nixl"]["nixl_xfer_time_seconds"]["sum"] for r in sw) / 1e9
xms = mb / R(xg, 1)                                # ms; the decode server's own log gives a P90 of 144.5 and 142.7 ms with the documents in it
assert 140 < xms < 147 and xms < hand
cp_ = [r["chat"]["prefill_ms"]["median"] for r in rp["pd"]]; cr_ = [r["chat"]["summary"]["ttft_ms"]["median"] - a for r, a in zip(rp["pd"], cp_)]
fill |= {"pd_xfer": f(xms), "pd_xgbs": f(xg, 1), "pd_cread": f(med(cp_), -1), "pd_crest": f(med(cr_), -1)}
assert all(x < 20 for x in g("pd", "chat", "itl_ms", "max")[1:]) and g("pd", "chat", "itl_ms", "max")[0] > 100
data["gaps"] = {"t0": 4700, "t1": 9900}
for m in ("rep2", "pd"):
    r0 = rp[m][0]; us = []
    rq = r0["chat"]["requests"]
    assert os.environ.get("MG_DEV") or len(rq) == 16 and max(q["chunks_ms"][0] for q in rq) < 2000   # the 16 chats of the first wave
    for q in rq:
        t = q["chunks_ms"]; us.append({"a": t[0], "b": t[-1], "g": [[a, b] for a, b in zip(t, t[1:]) if b - a > 40]})
    data["gaps"][m] = {"docs": [[q["sent_ms"], q["chunks_ms"][0]] for q in r0["docs"]["requests"]], "users": us}
ps = [b - a for u in data["gaps"]["rep2"]["users"] for a, b in u["g"]]
fill |= {"pd_p_lo": f(min(ps)), "pd_p_hi": f(max(ps))}
prow = lambda c, n, run, first: f'<tr>{first}<td>{n}</td><td class="n">{f(tok(run, c))}</td><td class="n">{f(tpt(run, c), 1)}</td><td class="n">{f(ttf(run, c) / 1e3, 1)}</td></tr>'
fill["pds_rows"] = "\n".join(prow(c, "two copies", rep2, f'<td class="n" rowspan="2">{c}</td>') + prow(c, "one reads, one writes", PDS, "") for c in (64, 256))
e2e = lambda run, c: med(r["summary"]["e2e_ms"]["median"] for r in run[f"c{c}"]["repeats"]) / 1e3
fill |= {"pds_e_p": f(e2e(PDS, 256), 1), "pds_e_r": f(e2e(rep2, 256), 1)}
assert abs(e2e(PDS, 256) / e2e(rep2, 256) - 1) < .08 and abs(tok(PDS, 256) / tok(rep2, 256) - 1) < .1 and abs(tok(PDS, 64) / tok(rep2, 64) - 1) < .1
within = max(abs(tok(PDS, c) / tok(rep2, c) - 1) for c in (64, 256)); fill["pds_within"] = f(100 * within + .5)
assert 100 * within < float(fill["pds_within"]); fill |= {"pds_u64": f(100 * (tok(PDS, 64) / tok(rep2, 64) - 1)), "pds_d256": f(100 * (1 - tok(PDS, 256) / tok(rep2, 256)))}
Q8 = json.load(open(os.path.join(SRC, "..", "..", "quantization_for_serving", "src", "runs", "q8_fp8.json")))["sweep"]   # lesson 8, 3 runs a level
FP1, FP256 = (med(r["summary"]["tpot_ms"]["median"] for r in Q8[c]["repeats"]) for c in ("1", "256")); assert len(Q8["256"]["repeats"]) == 3
fill |= {"fp8_1": f(FP1, 2), "fp8_256": f(FP256, 1)}
assert f(FP256, 1) == "40.0"
assert all(max(v) / min(v) < 1.011 for run in (one, tp2, rep2) for c in (64, 256) for v in (lv(run, c, "out_tok_s")[1],)), "repeats agree within about 1%"
fill |= {"rep256t": f(tpt(rep2, 256), 1), "one256t": f(tpt(one, 256), 1)}

fill |= {"pds_ttft_p": f(ttf(PDS, 256) / 1e3, 1), "pds_ttft_r": f(ttf(rep2, 256) / 1e3, 2), "pds_t": f(tpt(PDS, 256), 1), "pds_rd": f(tok(PDS, 256) / 256 * 512, -2), "pds_req": f(tok(PDS, 256) / 256, 1)}
# how many people are being answered at a time: users x the share of a request's mean time that lies between first and last token
wr = lambda run, c: med(c * (r["summary"]["e2e_ms"]["mean"] - r["summary"]["ttft_ms"]["mean"]) / r["summary"]["e2e_ms"]["mean"] for r in run[f"c{c}"]["repeats"])
avg = lambda run, c: lv(run, c, "ttft_ms", "mean")[0]
fill |= {"w_pd": f(wr(PDS, 256)), "w_rep": f(wr(rep2, 256) / 2), "tt1_pd": f(ttf(PDS, 1)), "tt1_one": f(ttf(one, 1)), "tt64_pd": f(ttf(PDS, 64)), "tt64_rep": f(ttf(rep2, 64)), "ta64_pd": f(avg(PDS, 64)), "ta64_rep": f(avg(rep2, 64))}
assert float(fill["w_pd"]) >= float(fill["w_rep"]) and tpt(PDS, 256) < .55 * tpt(rep2, 256) and ttf(PDS, 1) > ttf(one, 1) and ttf(PDS, 64) < .6 * ttf(rep2, 64) and abs(avg(PDS, 64) / avg(rep2, 64) - 1) < .02
assert R(pre, 0) + R(hand, 0) == R(dp, 0), "the document's sum closes as printed"
assert tok(rep2, 256) < tok(rep2, 512) < 2 * tok(one, 256)        # 128 a card make fewer than 256 a card, and that is not all of the gap
fill |= {"ar256t": f(ar[256]["us"]), "cr256": f(57 * R(ar[256]["us"], 0) / 1e3, 1)}; 
# a decode-only step at 256 users, from lesson 3's counts: 14.14 GFLOP a token at 220.7 TFLOP/s, 640 tokens of 56 KiB cache a request; the step: the median gap between tokens
itl = lambda run, k: med(r["summary"]["itl_ms"][k] for r in run["c256"]["repeats"])
c1, ca, ck, x256 = R(itl(one, "median"), 1), R(256 * 14.14 / 220.7, 1), R(256 * 640 * 57344 / BW / 1e6, 1), float(fill["cr256"])
crest = round(c1 - ca - ck, 1); ch = round((ca + ck) / 2, 1); cp3 = round(ch + crest + x256, 1); c2m = R(itl(tp2, "median"), 1); AG = 256 * 152064 / 1e6
assert ca > READ7 / BW * 1e3 and c2m > c1 and crest > 0 and 2.5 < AG / float(fill["ar_gbs"]) < 3.5 < c2m - cp3 < 4.5
fill |= {"c1": f(c1, 1), "ca": f(ca, 1), "ck": f(ck, 1), "cr": f(crest, 1), "ca2": f(ca / 2, 1), "ck2": f(ck / 2, 1), "ch": f(ch, 1), "cp": f(cp3, 1), "c2": f(c2m, 1), "cgap": f(c2m - cp3, 1), "ag_mb": f(AG), "ag_ms": f(R(AG, 0) / float(fill["ar_gbs"]), 1), "bp1": f(itl(one, "p90")), "bp2": f(itl(tp2, "p90"))}
assert round(R(ca / 2, 1) + R(ck / 2, 1) + crest + x256, 1) == cp3 and round(ca + ck + crest, 1) == c1, "the table of the step closes as printed"
data["cross"].append({"t": "A step with 256 people's tokens", "d": 1, "rows": [{"n": "one card", "s": [["half", ca + ck], ["other", crest]]}, {"n": "two, predicted", "s": [["half", ch], ["other", crest], ["cross", x256]]}, {"n": "two, measured", "s": [["meas", c2m]]}]})
q99 = max(r["summary"]["tpot_ms"]["p99"] for r in rep2["c256"]["repeats"]); fill["rep99"] = f(q99 + .5); assert q99 < float(fill["rep99"]) < 40 and all(r["summary"]["tpot_ms"]["median"] > 39.95 for r in Q8["256"]["repeats"])
fill["pd_max2"] = f(max(g("pd", "chat", "itl_ms", "max")[1:]) + .0); assert g("pd", "chat", "itl_ms", "max").index(max(g("pd", "chat", "itl_ms", "max"))) == 0
MLA = 61 * (7168 * 1536 + 1536 * 128 * 192 + 7168 * 576 + 512 * 128 * 256 + 128 * 128 * 7168) / 1e9; fill["mla_b"] = f(MLA)   # DeepSeek-V3 config: q_lora 1536, kv_lora 512, 128 heads of 128, 64 rotary; 61 layers
EPB = 8 * 7168 * 3 * 58 / 1e6; fill |= {"ep_mb": f(EPB, 2), "ep_x": f(R(EPB, 2) / float(fill["tok7mb"]))}
ADV = open(os.path.join(SRC, "parts", "30_tab_adv_c.html")).read()   # the Advanced tab's planner, checked there by check_stages.mjs
fill |= {"adv_tp": "7,949", "adv_rep": "2,796"}; assert "8.1 ms per step, 7,949 tokens per second" in ADV and "22.9 ms per step, 2,796 tokens per second" in ADV
TR = load("trace"); fill |= {"tr_ms": f(TR["out_ms"] + TR["back_ms"]), "tr_out": f(TR["out_ms"], 1), "tr_back": f(TR["back_ms"], 1), "tr_comp": f(TR["comp_ms"]), "tr_on": f(100 * (1 - TR["trip_only_share"]))}
fill["ag_r"] = f(AG / float(fill["ar_gbs"])); assert c2m > c1 and itl(tp2, "p90") < itl(one, "p90")
a16, a64 = ar[16], ar[64]; fill["sc1"] = f((a16["us"] + (152064 - a16["bytes"]) / (a64["bytes"] - a16["bytes"]) * (a64["us"] - a16["us"])) / 1e3, 2)   # 152 KB of scores for one token, between two measured sizes
# the Advanced tab's planner: from how many users per copy do eight copies of the 70B beat one split over eight H200s (answers only; prompts read too)
sys.path.insert(0, os.path.join(SRC, "..", "..", "src", "plan")); sys.dont_write_bytecode = True; import plan as PL


def turn(mix):
    for U in range(64, 4096):
        r = []
        for tp in (1, 8):
            d = dict(PL.DEFAULT, tp=tp); s = PL.setup(d); u = U * tp / 8; r.append(U / PL.step(d, s, u, mix * u * s["Pu"] / d["O"])["t"])
        if U == 64 and not mix: assert [f(x) for x in r] == ["2,796", "7,949"], r
        if r[0] >= r[1]: return U / 8


fill |= {"turn0": f(turn(0), -1), "turn1": f(turn(1)), "turncap": f(PL.setup(dict(PL.DEFAULT))["seqs_kv"])}
assert turn(1) < 20 < float(fill["turncap"]) < turn(0) and (PL.DEFAULT["P"], PL.DEFAULT["O"], PL.DEFAULT["share"], PL.DEFAULT["fmt"]) == (2000, 300, .5, "fp8")
AU = json.load(open(os.path.join(SRC, "reading_times.json")))   # from html_utils/audit_pages.mjs, 230 words a minute
fill |= {"rt_" + k: v for k, v in AU.items()}
exec(open(os.path.join(HERE, "mg_claims.py")).read()) if os.path.exists(os.path.join(HERE, "mg_claims.py")) else None

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"fill": fill}, open(os.path.join(SRC, "out", "l11.json"), "w"), indent=1, ensure_ascii=False)
rnd = lambda o: round(o, 4) if isinstance(o, float) else [rnd(x) for x in o] if isinstance(o, list) else {k: rnd(v) for k, v in o.items()} if isinstance(o, dict) else o
open(os.path.join(SRC, "parts", "28_js_l11_data.js"), "w").write("// lesson 11's measured numbers for the figures, written by code/mg_numbers.py\nwindow.L11=" + json.dumps(rnd(data), ensure_ascii=False, separators=(",", ":")) + ";\n")
for k in sorted(fill):
    print(k, "=", fill[k][:110].replace("\n", " "))
