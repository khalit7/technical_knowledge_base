"""Lesson 9: the page's data and prose numbers, from the recorded outputs in ~/kb_data/data/l9 (never typed in).
Writes parts/22_js_l9_data.js (window.L9D, for the figures) and lesson/facts_l9.json (prose numbers @@key@@; a number whose
run has not finished is written "pending").  usage (world venv): python lesson/make_data.py
Inputs: out/scan_summary.json and gen/pairs_to_label.json (scan.py, analyse_scan.py), gen/labels.json and gen/gen.json (gen.py,
the labeller), w/tok/l9_r*.json (recipes_l9.py), w/runs/l9_*/result.json and peritem.json (train.py, peritem.py), out/detect.json
(detect.py)."""
import os, sys, json, math, collections
from decimal import Decimal, ROUND_HALF_UP
L9 = os.path.expanduser("~/kb_data/data/l9"); HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(L9, "scripts"))
import items as I
F, D = {}, {}


def r(x, nd):
    q = Decimal(1).scaleb(-nd); return str(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


def c(n): return f"{n:,}"


def J(p): return json.load(open(os.path.join(L9, p)))


ITEMS = I.items(); TOK = [I.norm(x["text"]) for x in ITEMS]
S = J("out/scan_summary.json"); P = J("gen/pairs_to_label.json")
for kind, key in (("wet", "pool"), ("first_wet", "rec"), ("fineweb", "fw")):
    s = S[kind]; F[f"{key}_pages"] = c(s["pages"]); F[f"{key}_words"] = c(s["words"])
    F[f"{key}_any8_pages"] = c(s["pages_any8"]); F[f"{key}_flag_pages"] = c(s["any_rule"]["pages"]); F[f"{key}_flag_items"] = c(s["any_rule"]["items"])
    F[f"{key}_flag_pairs"] = c(s["any_rule"]["pairs"])
    for rule, rk in (("13-gram", "g13"), ("tulu", "tulu"), ("longest", "long")):
        F[f"{key}_{rk}_pages"] = c(s["rules"][rule]["pages"]); F[f"{key}_{rk}_items"] = c(s["rules"][rule]["items"])
F["pool_words_bn"] = r(S["wet"]["words"] / 1e9, 2)
F["pool_any8_pct"] = r(100 * S["wet"]["pages_any8"] / S["wet"]["pages"], 2)
fate = S["wet"]["fate_of_flagged_pages"]
for k in ("rules", "kept", "language", "exact_dedup", "minhash", "url"): F["fate_" + k] = c(fate.get(k, 0))
import glob as _g, world as _w, pyarrow.parquet as _pq, tokenizer as _T
sys.path.insert(0, os.path.join(L9, "scripts")); import scan as _S
F["index_grams"] = c(len(_S.KEYS)); F["items_lt13"] = c(sum(len(t) < 13 for t in TOK)); F["items_lt8"] = c(sum(len(t) < 8 for t in TOK))
for t in I.TESTS: F[f"lt13_{t}"] = c(sum(1 for x, tk in zip(ITEMS, TOK) if x["test"] == t and len(tk) < 13))
F["scan_minutes"] = str(round(sum(json.load(open(f))["seconds"] for f in _g.glob(f"{L9}/scan/wet_*.json")) / 4 / 60))
_rd = {int(p["doc"]) for p in P if p["kind"] == "wet" and p["fate"] == "rules"}
_rr = _w.removed("first_wet", "rules"); _rr = _rr[_rr.doc.isin(_rd)]
F["fate_rules_rep"] = c(int(_rr.reason.str.contains("duplicate|repeated").sum()))
_tk = _T.load(); _nt = 0
for _d in sorted({int(p["doc"]) for p in P if p["kind"] == "first_wet"}):
    _t = _pq.read_table(_w.path("texts", "first_wet", f"{_d // 100000:03d}.parquet"), filters=[("doc", "=", _d)]).to_pylist()[0]["text"]
    _nt += len(_tk.encode(_t).ids) + 1
F["rec_flag_tokens"] = c(_nt); F["rec_flag_pct"] = r(100 * _nt / (os.path.getsize(os.path.expanduser("~/kb_data/data/world/tok/first_wet.bin")) // 2), 3)
F["ex404_pool_pages"] = c(len({p["doc"] for p in P if p["kind"] == "wet" and p["test"] == "arc_easy" and p["k"] == 404}))
F["ex5679_pool_pages"] = c(len({p["doc"] for p in P if p["kind"] == "wet" and p["test"] == "hellaswag" and p["k"] == 5679}))
# GPT-3's exception: ignore a 13-gram found in more than 10 pool pages. Every pool page sharing a 13-gram with an item is a flagged pair.
_g13 = [p for p in P if p["kind"] == "wet" and "13-gram" in p["rules"]]
_sets, _cnt = {}, collections.Counter()
for p in _g13:
    _ix = int(p["doc"]) // 100000
    _t = _pq.read_table(_w.path("pool", "wet", f"{_ix:03d}.parquet"), columns=["doc", "text"], filters=[("doc", "=", int(p["doc"]))]).to_pylist()[0]["text"]
    _pw = I.norm(_t); _it = TOK[p["item"]]; _ig = {tuple(_it[q:q + 13]) for q in range(len(_it) - 12)}
    _sh = {tuple(_pw[q:q + 13]) for q in range(len(_pw) - 12)} & _ig
    _sets[(p["doc"], p["item"])] = _sh
    for g in _sh: _cnt[g] += 1
_kept_pages = {d for (d, i), sh in _sets.items() if any(_cnt[g] <= 10 for g in sh)}
F["g13_exc_kept"] = c(len(_kept_pages))
D["rules_table"] = {kind: {rule: S[kind]["rules"][rule]["pages"] for rule in ("13-gram", "tulu", "longest")} | {"any": S[kind]["any_rule"]["pages"], "pages": S[kind]["pages"]} for kind in ("wet", "first_wet", "fineweb")}
D["fate"] = fate

# the worked pair: PIQA item 110 and the page kept in sparrow's recipe
wp = [p for p in P if p["kind"] == "first_wet" and p["test"] == "piqa" and p["k"] == 110][0]
it = next(i for i, x in enumerate(ITEMS) if x["test"] == "piqa" and x["k"] == 110)
item = TOK[it]; ex = wp["excerpt"]; a, b = wp["span"]
page = I.norm(ex[max(0, a - 120):b + 40])
grams = {tuple(item[q:q + 8]) for q in range(len(item) - 7)}
pg_hit = [False] * len(page); it_cov = [False] * len(item)
shared = set()
for p in range(len(page) - 7):
    g = tuple(page[p:p + 8])
    if g in grams:
        shared.add(g)
        for j in range(8): pg_hit[p + j] = True
for q in range(len(item) - 7):
    if tuple(item[q:q + 8]) in shared:
        for j in range(8): it_cov[q + j] = True
g13 = {tuple(item[q:q + 13]) for q in range(len(item) - 12)}
n13 = sum(1 for p in range(len(page) - 12) if tuple(page[p:p + 13]) in g13)
D["worked"] = dict(item=item, page=page, page_hit=pg_hit, item_cov=it_cov, n_item_grams=len(grams), n_shared=len(shared),
                   cov=sum(it_cov) / len(item), longest=wp["longest"], n13=n13, url_host="findanyanswer.com", doc=wp["doc"],
                   excerpt=ex[max(0, a - 160):b + 60], span=[a - max(0, a - 160), b - max(0, a - 160)])
F["w_item_tokens"] = str(len(item)); F["w_item_grams"] = str(len(grams)); F["w_shared"] = str(len(shared))
F["w_cov_pct"] = r(100 * sum(it_cov) / len(item), 0); F["w_covered"] = str(sum(it_cov)); F["w_longest"] = str(wp["longest"]); F["w_n13"] = str(n13)
F["w_page_tokens"] = c(wp["doc_tokens"])

# the labeller's kinds of the flagged pairs: gen2.py's decision-list prompt, asked twice (questions in two orders); a pair whose
# two answers differ is "unsure". gen.py's first one-question labels are kept for the record (first_*).
KK = ("copy", "variant", "source", "passage", "phrase", "code", "unsure")
LF = "gen/labels14.json" if os.path.exists(os.path.join(L9, "gen/labels14.json")) else "gen/labels2.json"
if os.path.exists(os.path.join(L9, "gen/labels2.json")):
    L7 = J("gen/labels2.json"); F["lab7_agree_pct"] = r(100 * L7["agree"] / L7["n"], 0)
    F.update({"lab7_" + k: c(v) for k, v in collections.Counter(x["label"] for x in L7["labels"]).items()})
    L2 = J(LF); L = {x["id"]: x["label"] for x in L2["labels"]}; F["lab_model"] = L2["model"].split("/")[-1]
    L1 = {x["id"]: x["label"] for x in J("gen/labels.json")["labels"]}
    wet = [p for p in P if p["kind"] == "wet"]
    kinds = collections.Counter(L[p["id"]] for p in wet)
    D["kinds_pool"] = dict(kinds); F.update({"kind_" + k: c(kinds.get(k, 0)) for k in KK})
    F["lab_agree"] = c(L2["agree"]); F["lab_n"] = c(L2["n"]); F["lab_agree_pct"] = r(100 * L2["agree"] / L2["n"], 0)
    F["lab1_vs2_agree_pct"] = r(100 * sum(L1[p["id"]] == L[p["id"]] for p in P if L[p["id"]] != "unsure") / max(1, sum(L[p["id"]] != "unsure" for p in P)), 0)
    i404 = [L[p["id"]] for p in wet if p["test"] == "arc_easy" and p["k"] == 404]
    F["lab404"] = ", ".join(f"{k} {v}" for k, v in collections.Counter(i404).most_common())
    F["lab1_404"] = ", ".join(f"{k} {v}" for k, v in collections.Counter(L1[p["id"]] for p in wet if p["test"] == "arc_easy" and p["k"] == 404).most_common())
    F["lab_piqa110"] = ", ".join(sorted({L[p["id"]] for p in P if p["test"] == "piqa" and p["k"] == 110}))
    D["pairs"] = [dict(kind=p["kind"], test=p["test"], k=p["k"], longest=p["longest"], cov=round(p["cov8"], 2), item_len=p["item_len"],
                       rules=p["rules"], fate=p["fate"], label=L[p["id"]], first=L1[p["id"]]) for p in P]
    D["prompts"] = {"Paraphrase (gen.py)": J("gen/gen.json")["prompts"]["paraphrase"], "Translate into French (gen.py)": J("gen/gen.json")["prompts"]["translate"],
                    "Kind, decision list (gen2.py; label14.py), questions in this order and then reversed": L2["prompt"].replace("{steps}", "\n".join(f"{k}: {t}" for k, t in L2["steps"])),
                    "Kind, first one-question prompt (gen.py), not used for the counts": J("gen/labels.json")["prompt"]}
else:
    for k in KK: F["kind_" + k] = "pending"
# the copies and what the rules find in them
if os.path.exists(os.path.join(L9, "out/detect.json")):
    G = J("gen/gen.json"); DT = J("out/detect.json")
    F["para_n"] = c(len(G["paraphrase"])); F["trans_n"] = c(len(G["translate"]))
    F["gen_failed_text"] = ("Copies that did not come back as two lines in the asked language were asked again with a longer reply allowed, "
        f"then once more at temperature 0.7: {len(G.get('redone', {}).get('paraphrase', []))} paraphrases and {len(G.get('redone', {}).get('translate', []))} translations were redone "
        "(the model had drifted into Chinese mid-sentence, or run out of room); "
        + (f"{len(G['failed']['paraphrase'])} paraphrases and {len(G['failed']['translate'])} translations still failed, and those items have no copy and are left out of every count." if (G['failed']['paraphrase'] or G['failed']['translate']) else "all then came back."))
    for g, kk in (("V", "v"), ("P", "p"), ("T", "t")):
        x = DT["groups"][g]; lm = x["longest_median"]
        F[kk + "_long_med"] = "under 8" if lm < 8 else r(lm, 0); F[kk + "_flag"] = c(x["any"])
        for rule in ("13-gram", "tulu", "longest"): F[f"{kk}_flag_{rule.replace('-', '')}"] = c(x["flag"][rule])
    RV = DT["groups"]["V"]["rows"]; mv = [x for x in RV if not any(x["rules"].values())]
    F["v_missed"] = c(len(mv)); F["v_missed_maxlen"] = str(max(x["item_len"] for x in mv)); F["v_no13"] = c(sum(not x["rules"]["13-gram"] for x in RV))
    D["para_example"] = dict(rows=[])
    for g, lab in (("P", "paraphrased"), ("T", "translated")):
        e = DT["examples"][g]
        D["para_example"]["rows"].append(dict(label=f"ARC-Easy item {e['k']}, as tested", words=e["item"], hit=e["item_hit"], longest=e["longest"]))
        D["para_example"]["rows"].append(dict(label=f"its {lab} copy", words=e["copy"], hit=e["copy_hit"], longest=e["longest"]))
_bu, _iu = 0, 0
for _r in (1, 4, 16):
    _f = os.path.join(L9, f"w/tok/l9_r{_r}.json")
    if not os.path.exists(_f): continue
    _x = json.load(open(_f)); F[f"inj{_r}_tokens"] = c(_x["injected_tokens"]); F[f"inj{_r}_docs"] = c(_x["injected_docs"])
    F[f"inj{_r}_pct"] = r(100 * _x["injected_tokens"] / _x["total_tokens"], 2)
    for _s in ("0", "1"): _bu = max(_bu, _x["read"][_s]["base_unread"]); _iu = max(_iu, _x["read"][_s]["injected_unread"] + _x["read"][_s]["injected_cut"])
F["inj_base_unread_max"] = c(_bu); F["inj_unread_max"] = c(_iu)
if os.path.exists(os.path.join(L9, "out/embed.json")):
    EM = J("out/embed.json")
    for g in ("P", "T"):
        F[f"emb_{g}_rank1"] = c(EM["groups"][g]["rank1"]); F[f"emb_{g}_med"] = r(EM["groups"][g]["own_median"], 2); F[f"emb_{g}_med3"] = r(EM["groups"][g]["own_median"], 3); F[f"emb_{g}_med4"] = r(EM["groups"][g]["own_median"], 4)
        F[f"emb_{g}_above"] = c(EM["groups"][g]["above_other_p99"])
    F["emb_other_p99"] = r(EM["other_nearest"]["p99"], 2); F["emb_other_med"] = r(EM["other_nearest"]["median"], 2)

# the controlled contamination runs (lesson/analyse_runs.py -> out/runs.json)
if os.path.exists(os.path.join(L9, "out/runs.json")):
    RJ = J("out/runs.json"); lv = RJ["levels"]; cells = RJ["cells"]
    def mean_cell(r, key, g=None):
        v = [x[key][g] if g else x[key] for k, x in cells.items() if int(k.split("_")[0]) == r]
        return sum(v) / len(v) if v else None
    F["runs_n"] = str(len(cells)); F["runs_seeds"] = str(len(RJ["seeds"]))
    for r_ in lv:
        for g in "VPTC":
            F[f"acc_{g}_{r_}"] = r(mean_cell(r_, "acc", g), 3); F[f"pc_{g}_{r_}"] = r(mean_cell(r_, "pc", g), 3); F[f"bpbs_{g}_{r_}"] = r(mean_cell(r_, "bpbs", g), 3)
        F[f"accall_{r_}"] = r(mean_cell(r_, "acc_all"), 3)
        F[f"nseeds_{r_}"] = str(sum(1 for k in cells if int(k.split("_")[0]) == r_))
    for m in ("acc", "pc", "bpbs"):
        for g in "VPT":
            for r_, v in RJ["verdict"][m][g].items():
                F[f"g{m}_{g}_{r_}"] = ("+" if v["mean"] >= 0 else "&minus;") + r(abs(v["mean"]), 3)
                if v["in_spreads"] is not None:
                    F[f"g{m}_{g}_{r_}_sd"] = r(abs(v["in_spreads"]), 1); F[f"g{m}_{g}_{r_}_spread"] = r(v["spread"], 4)
    for rule, x in RJ["detect"].items():
        for r_, v in x["epg"].items():
            if v: F[f"epg_{rule.replace('-', '')}_{r_}"] = r(sum(v) / len(v), 3)
        F[f"det_{rule.replace('-', '')}_n"] = c(x["n"])
    import statistics as _st
    for r_ in lv:
        if r_ == 0: continue
        a = [x["acc"]["C"] for k, x in cells.items() if int(k.split("_")[0]) == r_]; b = [x["acc"]["C"] for k, x in cells.items() if int(k.split("_")[0]) == 0]
        if len(a) > 1 and len(b) > 1:
            sp = max(((_st.stdev(a) ** 2 + _st.stdev(b) ** 2) / 2) ** 0.5, 0.0041 * (2376 / 594) ** 0.5); d = _st.mean(a) - _st.mean(b)   # one quarter's accuracy (fix list 3)
            F[f"dC_{r_}"] = ("+" if d >= 0 else "&minus;") + r(abs(d), 3); F[f"dC_{r_}_sd"] = r(abs(d) / sp, 1); F[f"dC_{r_}_spread"] = r(sp, 4)
            F[f"dC_{r_}_v"] = "cannot tell" if abs(d) / sp < 3 else ("a rise" if d > 0 else "a fall")
    if os.path.exists(os.path.join(L9, "out/inruns.json")):        # lesson/inruns.py: the recipe's flagged pages inside the runs' data
        IR = J("out/inruns.json"); F["inr_docs"] = c(IR["recipe_docs"]); F["inr_base_0"] = c(IR["base_docs"]["0"]); F["inr_base_16"] = c(IR["base_docs"]["16"])
        F["inr_0"] = c(IR["in_runs"]["0"]); F["inr_16"] = c(IR["in_runs"]["16"])
        F["inr_ac_in"] = c(sum(a["in_runs"]["0"] for a in IR["answer_copies"]))
    if os.path.exists(os.path.join(L9, "out/twins.json")):         # lesson/twins.py: different ARC-Easy items as close as a copy
        TW = J("out/twins.json")
        for g in "PT": F[f"tw_{g}_pairs"] = c(TW["at"][g]["pairs_above"]); F[f"tw_{g}_items"] = c(TW["at"][g]["items_with_twin_above"])
    F["floor_gain"] = r(RJ["floor"], 4); F["floor_strict"] = r(RJ["floor"] * 2 ** 0.5, 4); F["floor_rise"] = r(0.0041 * (2376 / 594) ** 0.5, 4)
    if os.path.exists(os.path.join(L9, "out/epg_worked.json")):      # lesson/epg_worked.py: one EPG in numbers (GPT-3's rule, 16 copies)
        for rule, x in J("out/epg_worked.json").items():
            p_ = "ew_" + rule.replace("-", "") + "_"
            F[p_ + "n"] = c(x["n"]); F[p_ + "flagged"] = c(x["flagged"]); F[p_ + "unflagged"] = c(x["n"] - x["flagged"]); F[p_ + "share"] = r(x["share"], 4)
            for lev, cc in x["cells"].items():
                for k_, v_ in cc.items(): F[p_ + f"{k_}_{lev}"] = r(v_, 4); F[p_ + f"{k_}3_{lev}"] = r(v_, 3)
                F[p_ + f"fmu_{lev}"] = ("+" if cc["flagged"] - cc["unflagged"] >= 0 else "&minus;") + r(abs(cc["flagged"] - cc["unflagged"]), 3)
                F[p_ + f"diff_{lev}"] = ("+" if cc["whole"] - cc["unflagged"] >= 0 else "&minus;") + r(abs(cc["whole"] - cc["unflagged"]), 4)
            F[p_ + "epg"] = r(x["epg"], 4); F[p_ + "epg3"] = r(x["epg"], 3); F[p_ + "fmu"] = r(x["fmu"], 4); F[p_ + "fmu3"] = r(x["fmu"], 3); F[p_ + "share_x_fmu"] = r(x["share_x_fmu"], 4)
            F[p_ + "frise"] = "+" + r(x["flagged_rise"], 4); F[p_ + "urise"] = "+" + r(x["unflagged_rise"], 3)
            F[p_ + "pooled"] = r(x["pooled"], 4); F[p_ + "floor"] = r(x["floor"], 4); F[p_ + "spread"] = r(x["spread"], 4); F[p_ + "sd"] = r(x["in_spreads"], 1)
    for g in "VPT":
        for r_, v in RJ["verdict"]["acc"][g].items():
            if v["in_spreads"] is not None:
                F[f"gacc_{g}_{r_}_v"] = "cannot tell" if abs(v["in_spreads"]) < 3 else ("a gain" if v["mean"] > 0 else "a loss")
                F[f"gacc_{g}_{r_}_sdsum"] = r(abs(v["mean"]) / (2 ** 0.5 * max(v["pooled"], RJ["floor"])), 1)   # variances of the two runs added (stricter reading)
    for rule, x in RJ["detect"].items():
        if "floor" in x: F[f"fmu_{rule.replace('-', '')}_floor"] = r(x["floor"], 4); F[f"epg_{rule.replace('-', '')}_floor"] = r(x["epg_floor"], 4)
        F[f"epg_{rule.replace('-', '')}_share"] = r(100 * x["share"], 1)
        for r_, v in x.get("fmu", {}).items():
            if v and r_ != "0": F[f"fmu_{rule.replace('-', '')}_{r_}"] = r(sum(v) / len(v), 3)
    if os.path.exists(os.path.join(L9, "out/missed.json")):     # lesson/missed_copies.py: verbatim items a rule flags and misses
        for rule, x in J("out/missed.json").items():
            for r_, y in x.items():
                for side in ("flagged", "missed"):
                    z = y[side]; k_ = f"ms_{rule.replace('-', '')}_{r_}_{side}"
                    F[k_ + "_n"] = c(z["n"]); F[k_] = ("+" if z["rise"] >= 0 else "&minus;") + r(abs(z["rise"]), 3)
                    F[k_ + "_sd"] = r(abs(z["in_spreads"]), 1); F[k_ + "_spread"] = r(z["spread"], 4)
    _nm = dict(V="verbatim", P="paraphrased", T="translated", C="clean")
    _rows = []
    for g in "VPTC":
        for r_ in lv:
            accs = [cells[f"{r_}_{s_}"]["acc"][g] for s_ in RJ["seeds"] if f"{r_}_{s_}" in cells]
            v = RJ["verdict"]["acc"].get(g, {}).get(str(r_)) if g != "C" else None
            _rows.append([_nm[g], str(r_)] + [r(x, 3) for x in accs] + [r(sum(accs) / len(accs), 3)]
                         + ([F[f"gacc_{g}_{r_}"], r(v["spread"], 4), r(abs(v["in_spreads"]), 1), F[f"gacc_{g}_{r_}_v"]] if v and v["in_spreads"] is not None else
                            [F.get(f"dC_{r_}", ""), F.get(f"dC_{r_}_spread", ""), F.get(f"dC_{r_}_sd", ""), F.get(f"dC_{r_}_v", "")] if g == "C" and r_ else ["", "", "", ""]))
    D["inj_table"] = dict(head=[dict(t="Quarter"), dict(t="Copies", n=1)] + [dict(t=f"Accuracy, seed {s_}", n=1) for s_ in RJ["seeds"]]
                          + [dict(t="Mean", n=1), dict(t="Gain (clean: rise)", n=1), dict(t="Spread", n=1), dict(t="Spreads", n=1), dict(t="Verdict")], rows=_rows)
    D["inj"] = dict(gain={g: {int(r_): v for r_, v in RJ["gain"]["acc"][g].items()} for g in "VPT"},
                    spread=max([v["spread"] for g in "VPT" for v in RJ["verdict"]["acc"][g].values() if v["spread"] == v["spread"]] or [RJ["floor"]]))
    F["inj_band_spread"] = r(D["inj"]["spread"], 4)
# measured kinds (lesson/answer_copy.py): copy = most of the question and the right answer; answer copy = the answer alone
if os.path.exists(os.path.join(L9, "out/answer_copy.json")):
    AC = {a["id"]: a for a in J("out/answer_copy.json")["pairs"]}
    for kd, nm in (("wet", "pool"), ("first_wet", "rec"), ("fineweb", "fw")):
        for t, tn in (("whole", "copy"), ("answer_copy", "anscopy")):
            s_ = [a for a in AC.values() if a["kind"] == kd and a[t]]
            F[f"{nm}_{tn}_pairs"] = c(len(s_)); F[f"{nm}_{tn}_items"] = c(len({(a["test"], a["k"]) for a in s_}))
            F[f"{nm}_{tn}_pages"] = c(len({next(p["doc"] for p in P if p["id"] == a["id"]) for a in s_}))
    if "pairs" in D:
        for p, dp in zip(P, D["pairs"]):
            a = AC[p["id"]]; dp["label"] = "copy" if a["whole"] else "answer copy" if a["answer_copy"] else dp["label"]
        kinds = collections.Counter(dp["label"] for dp in D["pairs"] if dp["kind"] == "wet")
        D["kinds_pool"] = dict(kinds); F.update({"kind_" + k.replace(" ", "_"): c(kinds.get(k, 0)) for k in KK + ("answer copy",)})
        wl = [dp for dp in D["pairs"] if dp["kind"] == "wet"]; judged = [dp for dp in wl if dp["label"] not in ("copy", "answer copy")]
        F["pool_raw_unsure"] = c(sum(1 for p in P if p["kind"] == "wet" and L[p["id"]] == "unsure"))
        F["pool_lab_agree_pct"] = r(100 * sum(1 for p in P if p["kind"] == "wet" and L[p["id"]] != "unsure") / len(wl), 0)
        F["pool_judged"] = c(len(judged)); F["pool_measured"] = c(len(wl) - len(judged))
        F["pool_judged_unsure_pct"] = r(100 * sum(1 for dp in judged if dp["label"] == "unsure") / len(judged), 0); F["pool_judged_unsure"] = c(sum(1 for dp in judged if dp["label"] == "unsure")); F["pool_judged_agree_pct"] = r(100 - 100 * sum(1 for dp in judged if dp["label"] == "unsure") / len(judged), 0)
        F["lab_n_rec"] = c(sum(1 for p in P if p["kind"] != "wet"))
# the never-copied quarter's rise, split by shared answers (lesson/clean_split.py)
if os.path.exists(os.path.join(L9, "out/clean_split.json")):
    CS = J("out/clean_split.json")
    for q in "CT":
        for nm, g in CS[q]["groups"].items():
            F[f"cs_{q}_{nm}_n"] = c(g["n"]); F[f"cs_{q}_{nm}_a0"] = r(g["acc0"], 3); F[f"cs_{q}_{nm}_a16"] = r(g["acc16"], 3)
            F[f"cs_{q}_{nm}_rise"] = ("+" if g["rise"] >= 0 else "&minus;") + r(abs(g["rise"]), 3); F[f"cs_{q}_{nm}_sd"] = r(abs(g["in_spreads"]), 1)
            F[f"cs_{q}_{nm}_floor"] = r(g.get("floor", 0), 4); F[f"cs_{q}_{nm}_spread"] = r(g["spread"], 4); F[f"cs_{q}_{nm}_contrib"] = ("+" if g["contribution"] >= 0 else "&minus;") + r(abs(g["contribution"]), 3)
        F[f"cs_{q}_ex"] = ", ".join(f"\u201c{x}\u201d" for x in CS[q]["groups"]["shared_right"]["examples"][:5])
        F[f"cs_{q}_rise"] = "+" + r(CS[q]["all"]["rise"], 3); F[f"cs_{q}_sd"] = r(CS[q]["all"]["in_spreads"], 1); F[f"cs_{q}_spread"] = r(CS[q]["all"]["spread"], 4)
        F[f"cs_{q}_a0"] = r(CS[q]["all"]["acc0"], 3); F[f"cs_{q}_a16"] = r(CS[q]["all"]["acc16"], 3)
    x = CS["sciq"]; F["cs_sciq_a0"] = r(x["acc0"], 3); F["cs_sciq_a16"] = r(x["acc16"], 3); F["cs_sciq_sd"] = r(x["in_spreads"], 1); F["cs_sciq_spread"] = r(x["spread"], 4)
    D["clean_split"] = {q: {nm: dict(n=g["n"], acc0=g["acc0"], acc16=g["acc16"], rise=g["rise"], spread=g["spread"]) for nm, g in CS[q]["groups"].items()} for q in "CT"}
if os.path.exists(os.path.join(L9, "out/runs.json")):
    for rule, x in RJ["detect"].items():
        for r_, sp in x.get("spread", {}).items():
            e = x["epg"][r_]; F[f"epg_{rule.replace('-', '')}_{r_}_spread"] = r(sp, 4); F[f"epg_{rule.replace('-', '')}_{r_}_sd"] = r(sum(e) / len(e) / sp, 1)
    F["run_tokens"] = c(next(iter(J(f"w/runs/l9_r0_s0/result.json")["tokens"] for _ in [0])))
    F["n_V"] = "594"; F["n_P"] = c(len(J("gen/gen.json")["paraphrase"])); F["n_T"] = c(len(J("gen/gen.json")["translate"]))
    F["qdiff0"] = r(float(F["acc_C_0"]) - float(F["acc_V_0"]), 2)
# reading times for the header, from the last built page (words at 230 a minute; text in closed boxes counted apart)
_ix = os.path.join(SRC, "..", "index.html")
if os.path.exists(_ix):
    from html.parser import HTMLParser
    class _P(HTMLParser):
        def __init__(s):
            super().__init__(); s.tab = None; s.d = 0; s.det = 0; s.skip = 0; s.w = collections.Counter()
        def handle_starttag(s, t, a):
            a = dict(a)
            if t == "div" and a.get("class") == "tab": s.tab = a.get("id"); s.d = 0
            if s.tab and t == "div": s.d += 1
            if t == "details": s.det += 1
            if t in ("script", "style", "svg", "nav"): s.skip += 1
        def handle_endtag(s, t):
            if s.tab and t == "div":
                s.d -= 1
                if s.d == 0: s.tab = None
            if t == "details": s.det -= 1
            if t in ("script", "style", "svg", "nav"): s.skip -= 1
        def handle_data(s, x):
            if s.tab and not s.skip: s.w[(s.tab, s.det > 0)] += len(x.split())
    _p = _P(); _p.feed(open(_ix).read())
    F["read_min"] = str(round(_p.w[("t-read", False)] / 230)); F["closed_min"] = str(round(_p.w[("t-read", True)] / 230))
    F["adv_min"] = str(round((_p.w[("t-adv", False)] + _p.w[("t-adv", True)]) / 230)); F["read_words"] = c(_p.w[("t-read", False)])
for _r in (0, 1, 4, 16):  # each level's recipe config (lesson/recipes_l9.py): base pages kept, copies, tokens over the run
    _j = json.load(open(os.path.join(L9, f"w/tok/l9_r{_r}.json")))
    F[f"lvl_base_{_r}"] = c(_j["base_docs"]); F[f"lvl_copies_{_r}"] = c(_j["injected_docs"]); F[f"lvl_over_{_r}"] = c(_j["total_tokens"] - _j["need"])
# kinds by test in the pool (answer_copy.py measured, labels14.json judged)
_AC = {a["id"]: a for a in J("out/answer_copy.json")["pairs"]}
_LB = {x["id"]: x["label"] for x in json.load(open(os.path.join(L9, "gen/labels14.json")))["labels"]}
_KT = collections.Counter()
for _p in P:
    if _p["kind"] != "wet": continue
    _a = _AC.get(_p["id"]); _KT[("copy" if _a and _a["whole"] else "anscopy" if _a and _a["answer_copy"] else _LB.get(_p["id"]), _p["test"])] += 1
F["kt_anscopy_hellaswag"] = c(_KT[("anscopy", "hellaswag")]); F["kt_source_hellaswag"] = c(_KT[("source", "hellaswag")])
# each rule's flagged pool pairs by kind, the same counts the section 4 chart draws from D["pairs"]
_RK = collections.Counter()
for _p in D["pairs"]:
    if _p["kind"] != "wet": continue
    for _r in _p["rules"]: _RK[(_r, _p["label"])] += 1; _RK[(_r, "all")] += 1
for _r, _nm in (("13-gram", "g13"), ("tulu", "tulu"), ("longest", "long")):
    for _k in KK + ("answer copy", "all"): F[f"rk_{_nm}_{_k.replace(' ', '_')}"] = c(_RK[(_r, _k)])
_n = lambda k: int(str(F[k]).replace(",", ""))
F["ew_more_items"] = c(_n("ew_tulu_flagged") - _n("ew_13gram_flagged")); F["ew_more_v"] = c(_n("v_flag_tulu") - _n("v_flag_13gram"))
json.dump(F, open(os.path.join(HERE, "facts_l9.json"), "w"), indent=0, sort_keys=True)
open(os.path.join(SRC, "parts", "22_js_l9_data.js"), "w").write("// written by src/lesson/make_data.py from the recorded outputs; do not edit by hand\nwindow.L9D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(len(F), "facts;", [k for k, v in F.items() if v == "pending"])
