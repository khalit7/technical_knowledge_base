"""Lesson 14: turn src/data/l14_runs.json (collect_l14.py) and the older page's data/facts.json into
data/facts_all.json (every @@key@@ of the prose; build.sh fails on one left unfilled) and parts/26_js_l14_data.js
(window.L14, for the figures). A value whose run has not landed yet is written PENDING(key), so the build shows it.
Verdicts follow the course's rule: a difference counts when it is at least 3 spreads, the spread being the pooled seed
spread of the two recipes (each recipe's squared spread weighted by its seeds minus one) but never less than the
reference spread of FineWeb rows' three seeds for that measure (lesson 2; world runs fineweb_s0..s2).
usage (from src/): python3 lesson/make_l14.py
"""
import json, math, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
R = json.load(open(os.path.join(SRC, "data", "l14_runs.json")))
OLD = json.load(open(os.path.join(SRC, "data", "facts.json")))
SY = json.load(open(os.path.join(SRC, "data", "syn_data.json")))
F = dict(OLD); L14 = {}
f = lambda x: f"{x:,}"
pct = lambda x, d=1: f"{100*x:.{d}f}%"

def sci(x, d=2):
    e = int(math.floor(math.log10(abs(x)))); m = x / 10 ** e
    return f"{m:.{d}f} &times; 10<sup>{e}</sup>"

# ---------- the pool ----------
P = R["pool"]
F.update(pool_docs=f(P["docs"]), pool_tok_m=f"{P['tokens']/1e6:.1f}M", pool_reads=f"{P['epochs_at_B']:.0f}", pool_segs=f(P["segments"]),
         seg_mean=f"{P['words_per_segment']['mean']:.0f}", a_reads=f"{P['epochs_at_B']:.0f}")
L14["pool"] = P
# old diversity samples (the older page's measure_sets.py)
sets = {s["key"]: s for s in SY["sets"]}
F.update(ka_open10=pct(sets["cosmo_khan"]["openings_top10_share"], 0), wh_open10=pct(sets["cosmo_wikihow"]["openings_top10_share"], 0))

# ---------- generation ----------
gl = R.get("gen_log", [])
def gsum(style):
    rows = [g for g in gl if g["style"] == style]
    if not rows: return None
    shards = {g["shard"]: g for g in rows}            # a shard is written once; keep the last record per shard
    rows = list(shards.values())
    return dict(shards=len(rows), segments=sum(g["segments"] for g in rows), out_tokens=sum(g["out_tokens"] for g in rows),
                in_tokens=sum(g["in_tokens"] for g in rows), cut=sum(g["cut_at_limit"] for g in rows),
                seconds=sum(g["seconds"] for g in rows))
G = {s: gsum(s) for s in ("medium", "qa")}
L14["gen"] = G
mm, mt = R.get("mix_med"), R.get("mix_two")
if mm:
    cm = mm["medium"]
    F.update(gen_med_pre=f"{f(cm['preamble_removed'])} of {f(cm['segments'])}", gen_med_cut=f(cm["cut_at_limit"]))
lo = R.get("leftover")
if lo:
    F.update(gen_med_left=f"{f(lo['meta_first_line'])} of the {f(lo['segments_kept'])} kept", gen_med_left_pct=pct(lo['meta_first_line'] / lo['segments_kept']),
             gen_med_left_ann=f(lo['announcement_missed']), gen_med_left_sum=f(lo['summary_instead']))
NK = R.get("num_kept")
if NK:
    F.update(our_med_num=pct(NK["styles"]["medium"]["num_kept_kept_segments"]), our_qa_num=pct(NK["styles"]["qa"]["num_kept_kept_segments"]),
             our_med_len=f"{NK['styles']['medium']['len_ratio']:.2f}")
    L14["num_kept"] = NK
QX = R.get("qa_extra")
if QX:
    qm, qn = QX["qa_meta"], QX["qa_notag"]
    F.update(qa_meta=f"{f(qm['meta_first_line'])} of the {f(qm['segments_kept'])} kept", qa_nt_open10=pct(qn["openings_top10_share"]),
             qa_nt_top=f"\"{qn['openings_top3'][0][0]}\" on {qn['openings_top3'][0][1]} of 1,000", qa_nt_d2=f"{qn['distinct2']:.3f}")
    sp = QX["pooled_spreads_3recipes"]
    F.update(sp_c4_ours=f"{sp['bpb_c4_domains']['pooled_per_run']:.4f}", sp_fwh_ours=f"{sp['bpb_fw_heldout']['pooled_per_run']:.4f}")
    L14["qa_extra"] = QX
