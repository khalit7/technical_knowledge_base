"""Lesson 5: turn lesson/out/*.json (and the four sparrow runs, when they exist) into data/facts.json (the @@key@@ values
of the prose) and parts/26_js_l5_data.js (window.L5, for the figures). Run by build.sh; fails loudly on a missing file.
The runs' results are copied into lesson/out/l5_runs.json by this script when $DC_WORLD (~/kb_data/data/l5/w) has them,
so the page builds from the repo alone afterwards."""
import re
import os, json, math, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
O = lambda n: json.load(open(os.path.join(HERE, "out", n)))
f = lambda x: f"{x:,}"
pool, lines, det, build = O("l5_pool.json"), O("l5_lines.json"), O("l5_stage_detail.json"), O("l5_memo_build.json")
F = {}
F.update(pool_pages=f(pool["pages"]), pool_rep_raw=f(pool["pages_repeating_raw"]), pool_rep_norm=f(pool["pages_repeating_norm"]),
         pool_texts_rep=f(pool["texts_with_copies_norm"]), mh_removed=f(json.load(open(os.path.join(HERE, "out", "l5_stages.json")))["minhash"]["removed"]), pool_copies_raw=f(pool["pages"] - pool["distinct_raw"]), pool_texts_raw=f(pool["pages_repeating_raw"] - (pool["pages"] - pool["distinct_raw"])), pool_copies=f(pool["copies_norm"]),
         pool_distinct=f(pool["distinct_norm"]),
         cp_url=f(pool["fate_of_copies"]["url"]), cp_lang=f(pool["fate_of_copies"]["language"]), cp_rules=f(pool["fate_of_copies"]["rules"]),
         cp_reach=f(pool["fate_of_copies"]["reached exact dedup"]))
assert sum(pool["fate_of_copies"].values()) == pool["copies_norm"]
d = pool["pages_by_copies_of_their_text"]
F.update(rep_1=f(d["1"]), rep_2=f(d["2"]), rep_3_9=f(d["3-9"]), rep_10_99=f(d["10-99"]), rep_100_999=f(d["100-999"]), rep_1000=f(d["1000+"]))
assert sum(d.values()) == pool["pages"]
s = pool["stage"]
F.update(st_in=f(s["input"]), st_kept=f(s["kept"]), st_removed=f(s["removed"]), st_pct=f"{100*s['removed']/s['input']:.1f}%",
         st_chars_pct=f"{100*s['chars_removed']/s['chars_input']:.1f}%", st_groups=f(s["groups"]), st_secs=f"{s['seconds_rerun']:.0f}",
         st_pairs=f"{s['input']*(s['input']-1)//2/1e9:.1f} billion", st_top=f(s["largest_groups"][0][1]),
         st_raw=f(det["removed_raw_same_as_kept"]), st_edit=f(det["removed_differs_from_kept_raw"]), st_raw_any=f(det["removed_raw_copy"]), st_noraw=f(det["removed_after_edits"]), st_mixed=f(det["removed_raw_copy"] - det["removed_raw_same_as_kept"]), st_byte=f(det["removed_same_bytes_as_kept"]),
         st_top_hosts=f(det["groups_top"][0]["hosts"]))
assert s["kept"] + s["removed"] == s["input"] and det["removed_raw_copy"] + det["removed_after_edits"] == s["removed"]
gs = s["group_sizes"]; F["st_pairs_only"] = f(gs["2"])
F.update(ln_pages=f(lines["pages"]), ln_lines=f(lines["lines"]), ln_removed=f(lines["lines_removed"]),
         ln_removed_pct=f"{100*lines['lines_removed']/lines['lines']:.1f}%", ln_chars_pct=f"{100*lines['share_chars_removed']:.1f}%",
         ln_touched=f(lines["pages_touched"]), ln_touched_pct=f"{100*lines['pages_touched']/lines['pages']:.0f}%",
         ln_half=f(lines["pages_lost_half"]), ln_short=f(lines["pages_under_50_words_after"]), ln_empty=f(lines["pages_emptied"]),
         ln_long=f(lines["long_lines_removed"]), ln_top=f(lines["top_lines"][0][1]))
g = build["groups"]; F.update(mb_src_docs=f(build["source_docs"]), mb_src_tok=f"{build['source_tokens']/1e6:.1f}M",
         mb_g_tok=f"{st.mean(v['mean_tokens'] for v in g.values()):.0f}",
         mb_copies_tok=f"{(build['l5_dedup']['filler_tokens']-build['l5_copies']['filler_tokens'])/1e6:.2f}M",
         mb_copies_pct=f"{100*(build['l5_dedup']['filler_tokens']-build['l5_copies']['filler_tokens'])/build['n_read']:.1f}%",
         mb_dedup_tok=f(build["l5_dedup"]["tokens"]), mb_copies_tot=f(build["l5_copies"]["tokens"]),
         mb_dedup_docs=f(build["l5_dedup"]["docs"]), mb_copies_docs=f(build["l5_copies"]["docs"]))
