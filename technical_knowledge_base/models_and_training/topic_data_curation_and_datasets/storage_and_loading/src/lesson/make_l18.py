"""Lesson 18: every number the Reading tab prints, from data/l18.json (written outside the repo by
~/kb_data/data/l18/scripts/collect.py from the measurements and sparrow runs). Writes data/facts.json (each @@key@@ of the
prose; build.sh fails on one left unfilled) and parts/40_js_l18_0data.js (window.L18, what the figures draw).
Exact decimals (half-up) so a rebuild on another Python prints the same digits. A run not finished yet is "pending"."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(H, "data", "l18.json")))


def r(x, nd):
    q = Decimal(1).scaleb(-nd) if nd else Decimal(1)
    return str(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def n(x):
    return f"{int(x):,}"


def pct(x, nd=1):
    return r(100 * x, nd) + "%"


def mb(b, nd=2):
    return r(b / 1e6, nd)


F = {}
f2, f20, P = D["formats_2k"], D["formats_20k"], D["pack"]
s2, s20 = f2["sizes"], f20["sizes"]
F.update(n2k=n(f2["n_docs"]), n20k=n(f20["n_docs"]))
for k, v in s2.items():
    F[f"{k}_2k"] = mb(v)
for k, v in s20.items():
    F[f"{k}_20k"] = mb(v)
F["zst_ratio_2k"] = r(s2["jsonl"] / s2["jsonl_zstd3"], 1)
F["pq_vs_jsonl_20k"] = pct((s20["jsonl_zstd3"] - s20["parquet_zstd3"]) / s20["jsonl_zstd3"])
F["tokfile_vs_zst_20k"] = r(s20["token_file_uint16"] / s20["jsonl_zstd3"], 2)
F["text_bytes_20k"] = mb(f20["text_bytes"]); F["sparrow_tok_20k"] = n(f20["sparrow_tokens"])
F["bytes_per_tok"] = r(f20["text_bytes"] / f20["sparrow_tokens"], 2)
F["jsonl_bytes_per_tok"] = r(s20["jsonl"] / f20["sparrow_tokens"], 2)
F["zst_bytes_per_tok"] = r(s20["jsonl_zstd3"] / f20["sparrow_tokens"], 2)
F["pq_bytes_per_tok"] = r(s20["parquet_zstd3"] / f20["sparrow_tokens"], 2)
F["arrow_bytes_per_tok"] = r(s20["arrow_uncompressed"] / f20["sparrow_tokens"], 2)
F["tok_bytes_per_tok"] = r((s20["token_file_uint16"] + s20["token_index_int64"]) / f20["sparrow_tokens"], 2)
zl = D["zstd_levels"]
for lv in ("1", "3", "9", "19"):
    F[f"zl{lv}_mb"] = mb(zl[lv]["bytes"]); F[f"zl{lv}_w"] = r(zl[lv]["write_s"], 3); F[f"zl{lv}_r"] = r(zl[lv]["read_s"], 3)
F["zl_wratio"] = n(round(zl["19"]["write_s"] / zl["3"]["write_s"])); F["zl_rratio"] = r(zl["19"]["read_s"] / zl["3"]["read_s"], 1)
t = {k: v["seconds"] for k, v in f20["read"].items()}
ms = lambda s, nd=1: r(1000 * s, nd)
F.update(t_jl_all=ms(t["jsonl_zstd_read_all_text"], 0), t_jl_cnt=ms(t["jsonl_zstd_count_score_over_0.9"], 0), t_jl_pick=ms(t["jsonl_zstd_fetch_200_random"], 0),
         t_pq_all=ms(t["parquet_read_text_column"], 0), t_pq_cnt=ms(t["parquet_count_score_over_0.9"], 1), t_pq_pick=ms(t["parquet_fetch_200_random"], 0),
         t_ar_open=ms(t["arrow_mmap_open"], 2), t_ar_pick=ms(t["arrow_mmap_fetch_200_random"], 1), t_tok_pick=ms(t["token_file_fetch_200_random_docs"], 2),
         t_tok_win=ms(t["token_file_3200_random_windows_1025"], 1),
         cnt_ratio=n(round(t["jsonl_zstd_count_score_over_0.9"] / t["parquet_count_score_over_0.9"])),
         pick_ratio_ar=n(round(t["parquet_fetch_200_random"] / t["arrow_mmap_fetch_200_random"])),
         n_score=n(f20["read"]["parquet_count_score_over_0.9"]["value"]))
c3 = f20["parquet_zstd3_columns"]
F["pq20_text_share"] = pct(c3["text"] / sum(c3.values()))
F["pq20_rg"] = n(f20["parquet_zstd3_row_groups"])
fw = f20["fineweb_file"]
F.update(fw_bytes_gb=r(fw["bytes"] / 1e9, 2), fw_rows=n(fw["rows"]), fw_rg=n(fw["row_groups"]), fw_rg_min=n(fw["rows_per_group_min"]),
         fw_rg_max=n(fw["rows_per_group_max"]), fw_footer=mb(fw["footer_bytes"]), fw_chunks=n(fw["row_groups"] * fw["columns"]),
         fw_text_share=pct(fw["column_bytes"]["text"] / sum(fw["column_bytes"].values())),
         fw_ls_mb=mb(fw["column_bytes"]["language_score"]), fw_ls_share=pct(fw["column_bytes"]["language_score"] / fw["bytes"], 2),
         fw_one_rows=n(fw["filter_one_warc"]["rows"]), fw_one_rg=n(fw["filter_one_warc"]["row_groups_whose_stats_allow_it"]))
tf = D["tokfile"]
F.update(tf_tokens=n(tf["tokens"]), tf_bytes=n(tf["bin_bytes"]), tf_idx=n(tf["idx_bytes"]), tf_docs=n(tf["docs"]),
         tf_bin_mb=mb(tf["bin_bytes"], 1), tf_idx_mb=mb(tf["idx_bytes"], 2), tf_tokens_m=r(tf["tokens"] / 1e6, 1),
         ex_n=n(tf["example"]["n"]), ex_start=n(tf["example"]["start"]), ex_end=n(tf["example"]["end"]))
assert tf["bin_bytes"] == 2 * tf["tokens"] and tf["idx_bytes"] == 8 * (tf["docs"] + 1)
q = f2["qwen3_uint16"]; qe = D["qwen_example"]
F.update(qw_vocab=n(q["vocab_size"]), qw_docs=n(q["docs_with_one_or_more"]), qw_of=n(q["docs"]), qw_big=n(q["tokens_ge_65536"]),
         qw_tokens=n(q["tokens"]), qw_share=pct(q["tokens_ge_65536"] / q["tokens"], 1), qw_doc_share=pct(q["docs_with_one_or_more"] / q["docs"], 0),
         qw_max=n(q["max_id"]), sp_max=n(q["sparrow_max_id"]), sp_vocab=n(q["sparrow_vocab"]),
         qx_text=qe["text"], qx_text16=qe["text_uint16"].replace('"', "&quot;"), qx_ids=", ".join(n(i) for i in qe["ids"]),
         qx_ids16=", ".join(n(i) for i in qe["ids_uint16"]), qx_doc_tok=n(qe["doc_tokens"]), qx_doc_big=n(qe["doc_tokens_ge"]))
F.update(pk_docs=n(P["documents"]), pk_med=n(P["doc_len_median"]), pk_mean=n(round(P["doc_len_mean"])), pk_long=pct(P["share_docs_longer_than_T"]),
         pk_long_tok=pct(P["share_tokens_in_docs_longer_than_T"]), pk_windows=n(P["windows"]), pk_positions=n(P["windows"] * P["T"]),
         pad_real=pct(P["pad"]["real_share"]), pad_waste=pct(1 - P["pad"]["real_share"]), pad_real_tok=n(P["pad"]["real_targets"]),
         pad_real_m=r(P["pad"]["real_targets"] / 1e6, 1), pad_docs=n(P["pad"]["documents_used"]),
         cc_docs_win=r(P["concat"]["docs_per_window_mean"], 2), cc_cross=pct(P["concat"]["cross_doc_pair_share"]),
         bf_real=pct(P["bestfit"]["real_share"], 2), bf_extra=n(P["bestfit"]["extra_windows_over_perfect"]), bf_made=n(P["bestfit"]["windows_made"]),
         bf_extra_pct=pct(P["bestfit"]["extra_windows_over_perfect"] / P["bestfit"]["windows_made"], 3), bf_items=n(P["bestfit"]["items"]),
         bf_real_m=r(P["bestfit"]["real_targets"] / 1e6, 1))
tp = D["twelve_pack"]
assert tp["lens"] == D["twelve"]["lens"]
F.update(tw_pad_win=n(tp["pad_windows"]), tw_pad_real=pct(tp["pad_real"]), tw_cc_win=n(tp["concat_windows"]), tw_cc_cut=n(tp["concat_cut_docs"]),
         tw_bf_win=n(tp["bestfit_windows"]), tw_bf_cut=n(tp["bestfit_cut_docs"]), run_cut=n(tp["run_boundaries_inside_doc"]), run_bound=n(tp["run_boundaries"]))
MG = json.load(open(os.path.join(H, "data", "meg_l18.json")))     # section 6's stepper, lesson/megatron_l18.py
assert MG["sizes"] == D["twelve"]["lens"]
fr = MG["first_reads"]; words = lambda ds: ", ".join(str(d + 1) for d in ds[:-1]) + (" and " if len(ds) > 1 else "") + str(ds[-1] + 1)
F.update(mg_docs=n(MG["D"]), mg_sum=n(sum(MG["sizes"])), mg_di=n(len(MG["document_index"])), mg_stream=n(MG["epochs"] * sum(MG["sizes"])),
         mg_ns=n(MG["num_samples"]), mg_q1=n(-(-MG["num_samples"] // 3)), mg_q2=n(-(-2 * MG["num_samples"] // 3)), mg_q1b=n(-(-MG["num_samples"] // 3) + 1), mg_q2b=n(-(-2 * MG["num_samples"] // 3) + 1), mg_tail=n(MG["tail"]),
         mg_r1=n(fr[0]["stream_sample"] + 1), mg_r1d=words(fr[0]["docs"]), mg_r1n=n(len(fr[0]["docs"])),
         mg_r2=n(fr[1]["stream_sample"] + 1), mg_r2d=words(fr[1]["docs"]),
         mg_nano=n(MG["nanogpt"]["samples"]), mg_nh=n(-(-MG["nanogpt"]["samples"] // 2)), mg_unseen=pct(MG["nanogpt"]["unseen_frac"]),
         mg_twice=pct(MG["nanogpt"]["twice_or_more_frac"]), mg_big=pct(MG["nanogpt_big"]["unseen_frac"]))
# section 6's worked lookup: run sample 1, from shuffle_index to token-file slices (labels counted from 1)
j = MG["shuffle_index"][0]; e1, e2 = MG["sample_index"][j], MG["sample_index"][j + 1]
dstart = [sum(MG["sizes"][:d]) for d in range(MG["D"])]          # each document's start in the stepper's token file
sl = []
for p_ in range(e1[0], e2[0] + 1):
    d = MG["document_index"][p_]; a_ = e1[1] if p_ == e1[0] else 0; b_ = e2[1] + 1 if p_ == e2[0] else MG["sizes"][d]
    sl.append((p_, d, a_, b_))
assert sum(b - a for _, _, a, b in sl) == MG["seq"] + 1
F["pk_short"] = pct(1 - P["share_docs_longer_than_T"]) if "share_docs_longer_than_T" in P else "pending"
F.update(lk_j=n(j + 1), lk_r1=n(j + 1), lk_r2=n(j + 2), lk_p1=n(e1[0] + 1), lk_o1=n(e1[1]), lk_p2=n(e2[0] + 1), lk_o2=n(e2[1]),
         lk_pos=", ".join(n(p_ + 1) for p_, _, _, _ in sl), lk_docs=", ".join(n(d + 1) for _, d, _, _ in sl),
         lk_slices="; ".join(f"document {d + 1}, positions {n(dstart[d] + a)} to {n(dstart[d] + b)} ({n(b - a)} ids)" for _, d, a, b in sl),
         lk_sum=" + ".join(n(b - a) for _, _, a, b in sl), lk_total=n(MG["seq"] + 1),
         mg_cut=n(MG["num_samples"] * MG["seq"]))
assert MG["tail"] == MG["epochs"] * sum(MG["sizes"]) - MG["num_samples"] * MG["seq"] - 1
def _der(k, d, a_, b_):
    L_ = MG["sizes"][d]
    if k == 0: return f"{n(L_)} &minus; {n(a_)} = {n(b_ - a_)} of document {d + 1}"
    if b_ == L_ and a_ == 0: return f"all {n(L_)} of document {d + 1}"
    return f"ids 0 to {n(b_ - 1)} = {n(b_)} of document {d + 1}"
F["lk_dlast"] = n(sl[-1][1] + 1)
F["lk_derive"] = "; ".join(_der(k, d, a_, b_) for k, (_, d, a_, b_) in enumerate(sl))
F.update(ar_di=" ".join(str(x + 1) for x in MG["document_index"]),
         ar_si=" ".join(f"({p_ + 1}, {n(o)})" for p_, o in MG["sample_index"]), ar_nb=n(len(MG["sample_index"])),
         ar_sh=" ".join(str(x + 1) for x in MG["shuffle_index"]),
         lk_starts=", ".join(n(dstart[d]) for _, d, _, _ in sl), mg_read=n(MG["num_samples"] * MG["seq"] + 1))
tw = D["twelve"]; F["tw_long"] = n(max(tw["lens"])); F["tw_min"] = n(min(tw["lens"])); F["tw_sum"] = n(sum(tw["lens"]))
win = D["window"]; c = win["segment_lengths"]; Tw = sum(c); assert Tw == 1024
F["win_cross"] = pct(1 - sum(x * (x + 1) // 2 for x in c) / (Tw * (Tw + 1) // 2)); F["win_row"] = n(win["row"] + 1)
F["win_a"], F["win_b"], F["win_c"] = (n(x) for x in c)
F["win_segs"] = ", ".join(n(x) for x in win["segment_lengths"])
# runs: arms a, b, c, d
FLOOR = {"bpb_c4_domains": 0.0114, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053,
         "bpb_wikipedia": 0.0139, "bpb_fineweb_edu": 0.0102}
runs = {a: [v for v in x.values() if v] for a, x in D["runs"].items()}
need = {"a": 2, "b": 3, "c": 2, "d": 2}
done = all(len(runs[a]) >= need[a] for a in need)
F["runs_done"] = "yes" if done else "pending"
mean = lambda xs: sum(xs) / len(xs)
def sd(xs):
    if len(xs) < 2: return None
    m = mean(xs); return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5
res = {}
for a in "abcd":
    for k in FLOOR:
        xs = [v["final"][k] for v in runs[a]]
        if xs:
            res[(a, k)] = xs
            F[f"{a}_{k}"] = r(mean(xs), 3 if k.startswith("bpb") else 3)
            F[f"{a}_{k}_seeds"] = ", ".join(r(x, 3 if k.startswith("bpb") else 3) for x in xs)
        else:
            F[f"{a}_{k}"] = "pending"; F[f"{a}_{k}_seeds"] = "pending"
def verdict(a1, a2, k):
    if (a1, k) not in res or (a2, k) not in res: return None
    x, y = res[(a1, k)], res[(a2, k)]
    # lesson 2's pooled spread: each arm's variance weighted by its seeds minus 1
    ws = [(len(v) - 1, sd(v)) for v in (x, y) if sd(v) is not None]
    pooled = (sum(w * s * s for w, s in ws) / sum(w for w, _ in ws)) ** 0.5 if ws else 0.0
    spread = max(pooled, FLOOR[k]); gap = mean(y) - mean(x)
    return {"gap": gap, "spread": spread, "n": abs(gap) / spread, "pooled": pooled}
V = {}
for pair in (("b", "a"), ("b", "c"), ("c", "d"), ("b", "d")):
    for k in FLOOR:
        v = verdict(pair[0], pair[1], k)
        key = f"v_{pair[0]}{pair[1]}_{k}"
        if v:
            V[key] = v; F[key + "_n"] = r(v["n"], 1); F[key + "_gap"] = r(v["gap"], 4 if k.startswith("bpb") else 4)
            F[key + "_sp"] = r(v["spread"], 4)
        else:
            F[key + "_n"] = F[key + "_gap"] = F[key + "_sp"] = "pending"
B = D.get("bench") or {}
for pk in ("concat", "docmask", "pad", "bestfit"):
    if pk in B:
        sps = B[pk]["median_s_per_step"]; F[f"bench_{pk}_ms"] = r(1000 * sps, 0)
        F[f"bench_{pk}_ktok"] = n(round(B[pk]["real_share"] * 32 * 1024 / sps / 1000))
    else:
        F[f"bench_{pk}_ms"] = F[f"bench_{pk}_ktok"] = "pending"
# verdict sentences, written from the numbers (the rule: a gap counts only beyond 3 spreads)
NAME = {"a": "padding (a)", "b": "concatenation with the causal mask (b)", "c": "concatenation with the document mask (c)", "d": "best-fit packing with the document mask (d)"}
MET = [("bpb_c4_domains", "C4 bits per byte", True), ("hellaswag_acc", "HellaSwag", False), ("arc_easy_acc", "ARC-Easy", False),
       ("piqa_acc", "PIQA", False), ("sciq_acc", "SciQ", False)]
sg = lambda x, d: ("+" if x >= 0 else "&minus;") + r(abs(x), d)
def say(a1, a2):
    v = V.get(f"v_{a1}{a2}_bpb_c4_domains")
    if not v: return None
    lower = v["gap"] < 0
    if v["n"] < 3: word = "cannot tell"
    else: word = f"({a2}) " + ("better" if lower else "worse")
    tail = ""
    if v["n"] >= 3 and v["pooled"] > 2 * FLOOR["bpb_c4_domains"]:     # the seeds, not the reference floor, set the spread
        word += ", a weak verdict"
    t = (f"<li><b>({a2}) against ({a1})</b>: C4 bits per byte {r(mean(res[(a2, 'bpb_c4_domains')]), 3)} against "
         f"{r(mean(res[(a1, 'bpb_c4_domains')]), 3)}, gap {sg(v['gap'], 4)}, {r(v['n'], 1)} spreads of {r(v['spread'], 4)}: <b>{word}</b>{tail}.")
    tests = []
    for k, lab, _ in MET[1:]:
        w = V.get(f"v_{a1}{a2}_{k}")
        if w: tests.append(f"{lab} {'+' if w['gap'] >= 0 else '&minus;'}{r(abs(w['gap']) * 100, 1)} points ({r(w['n'], 1)} spreads)")
    beyond = sum(1 for k, _, _ in MET[1:] if V.get(f"v_{a1}{a2}_{k}") and V[f"v_{a1}{a2}_{k}"]["n"] >= 3)
    t += "</li>"
    TESTS.append(f"<li>{NAME[a2].split(' (')[0][0].upper() + NAME[a2].split(' (')[0][1:]} against {NAME[a1].split(' (')[0]}: {'; '.join(tests)}; {beyond} of 4 beyond 3 spreads.</li>")
    return t
TESTS = []
items = [x for x in (say("b", "a"), say("b", "c"), say("c", "d")) if x]
extra = say("b", "d")
if items:
    F["verdict_text"] = "<ul class=\"l18-verd\">" + "".join(items) + "</ul><details class=\"l18-why\"><summary>(d) against (b), and the four tests, comparison by comparison</summary><ul>" + (extra or "") + "</ul><ul>" + "".join(TESTS) + "</ul><p>Accuracy points, the second rule against the first; chance: HellaSwag 0.25, ARC-Easy 0.25, PIQA 0.5, SciQ 0.25.</p></details>" + ("" if done else "<p class=\"mute\">Some arms are still running; their rows say pending.</p>")
else:
    F["verdict_text"] = "<p class=\"mute\">The runs of arms (a), (c) and (d) are queued on a shared card; the verdicts will be written here from their numbers.</p>"
def short(a1, a2):
    v = V.get(f"v_{a1}{a2}_bpb_c4_domains")
    if not v: return f"{NAME[a2].split(' (')[0]}: pending"
    weak = v["n"] >= 3 and v["pooled"] > 2 * FLOOR["bpb_c4_domains"]
    return f"({a2}) {sg(v['gap'], 3)} (" + ("cannot tell" if v["n"] < 3 else f"{r(v['n'], 1)} spreads" + (", weak" if weak else "")) + ")"
_v = V.get("v_cd_bpb_c4_domains")
F["recap_text"] = ("C4 bits per byte at the same compute: (d) against (c) "
                   + (f"{sg(_v['gap'], 3)} ({r(_v['n'], 1)} spreads)" if _v else "pending")
                   + "; against (b): " + "; ".join(short("b", x) for x in "acd")
                   + " ((b) ran on another script and kernel).")
six = D["six"]; F["six_cut"] = "0.96"; F["six_rg2_max"] = r(max(x["score"] for x in six[3:]), 3); F["six_rg1_max"] = r(max(x["score"] for x in six[:3]), 3)
assert max(x["score"] for x in six[3:]) < 0.96 < max(x["score"] for x in six[:3])
fig = {"six": [x["score"] for x in six], "zl": zl, "s2": s2, "s20": s20, "t20": t, "fw": fw, "tok_example": tf["example"], "idx_first": tf["idx_first"], "twelve": tw, "tp": tp, "window": win,
       "qwen": qe, "pack": P, "runs": D["runs"], "bench": B, "verdicts": V, "floor": FLOOR}
cc = D.get("copy_check") or {}
F["copy_diff"] = r(cc["max_abs_diff"], 4) if cc.get("max_abs_diff") is not None else "pending"
F["copy_flex"] = ("it ran" if cc.get("docmask_bench_ran") else "pending")
def gapn(k):
    v = V.get(k)
    return (r(abs(v["gap"]), 3), r(v["n"], 1)) if v else ("pending", "pending")
F["dc_gap"], F["dc_n"] = gapn("v_cd_bpb_c4_domains"); F["bc_gap"], F["bc_n"] = gapn("v_bc_bpb_c4_domains")
F["ba_gap"], F["ba_n"] = gapn("v_ba_bpb_c4_domains")
pb = res.get(("b", "bpb_c4_domains")); F["pad_sep"] = r(min(res[("a", "bpb_c4_domains")]) - max(pb), 3) if pb and ("a", "bpb_c4_domains") in res else "pending"
pa = res.get(("a", "bpb_c4_domains")); F["pad_seed_diff"] = r(abs(pa[0] - pa[1]), 3) if pa and len(pa) == 2 else "pending"
F["pad_more"] = pct(1 / P["pad"]["real_share"] - 1)
json.dump(F, open(os.path.join(H, "data", "facts.json"), "w"), indent=0, ensure_ascii=False, sort_keys=True)
with open(os.path.join(H, "parts", "40_js_l18_0data.js"), "w") as f:
    f.write("// written by src/lesson/make_l18.py from src/data/l18.json; do not edit by hand\nwindow.L18=" + json.dumps(fig, ensure_ascii=False) + ";\n")
print(len(F), "facts;", "runs done" if done else "runs pending")