if mt:
    F.update(gen_qa_cut=f(mt["qa"]["cut_at_limit"]))
N, D, NR = 60_060_800, 159_973_376, 1.54e9
F["flops_train"] = sci(6 * N * D)
F["flops_r0"] = f"{6*N*D:.3g}"; F["flops_r05"] = f"{6*N*D + 4*NR*0.5*D:.3g}"; F["flops_r05_ratio"] = f"{4*NR*0.5*D/(6*N*D):.1f}"
if G["medium"] and G["qa"] and G["medium"]["segments"] == P["segments"] and G["qa"]["segments"] == P["segments"]:
    tm = G["medium"]["in_tokens"] + G["medium"]["out_tokens"]; tq = G["qa"]["in_tokens"] + G["qa"]["out_tokens"]
    F.update(gen_tok_all=f(tm + tq), gen_tok_med=f(tm), gen_tok_qa=f(tq), flops_gen=sci(2 * NR * (tm + tq)),
             flops_ratio=f"{2*NR*(tm+tq)/(6*N*D):.1f}")
    F["flops_med_ratio"] = f"{2*NR*tm/(6*N*D):.1f}"
    L14["flops"] = dict(train=6 * N * D, gen_med=2 * NR * tm, gen_qa=2 * NR * tq)
    rows = "".join(f"<tr><td>{n}</td><td class='n'>{f(g['segments'])}</td><td class='n'>{f(g['in_tokens'])}</td><td class='n'>{f(g['out_tokens'])}</td>"
                   f"<td class='n'>{f(g['cut'])}</td><td class='n'>{g['seconds']/60:.0f}</td><td class='n'>{g['out_tokens']/g['seconds']:,.0f}</td></tr>"
                   for n, g in (("Medium", G["medium"]), ("Q/A", G["qa"])))
    F["gen_table"] = ("<div class='tw'><table class='l14-t'><tr><th>Pass</th><th class='n'>Segments</th><th class='n'>Tokens read (prompts)</th>"
                      "<th class='n'>Tokens written</th><th class='n'>Reached the 1,024 cap (dropped)</th><th class='n'>GPU minutes</th><th class='n'>Tokens written a second</th></tr>"
                      + rows + "</table></div><p class='small'>Counts in the generator's own tokenizer (Qwen2.5), from <code>rephrase.py</code>'s log; minutes are "
                      "generation time only (model loading, about a minute a hold, not counted).</p>")

# ---------- mixes ----------
B = 4882 * 32 * 1024
if mm:
    F.update(b_reads=f"{mm['passes_at_160M']:.1f}", b_share=f"{mm['synthetic_share']:.2f}")
    L14["mix_med"] = mm
if mt and mt.get("match_with_b"):
    mw = mt["match_with_b"]
    F["adv_match"] = (f"real reads {mw['real_reads_b']:.2f} in (b) and {mw['real_reads_c']:.2f} in (c), synthetic share {mw['share_b']:.3f} and {mw['share_c']:.3f}; "
                      f"{100*mt['qa'].get('share_of_pages_used', 1):.1f}% of pages keep their Q/A rewrite in (c)")
if mt:
    F.update(c_reads=f"{mt['real_reads']:.1f}", c_syn_reads=f"{mt['passes_at_160M']:.1f}", c_share=f"{mt['synthetic_share']:.2f}")
    L14["mix_two"] = mt
if mm and mt:
    F.update(med_nodoc=f(P["docs"] - mm["medium"]["documents"]), qa_nodoc=f(P["docs"] - mt["qa"]["documents"]),
             qa_used_docs=f(mt["qa"]["documents_used"]), qa_docs=f(mt["qa"]["documents"]))
if mm and mt:
    PM = P["tokens"]; MM = mm["medium"]["sparrow_tokens"]; QU = mt["qa"]["sparrow_tokens_used"]
    F.update(pool_m=f"{PM/1e6:.1f}M", med_m=f"{MM/1e6:.1f}M", b_pass_m=f"{mm['tokens']/1e6:.1f}M", qa_used_m=f"{QU/1e6:.1f}M",
             c_pass_m=f"{mt['tokens']/1e6:.1f}M", qa_used_pct=pct(mt["qa"]["share_of_pages_used"]), pool2_m=f"{2*PM/1e6:.1f}M")