# runs: copy from DC_WORLD when present, then read the copy
W = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/l5/w")); runs_path = os.path.join(HERE, "out", "l5_runs.json")
runs = json.load(open(runs_path)) if os.path.exists(runs_path) else {}
# a TV presenter named in one recited advert ("Cruising with <name> on Channel 5") is masked by pattern before anything reaches the repo
MASK = lambda t: re.sub(r"(Cruising with )[A-Z][a-z]+ [A-Z][A-Za-z]+( on Channel)", r"\1[presenter]\2", t)
for name in ["l5_dedup_s0", "l5_copies_s0", "l5_dedup_s1", "l5_copies_s1"]:
    r, m = os.path.join(W, "runs", name, "result.json"), os.path.join(W, "runs", name, "memo.json")
    if os.path.exists(r) and os.path.exists(m):
        R, M = json.load(open(r)), json.load(open(m))
        runs[name] = {"final": R["final"], "epochs": R["epochs"], "recipe_tokens": R["recipe_tokens"], "tokens": R["tokens"],
                      "memo": {k: {kk: vv for kk, vv in v.items() if kk != "matched"} for k, v in M["groups"].items()},
                      "matched": {k: v["matched"] for k, v in M["groups"].items()},
                      "examples": {k: [{kk: (MASK(vv) if isinstance(vv, str) else vv) for kk, vv in e.items()} for e in M["examples"][k][:100]] for k in ("G100", "G30")}}
json.dump(runs, open(runs_path, "w"), indent=0)
# reference seed spreads from FineWeb's three seeds (world runs fineweb_s0..s2): a verdict's spread is never smaller
FLOOR = {"bpb_c4_domains": 0.0114, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053,
         "bpb_wikipedia": 0.0139, "bpb_fineweb_edu": 0.0102}   # contrast floors: common_lesson.txt (lead, 2026-12-28)
MEAS = ["bpb_c4_domains", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc", "bpb_wikipedia", "bpb_fineweb_edu"]
res = {"meas": {}, "memo": {}}
if len(runs) == 4:
    for k in MEAS:
        a = [runs[f"l5_dedup_s{i}"]["final"][k] for i in (0, 1)]; b = [runs[f"l5_copies_s{i}"]["final"][k] for i in (0, 1)]
        pooled = math.sqrt((st.variance(a) + st.variance(b)) / 2); diff = st.mean(b) - st.mean(a)
        used = max(pooled, FLOOR[k]) if k in FLOOR else None     # the course's noise floor (common_lesson.txt, 2026-12-28)
        res["meas"][k] = {"dedup": a, "copies": b, "diff": diff, "pooled": pooled, "used": used, "floored": used is not None and used > pooled,
                          "z": abs(diff) / used if used else None}
    for gname in ["G0", "G1", "G10", "G30", "G100"]:
        res["memo"][gname] = {rec: [runs[f"l5_{rec}_s{i}"]["memo"][gname] for i in (0, 1)] for rec in ("dedup", "copies")}
    for gname, v in res["memo"].items():
        for rec in ("dedup", "copies"):
            vb = [x["verbatim"] for x in v[rec]]; F[f"mv_{rec}_{gname}"] = f"{vb[0]} and {vb[1]}"
            F[f"mvm_{rec}_{gname}"] = f"{st.mean(x['matched_mean'] for x in v[rec]):.1f}"
            F[f"mbpb_{rec}_{gname}"] = f"{st.mean(x['bpb'] for x in v[rec]):.2f}"
    for k, v in res["meas"].items():
        F[f"m_{k}_d"] = f"{st.mean(v['dedup']):.4f}"; F[f"m_{k}_c"] = f"{st.mean(v['copies']):.4f}"
        F[f"m_{k}_diff"] = f"{v['diff']:+.4f}"; F[f"m_{k}_pool"] = f"{v['pooled']:.4f}"
        if v["used"] is None: F[f"m_{k}_v"] = "biased contrast: no verdict"; continue
        F[f"m_{k}_used"] = f"{v['used']:.4f}"; F[f"m_{k}_z"] = f"{v['z']:.2f}"
        F[f"m_{k}_fav"] = "dedup" if (v["diff"] > 0) == k.startswith("bpb") else "copies"     # which set the gap's sign favours
        F[f"m_{k}_v"] = "cannot tell" if v["z"] < 3 else ("copies worse" if F[f"m_{k}_fav"] == "dedup" else "copies better")
top_work = os.path.expanduser("~/kb_data/data/l5/work/l5_top.json"); top_out = os.path.join(HERE, "out", "l5_top6.json")
if os.path.exists(top_work):        # the six most repeated texts: error and bot-check screens, no personal data (read by hand)
    T = json.load(open(top_work))
    json.dump([{"pages": t["pages"], "hosts": t["hosts"], "fates": t["fates"], "start": T["texts"][str(t["first_doc"])]["text"].replace("\ufeff", "[byte-order mark]")[:70]} for t in T["pool_top"][:6]], open(top_out, "w"), indent=1)
top6 = json.load(open(top_out))
memo_rows, example = None, None
if len(runs) == 4:
    exec(open(os.path.join(HERE, "l5_memo_prose.py")).read())     # writes the memo_* facts, memo_rows and example from res and runs
L5 = {"pool_top": top6, "fates": pool["fate_of_copies"], "rep": d, "stage": s, "det": det, "lines": {k: v for k, v in lines.items()}, "runs": res}
L5["walk"] = det["walk"]
L5["memo_rows"] = memo_rows if len(runs) == 4 else None
L5["example"] = example if len(runs) == 4 else None
F["read_min"] = "25 min, plus 8 in closed asides; Advanced and the other tabs: about 100 min"   # html_utils/audit_pages.mjs on the built page, Reading core (2026-12-28)
for k in ["memo_table", "memo_reading", "memo_main", "memo_main_reading", "memo_recap", "memo_fig_title", "sum_memo", "adv_runs", "read_min"]:
    F.setdefault(k, f"PENDING({k})")
json.dump(F, open(os.path.join(SRC, "data", "facts.json"), "w"), indent=0, ensure_ascii=False)
open(os.path.join(SRC, "parts", "26_js_l5_data.js"), "w").write("window.L5=" + json.dumps(L5, separators=(",", ":")) + ";\n")
print(len(F), "facts;", len(runs), "runs")