if mm and mt:
    F["adv_mix"] = (f"real pool {f(P['tokens'])} tokens; Medium rewrite {f(mm['medium']['sparrow_tokens'])} tokens in sparrow's tokenizer "
                    f"({mm['medium']['sparrow_tokens']/P['tokens']:.2f} of the pool), {f(mm['medium']['documents'])} pages; Q/A rewrite "
                    f"{f(mt['qa']['sparrow_tokens'])} tokens ({mt['qa']['sparrow_tokens']/P['tokens']:.2f}), {f(mt['qa']['documents'])} pages. "
                    f"Recipe (b) holds {f(mm['tokens'])} tokens per pass and is read {mm['passes_at_160M']:.2f} times; recipe (c) holds "
                    f"{f(mt['tokens'])} and is read {mt['passes_at_160M']:.2f} times (its real pages, listed twice, {mt['real_reads']:.2f} times).")

# ---------- held-out FineWeb rows ----------
F["fwh_docs"] = "1,003"

# ---------- runs and verdicts ----------
REF = dict(bpb_c4_domains=0.0114, hellaswag_acc=0.0015, arc_easy_acc=0.0041, piqa_acc=0.0033, sciq_acc=0.0053,
           bpb_wikipedia=0.0139, bpb_fineweb_edu=0.0102)
CH = dict(hellaswag_acc=0.25, arc_easy_acc=0.25, piqa_acc=0.5, sciq_acc=0.25)
runs = dict(R["runs"])
def arm(prefix): return [v for k, v in sorted(runs.items()) if k.startswith(prefix + "_s") and v]
ARMS = {"a": arm("l14_real"), "b": arm("l14_med"), "c": arm("l14_two")}
L14["runs"] = {k: v for k, v in runs.items()}
def sd(xs): return st.stdev(xs) if len(xs) > 1 else None
def verdict(m, A, Bs, floor=None):
    xa, xb = [r[m] for r in A], [r[m] for r in Bs]
    w = (len(xa) - 1) + (len(xb) - 1)
    pooled = math.sqrt(((len(xa) - 1) * (sd(xa) or 0) ** 2 + (len(xb) - 1) * (sd(xb) or 0) ** 2) / w) if w > 0 else 0.0
    fl = REF.get(m) if floor is None else floor
    used = max(pooled, fl) if fl else pooled
    diff = st.mean(xb) - st.mean(xa)
    k = abs(diff) / used if used else float("inf")
    # "marginal" (course ruling 2026-12-31): a verdict that would fall under 3 spreads if the pooled spread were at the top
    # of its 95% range (chi-squared, w degrees of freedom); a verdict on the floor gets no band (the floor is the conservative side)
    Q025 = {1: 0.000982, 2: 0.05064, 3: 0.2158, 4: 0.4844}
    top = pooled * math.sqrt(w / Q025[w]) if w in Q025 else None
    on_floor = fl is not None and fl >= pooled
    marginal = bool(k >= 3 and not on_floor and top is not None and abs(diff) / max(top, fl or 0) < 3)
    return dict(a=st.mean(xa), b=st.mean(xb), diff=diff, pooled=pooled, used=used, k=k, n_a=len(xa), n_b=len(xb),
                tell=k >= 3, on_floor=on_floor, top=top, marginal=marginal)
L14["verdicts"] = {}
MEAS = ["bpb_c4_domains", "bpb_fw_heldout", "bpb_wikipedia", "bpb_fineweb_edu", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc"]
if ARMS["a"] and ARMS["b"]:
    # held-out FineWeb rows have no reference spread from FineWeb's 3 seeds (only fineweb_s0 was measured on it);
    # its floor is the C4 floor (0.0114), the closest web reference set, said so on the page
    for pair in (("a", "b"), ("b", "c"), ("a", "c")):
        if ARMS[pair[0]] and ARMS[pair[1]]:
            L14["verdicts"]["".join(pair)] = {m: verdict(m, ARMS[pair[0]], ARMS[pair[1]], 0.0114 if m == "bpb_fw_heldout" else None) for m in MEAS
                                               if all(m in r for r in ARMS[pair[0]] + ARMS[pair[1]])}
MAIN = ["bpb_c4_domains", "bpb_fw_heldout", "bpb_wikipedia", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc"]   # the Reading tab's tables
NAMES = {"bpb_c4_domains": "C4 bits per byte", "bpb_fw_heldout": "held-out FineWeb rows, bits per byte", "bpb_wikipedia": "Wikipedia bits per byte", "bpb_fineweb_edu": "FineWeb-Edu bits per byte", "hellaswag_acc": "HellaSwag accuracy",
         "arc_easy_acc": "ARC-Easy accuracy", "piqa_acc": "PIQA accuracy", "sciq_acc": "SciQ accuracy"}
def cell(xs, m, d=4):
    if not xs: return "PENDING"
    v = [r[m] for r in xs]
    return f"{st.mean(v):.{d}f}" + (f" <span class='mute'>({', '.join(f'{x:.{d}f}' for x in v)})</span>" if len(v) > 1 else "")
if any(ARMS.values()):
    hdr = "<tr><th>Recipe</th><th class='n'>Training seeds</th>" + "".join(
        f"<th class='n'>{NAMES[m]}{'' if m not in CH else f' (chance {CH[m]})'}</th>" for m in MAIN) + "</tr>"
    lab = {"a": "(a) real only", "b": "(b) real + Medium", "c": "(c) real + Medium + Q/A"}
    body = "".join(f"<tr><td>{lab[k]}</td><td class='n'>{len(v)}</td>" + "".join(f"<td class='n'>{cell(v, m, 4 if m.startswith('bpb') else 3)}</td>" for m in MAIN) + "</tr>"
                   for k, v in ARMS.items())
    F["res_table"] = "<div class='tw'><table class='l14-t'>" + hdr + body + "</table></div><p class='small'>Means over training seeds after 160M tokens; each training seed's value in brackets. Bits per byte: lower is better.</p>"
    PN = {"ab": "(b) against (a)", "bc": "(c) against (b)", "ac": "(c) against (a)"}
    vrows = ""
    for pk, V in L14["verdicts"].items():
        for m, v in V.items():
            if m not in MAIN: continue
            better = (v["diff"] < 0) if m.startswith("bpb") else (v["diff"] > 0)
            word = (("better" if better else "worse") + (", marginal" if v["marginal"] else "")) if v["tell"] else "cannot tell"
            src = "floor" if v["on_floor"] else "pooled"
            vrows += (f"<tr><td>{PN[pk]}</td><td>{NAMES[m]}</td><td class='n'>{v['diff']:+.4f}</td><td class='n'>{v['used']:.4f} ({src})</td>"
                      f"<td class='n'>{v['k']:.1f}</td><td>{word}</td></tr>")
    F["res_verdicts"] = ("<div class='tw'><table class='l14-t'><tr><th>Comparison</th><th>Measure</th><th class='n'>Difference</th><th class='n'>Spread used</th>"
                         "<th class='n'>Spreads</th><th>Verdict</th></tr>" + vrows + "</table></div><p class='small'>Spread used: the pooled training-seed spread of the two recipes, "
                         "or the measure's reference spread (floor) when that is larger. A verdict needs 3 spreads. Differences are between means of 2 training seeds per recipe. "
                         "Marginal: a verdict on a pooled spread that would fall under 3 spreads if the true spread were as large as its 95% range allows. With so few training seeds a measured spread can be well under the true one; its 95% range is how large the true spread could plausibly be, given what we measured. We compute the top of that range from the chi-square distribution: the measured pooled spread times the square root of w divided by the 2.5% point of a chi-square with w degrees of freedom, where w = 2 for 2 + 2 training seeds (one per recipe), a factor of 6.3. A verdict on the floor is not marked.</p>"
                         "<p class='small'>SciQ, (c) against (a): 0.062 lower, 11.7 floor spreads. Both of (c)'s training runs scored exactly 0.522, so (c)'s own spread looks small by chance. The verdict \"worse\" stands on the floor; on the larger pooled spread of (b) and (c), 0.0140, it would be 4.4 spreads and marginal. "
                         "Held-out FineWeb rows have no reference spread of their own; we borrow C4's floor, 0.0114 (see the noise rule).</p>") if vrows else "PENDING(res_verdicts)"
    ex = ["hellaswag_pc", "arc_easy_pc", "piqa_pc", "sciq_pc"]
    rows = "".join(f"<tr><td>{k}</td>" + "".join(f"<td class='n'>{v.get(m, float('nan')):.4f}</td>" for m in MEAS + ex) + f"<td class='n'>{v.get('epochs')}</td></tr>"
                   for k, v in sorted(runs.items()) if v)
    F["adv_runs"] = ("<div class='tw'><table class='l14-t'><tr><th>Run</th>" + "".join(f"<th class='n'>{m}</th>" for m in MEAS + ex) + "<th class='n'>passes</th></tr>"
                     + rows + "</table></div>")
# lesson 11's arm (the same pool read 8 times, seed 0) and FineWeb rows read once
w = [v for v in R["world_fineweb"].values() if v]
if R.get("l11_e8_s0") and w:
    e8 = R["l11_e8_s0"]["bpb_c4_domains"]; fw = st.mean(v["bpb_c4_domains"] for v in w)
    F["l11_story"] = (f"after 160M tokens sparrow reached {e8:.3f} bits per byte on C4, against {fw:.3f} for 160M tokens of different FineWeb rows "
                      f"(mean of 3 seeds), {(e8-fw)/0.0114:.1f} reference seed spreads worse.")
    L14["l11"] = dict(e8=e8, fresh=fw)

# ---------- diversity ----------
dv = R.get("diversity")
if dv:
    S = dv["sets"]; L14["div"] = S
    lab = {"real": "real pool pages", "medium": "their Medium rewrites", "qa": "their Q/A rewrites, tags kept", "qa_nt": "their Q/A rewrites, every \"Question:\" and \"Answer:\" tag removed"}
    S = dict(S)
    if R.get("qa_extra"): S["qa_nt"] = R["qa_extra"]["qa_notag"]
    F["div_table"] = ("<table class='l14-t'><tr><th>Set (the same 1,000 pages)</th><th class='n'>Ten commonest openings cover</th><th>Commonest opening (documents of 1,000)</th>"
                      "<th class='n'>Distinct-2</th><th class='n'>Near duplicates removed (lesson 6)</th><th class='n'>Median words per page</th></tr>" + "".join(
        f"<tr><td>{lab[k]}</td><td class='n'>{pct(s['openings_top10_share'])}</td><td>\"{s['openings_top3'][0][0]}\": {s['openings_top3'][0][1]}</td>"
        f"<td class='n'>{s['distinct2']:.3f}</td><td class='n'>{pct(s['neardup_share'])}</td><td class='n'>{f(s['words_median'])}</td></tr>" for k, s in S.items()) + "</table>")

# ---------- example ----------
if R.get("example"): L14["example"] = R["example"]

# ---------- prose that depends on results (written after reading them; see lesson_plan.md) ----------
STORY = os.path.join(HERE, "stories.json")
if os.path.exists(STORY):
    for k, v in json.load(open(STORY)).items(): F[k] = v.replace("@@QA_NT_OPEN@@", F.get("qa_nt_open10", "?")).replace("@@QA_NT_D2@@", F.get("qa_nt_d2", "?")) if isinstance(v, str) else v
F["read_min"] = F.get("read_min_measured", "PENDING(read_min)")
for k in ["qa_meta", "qa_nt_open10", "qa_nt_top", "qa_nt_d2", "sp_c4_ours", "sp_fwh_ours", "gen_med_left", "gen_med_left_pct", "gen_med_left_ann", "gen_med_left_sum", "l11_story", "gen_med_pre", "gen_med_cut", "gen_qa_cut", "b_reads", "b_share", "c_reads", "c_syn_reads", "c_share", "res_story", "res_table",
          "res_slogan", "res_why", "recap_wall", "div_story", "div_table", "metric_story", "gen_tok_all", "flops_gen", "flops_ratio", "gen_tok_med",
          "gen_tok_qa", "sum_wall", "sum_div", "gen_table", "adv_runs", "adv_contrast", "adv_mix", "adv_match", "res_verdicts"]:
    F.setdefault(k, f"PENDING({k})")
json.dump(F, open(os.path.join(SRC, "data", "facts_all.json"), "w"), indent=0, ensure_ascii=False)
open(os.path.join(SRC, "parts", "26_js_l14_data.js"), "w").write("window.L14=" + json.dumps(L14, separators=(",", ":"), ensure_ascii=True) + ";\n")
print("facts", len(F), "pending", sorted(k for k, v in F.items() if str(v).startswith("PENDING")))
