"""Lesson 11's numbers: every number the Reading tab's text and figures use that comes from sparrow's world, this lesson's
runs or a formula. Writes src/data/l11_data.json (window.MS, embedded by build.sh) and src/data/l11_facts.json (prose
numbers, filled into the parts as @@key@@ by build.sh; a missing key is reported by the build).
Reads (outside the repo): the lesson's work folder (sources.json, subsets.json, fineweb_s0_heldout.json, w/runs/*/result.json,
w/refs/fw_heldout.parquet) and the world's runs (runs/fineweb_s0..s2/result.json). Runs that have not finished are listed
under "pending". Run with the world's venv:  ~/kb_data/data/world/venv/bin/python -B src/runs/make_data.py"""
import json, math, os, sys
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
WK = os.path.expanduser("~/kb_data/data/l11"); WORLD = os.path.expanduser("~/kb_data/data/world")
WD = os.path.normpath(os.path.join(SRC, "..", "..", "src", "world"))
sys.path.insert(0, WD)


def r(x, d):
    """Half-up rounding to d decimals, as text (exact, not float round)."""
    q = Decimal(1).scaleb(-d) if d > 0 else Decimal(1)
    return str(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


def c(n):
    return f"{int(n):,}"


B = 4882 * 32 * 1024                 # tokens one run reads (159,973,376)
RS = 15.387756                       # Muennighoff et al. R_D* (App. A)
eff = lambda E: 1 + RS * (1 - math.exp(-(E - 1) / RS))          # D'/U at E epochs
F, out = {}, {"pending": []}

# ---- sources inside FineWeb rows (sources_in_pool.py)
S = json.load(open(f"{WK}/work/sources.json"))
T = S["total_tokens"]; out["sources"] = S["groups"]; out["total_tokens"] = T; out["total_pages"] = S["total_pages"]
F["fw_tokens"] = c(T); F["fw_pages"] = c(S["total_pages"]); F["fw_tokens_m"] = r(T / 1e6, 1)
nat_ep = B / T; F["nat_epochs"] = r(nat_ep, 2)
NM = {"wikipedia": "wiki", "code_qa": "code", "papers": "pap", "books_lit": "book", "other web": "web"}
for g, k in NM.items():
    G = S["groups"][g]
    F[f"src_{k}_pages"] = c(G["pages"]); F[f"src_{k}_tok"] = c(G["tokens"])
    F[f"src_{k}_share"] = r(100 * G["share"], 3 if G["share"] < 0.001 else 2)
    F[f"src_{k}_read160"] = c(round(G["tokens"] * nat_ep))
    F[f"src_{k}_ep5"] = r(0.05 * B / G["tokens"], 1)
F["src_wiki_share4"] = r(100 * S["groups"]["wikipedia"]["share"], 4)
F["budget"] = c(B)

# ---- Muennighoff's effective data
out["muennighoff"] = {"R_star": RS, "table": {E: eff(E) for E in (1, 2, 3, 4, 8, 15, 16, 32, 39, 40, 64)}}
for E in (2, 4, 8, 16, 32, 64):
    F[f"dp_{E}"] = r(eff(E), 2); F[f"dpv_{E}"] = r(100 * eff(E) / E, 0)
F["dp_slab16"] = r(eff(16) - eff(15), 2); F["dp_slab2"] = r(eff(2) - eff(1), 2); F["dp_slab4"] = r(eff(4) - eff(3), 2)
F["dp_slab40"] = r(eff(40) - eff(39), 3); F["dp_ceiling"] = r(1 + RS, 2); F["dp_slope40"] = r(math.exp(-39 / RS), 3)
F["dp_2to4"] = r(eff(4) / eff(2), 2)

# ---- the repetition experiment: arms, sizes, D'
SUB = json.load(open(f"{WK}/work/subsets.json"))
arms = [{"k": 1, "tokens": None, "docs": None, "epochs": round(B / T, 3), "runs": ["fineweb_s0", "fineweb_s1", "fineweb_s2"]}]
for k in (2, 4, 8, 16):
    s = SUB["subsets"][f"l11_e{k}"]
    arms.append({"k": k, "tokens": s["tokens"], "docs": s["docs"], "epochs": s["epochs_at_B"],
                 "runs": [f"l11_e{k}_s0"] + ([f"l11_e{k}_s1"] if k == 16 else [])})
for a in arms:
    E = (B + 1) / a["tokens"] if a["tokens"] else 1.0
    a["dprime"] = (a["tokens"] or B) * eff(E) if a["tokens"] else B
    a["value"] = a["dprime"] / B
    if a["tokens"]:
        F[f"arm{a['k']}_tok"] = c(a["tokens"]); F[f"arm{a['k']}_tok_m"] = r(a["tokens"] / 1e6, 1); F[f"arm{a['k']}_docs"] = c(a["docs"])
        F[f"arm{a['k']}_ep"] = r(a["epochs"], 2); F[f"arm{a['k']}_dp_m"] = r(a["dprime"] / 1e6, 1); F[f"arm{a['k']}_val"] = r(100 * a["value"], 0)
F["heldout_docs"] = c(SUB["heldout"]["docs"]); F["heldout_bytes"] = c(SUB["heldout"]["bytes"]); F["used_docs"] = c(SUB["heldout"]["docs_used_by_some_run"])
out["arms"] = arms
fresh = [{"name": "fw106_s0", "tokens": 105819056, "for_k": 16}, {"name": "fw132_s0", "tokens": 132460768, "for_k": 8}]
out["fresh"] = fresh


def load(name):
    for d in (f"{WK}/w/runs/{name}", f"{WORLD}/runs/{name}"):
        p = f"{d}/result.json"
        if os.path.exists(p): return json.load(open(p))
    return None


M = ["bpb_c4_domains", "bpb_fw_heldout", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc", "bpb_wikipedia", "bpb_fineweb_edu",
     "hellaswag_pc", "arc_easy_pc", "piqa_pc", "sciq_pc"]
runs = {}
for a in arms:
    for n in a["runs"]:
        R = load(n)
        if R is None: out["pending"].append(n); continue
        runs[n] = {"final": {m: R["final"].get(m) for m in M}, "evals": [[e["tokens"]] + [e.get(m) for m in M[:6]] for e in R["evals"]],
                   "train_loss_end": R["losses"][-1][1], "losses": R["losses"][::4], "epochs": R["epochs"], "seed": R["seed"]}
for f_ in fresh:
    R = load(f_["name"])
    if R is None: out["pending"].append(f_["name"]); continue
    runs[f_["name"]] = {"final": {m: R["final"].get(m) for m in M}, "tokens": R["tokens"], "train_loss_end": R["losses"][-1][1]}
ho = f"{WK}/work/fineweb_s0_heldout.json"
if os.path.exists(ho):
    H = json.load(open(ho)); runs["fineweb_s0"]["final"]["bpb_fw_heldout"] = H["now"]["bpb_fw_heldout"]
    out["ckpt_check"] = {"c4_diff": H["diff"]["bpb_c4_domains"]}
    dd = abs(H["diff"]["bpb_c4_domains"]); F["ckpt_c4_diff"] = "under 0.0001" if dd < 0.0001 else r(dd, 4)
else:
    out["pending"].append("eval_s0")
out["runs"] = runs

# noise floor (lead, 2026-12-28): FineWeb rows' 3-seed spreads
FLOOR = {"bpb_c4_domains": 0.0114, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053}
out["floor"] = FLOOR
CH = {"hellaswag_acc": 0.25, "arc_easy_acc": 0.25, "piqa_acc": 0.5, "sciq_acc": 0.25}; out["chance"] = CH


def stats(names, m):
    v = [runs[n]["final"][m] for n in names if n in runs and runs[n]["final"].get(m) is not None]
    if not v: return None
    mu = sum(v) / len(v); sd = (sum((x - mu) ** 2 for x in v) / (len(v) - 1)) ** 0.5 if len(v) > 1 else None
    return {"vals": v, "mean": mu, "sd": sd, "n": len(v)}


table = {}
for a in arms:
    table[a["k"]] = {m: stats(a["runs"], m) for m in M}
out["table"] = table
# verdicts: each arm against the 1-time arm, pooled spread never below the floor
ver = {}
for a in arms[1:]:
    for m in FLOOR:
        s1, s2 = table[1][m], table[a["k"]][m]
        if not s1 or not s2: continue
        ss, df = 0.0, 0
        for s in (s1, s2):
            if s["n"] > 1: ss += (s["n"] - 1) * s["sd"] ** 2; df += s["n"] - 1
        pooled = (ss / df) ** 0.5 if df else 0.0
        spread = max(pooled, FLOOR[m]); gap = s2["mean"] - s1["mean"]
        ver[f"{a['k']}_{m}"] = {"gap": gap, "pooled": pooled, "spread": spread, "n_spreads": gap / spread}
# held-out rows: no 3-seed floor (only fineweb_s0 re-scored); the floor is the spread of the two 16-time seeds (expert read 2026-12-30)
e16h = table[16]["bpb_fw_heldout"]
if e16h and e16h["sd"] is not None:
    FLOOR_H = e16h["sd"]; out["floor_heldout"] = FLOOR_H
    for a in arms[1:]:
        s1, s2 = table[1]["bpb_fw_heldout"], table[a["k"]]["bpb_fw_heldout"]
        if not s1 or not s2: continue
        pooled = s2["sd"] or 0.0; spread = max(pooled, FLOOR_H); gap = s2["mean"] - s1["mean"]
        ver[f"{a['k']}_bpb_fw_heldout"] = {"gap": gap, "pooled": pooled, "spread": spread, "n_spreads": gap / spread}
# the central test: each repeated arm against the fresh run of its D' tokens (one fresh seed: the floor rule)
for k, fr in ((16, "fw106_s0"), (8, "fw132_s0")):
    if fr not in runs: continue
    for m in list(FLOOR) + ["bpb_fw_heldout"]:
        s2 = table[k][m]; v1 = runs[fr]["final"].get(m)
        if not s2 or v1 is None: continue
        fl = FLOOR.get(m) if m in FLOOR else out.get("floor_heldout")
        if fl is None: continue
        pooled = s2["sd"] or 0.0; spread = max(pooled, fl); gap = s2["mean"] - v1
        ver[f"{k}vfresh_{m}"] = {"gap": gap, "pooled": pooled, "spread": spread, "n_spreads": gap / spread}
# Each ratio is taken from the values the page shows (gap and spread to 5 decimals), rounded once, so every cell rebuilds (2026-12-31).
for v in ver.values(): v["n_spreads"] = float(r(v["gap"], 5)) / float(r(v["spread"], 5))
out["verdicts"] = ver
for key, v in ver.items():
    F[f"v{key}_gap"] = r(v["gap"], 4); F[f"v{key}_ns"] = r(abs(v["n_spreads"]), 1); F[f"v{key}_sp"] = r(v["spread"], 4)
for k, t in table.items():
    for m in ("bpb_c4_domains", "bpb_fw_heldout"):
        if t[m]: F[f"t{k}_{m.split('_')[1]}"] = r(t[m]["mean"], 3)
for n, R in runs.items():
    if R["final"].get("bpb_c4_domains") is not None: F[f"{n}_c4"] = r(R["final"]["bpb_c4_domains"], 3)
    if R["final"].get("bpb_fw_heldout") is not None: F[f"{n}_ho"] = r(R["final"]["bpb_fw_heldout"], 3)
    F[f"{n}_tl"] = r(R["train_loss_end"], 3)
F["n_pending"] = str(len(out["pending"]))

# ---- section 6: lesson 7's quality top 10% on WET text (the world's tok/first_wet_q.bin) and the keep-share calculator
q10 = os.path.getsize(f"{WORLD}/tok/first_wet_q.bin") // 2
Eq = (B + 1) / q10
q10P = os.path.getsize(f"{WORLD}/tok/first_wet.bin") // 2   # all the WET pipeline's pages that lesson 7 scored
F["q10_pool"] = c(q10P); F["q10_pool_m"] = r(q10P / 1e6, 1); F["q10_k"] = r(100 * q10 / q10P, 1)
F["q10_tok"] = c(q10); F["q10_tok_m"] = r(q10 / 1e6, 1); F["q10_ep"] = r(Eq, 2); F["q10_val"] = r(100 * eff(Eq) / Eq, 0)
for k in (10, 30, 5):
    E = 1 / (k / 100)                                    # 15T pool, 15T run
    F[f"calc_ep{k}"] = r(E, 1); F[f"calc_eff{k}"] = r(eff(E), 2); F[f"calc_val{k}"] = r(100 * eff(E) / E, 0)
out["calc"] = {"R_star": RS}

# held-out FineWeb rows: tokens, so its bits per byte can be shown in the training loss's unit (nats per token)
import pandas as pd, tokenizer as TK
ht = pd.read_parquet(f"{WK}/w/refs/fw_heldout.parquet").text.tolist(); tk = TK.load()
h_tok = sum(len(e.ids) for e in tk.encode_batch(ht)); h_bytes = sum(len(t.encode()) for t in ht)
out["heldout"] = {"tokens": h_tok, "bytes": h_bytes, "nats_per_token_per_bpb": math.log(2) * h_bytes / h_tok}
F["heldout_tokens"] = c(h_tok); F["heldout_bpt"] = r(h_bytes / h_tok, 2)

# ---- HTML blocks for the Reading tab's section 5, the summary and Advanced A1 (tables from the numbers; the prose that reads
# them is written by hand in runs/rep_text.json once every run has finished, and replaced by a "still running" note until then)
def f3(x, d=3): return "" if x is None else r(x, d)
NAMES = {"bpb_c4_domains": "C4", "hellaswag_acc": "HellaSwag", "arc_easy_acc": "ARC-Easy", "piqa_acc": "PIQA", "sciq_acc": "SciQ"}
def cell(k, m, d=3):
    t = table[k][m]
    if not t: return '<td class="n">queued</td>'
    return '<td class="n">' + r(t["mean"], d) + ("" if t["n"] == 1 else f' <span class="small">({t["n"]} seeds)</span>') + "</td>"
rows1, rows2 = [], []
ACC = ("hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc")
for a in arms:
    k = a["k"]; tl = [runs[n]["train_loss_end"] for n in a["runs"] if n in runs]; lab = f'<td>{k} time{"s" if k > 1 else ""}</td>'
    rows1.append("<tr>" + lab + cell(k, "bpb_c4_domains") + cell(k, "bpb_fw_heldout") +
                 ('<td class="n">' + r(sum(tl) / len(tl), 2) + "</td>" if tl else '<td class="n">queued</td>') + "</tr>")
    rows2.append("<tr>" + lab + "".join(cell(k, m) for m in ACC) + "</tr>")
for f_ in fresh:
    R = runs.get(f_["name"]); lab = f'<td>fresh, {r(f_["tokens"] / 1e6, 1)}M tokens <span class="small">(= {f_["for_k"]} times, by D′)</span></td>'
    if not R:
        rows1.append("<tr>" + lab + '<td class="n">queued</td>' * 3 + "</tr>"); rows2.append("<tr>" + lab + '<td class="n">queued</td>' * 4 + "</tr>"); continue
    fm = R["final"]
    rows1.append("<tr>" + lab + "".join(f'<td class="n">{f3(fm.get(m))}</td>' for m in ("bpb_c4_domains", "bpb_fw_heldout")) + f'<td class="n">{r(R["train_loss_end"], 2)}</td></tr>')
    rows2.append("<tr>" + lab + "".join(f'<td class="n">{f3(fm.get(m))}</td>' for m in ACC) + "</tr>")
res_table = ('<div class="tw"><table class="ms-t"><tr><th>Read</th><th class="n">C4, bits per byte</th><th class="n">Held-out rows, bits per byte</th>'
             '<th class="n">Training loss at the end</th></tr>' + "".join(rows1) + '</table></div>'
             '<div class="tw"><table class="ms-t"><tr><th>Read</th><th class="n">HellaSwag</th><th class="n">ARC-Easy</th><th class="n">PIQA</th><th class="n">SciQ</th></tr>'
             '<tr class="small"><td>accuracy; chance</td><td class="n">0.25</td><td class="n">0.25</td><td class="n">0.5</td><td class="n">0.25</td></tr>' + "".join(rows2) + "</table></div>")
VM = list(FLOOR) + ["bpb_fw_heldout"]; NAMES["bpb_fw_heldout"] = "Held-out rows"
LOWER = ("bpb_c4_domains", "bpb_fw_heldout")
vrows, vfull, vacc = [], [], []
for a in arms[1:] + [{"k": "16vfresh", "lab": "16 times against fresh 105.8M"}, {"k": "8vfresh", "lab": "8 times against fresh 132.5M"}]:
    cells, full, acc_cells = [], [], []
    for m in VM:
        v = ver.get(f"{a['k']}_{m}")
        if not v:
            if m in LOWER: cells.append('<td class="n">queued</td>')
            full.append('<td class="n">queued</td>'); acc_cells.append('<td class="n">queued</td>'); continue
        ns = v["n_spreads"]; worse = ns > 0 if m in LOWER else ns < 0
        word = "cannot tell" if abs(ns) < 3 else ("worse" if worse else "better")
        if word != "cannot tell" and abs(ns) < 6: word += " (marginal)"
        wd = "<b>" + word + "</b>" if not word.startswith("cannot") else word
        acc_cells.append(f'<td>{wd}<br><span class="small">{r(abs(ns), 1)}</span></td>')
        if m in LOWER: cells.append(f'<td>{wd}<br><span class="small">{"+" if v["gap"] > 0 else "−"}{r(abs(v["gap"]), 5)}: {r(abs(ns), 1)} spreads of {r(v["spread"], 5)}</span></td>')
        full.append(f'<td class="n">{"+" if v["gap"] > 0 else ""}{r(v["gap"], 5)}: {r(abs(ns), 1)} spreads of {r(v["spread"], 5)}</td>')
    lab = a.get('lab', str(a['k']) + ' times against once')
    vrows.append(f"<tr><td>{lab}</td>" + "".join(cells) + "</tr>"); vfull.append(f"<tr><td>{lab}</td>" + "".join(full) + "</tr>")
    vacc.append(f"<tr><td>{lab}</td>" + "".join(acc_cells) + "</tr>")
ver_table = ('<div class="tw"><table class="ms-t"><tr><th>Comparison</th>' + "".join(f'<th>{NAMES[m]}, bits per byte</th>' for m in VM if m in LOWER) +
             "</tr>" + "".join(vrows) + "</table></div>")
ver_full = ('<p><b>Every verdict</b>, accuracy included (verdict, and under it the difference in spreads; "marginal" is 3 to 6 spreads, which a spread rough by a factor of 2 might not survive):</p>'
            '<div class="tw"><table class="ms-t small"><tr><th>Comparison</th>' + "".join(f'<th>{NAMES[m]}</th>' for m in VM) + "</tr>" + "".join(vacc) + "</table></div>"
            '<p><b>Every verdict in full</b>: the difference (repeated arm minus the other), its size in spreads and the spread used.</p>'
            '<div class="tw"><table class="ms-t small"><tr><th>Comparison</th>' + "".join(f'<th class="n">{NAMES[m]}</th>' for m in VM) +
             "</tr>" + "".join(vfull) + "</table></div>")
TX = json.load(open(os.path.join(HERE, "rep_text.json"))) if os.path.exists(os.path.join(HERE, "rep_text.json")) and not out["pending"] else {}
PEND = ('<p class="ms-pend">Still running: ' + ", ".join(out["pending"]) + ". The runs share a graphics card with other work; this section's "
        "tables, chart and reading fill in when they finish.</p>") if out["pending"] else ""
F["rep_results"] = (TX.get("lead", "") + '<p><b>Results</b> after 160M tokens (one row per arm; with more than one seed, the mean). Lower is better for bits per byte and training loss. The 1-time arm\'s held-out number comes from fineweb_s0\'s saved model in bfloat16; the other runs were scored as they trained:</p>' + res_table + PEND +
                    '<p><b>Verdicts on the two bits-per-byte measures</b>, for each repeated arm against reading once, and for the 8- and 16-time runs against fresh runs of their D′ tokens. A difference under 3 seed spreads is "cannot tell", as in lesson 2; most arms have one seed, which makes a spread rough, so 3 to 6 spreads is "marginal". Each cell gives the verdict, then the difference, its size in spreads and the spread used.</p><details class="ms-why"><summary>Which spread each verdict uses</summary><p>The spread is the pooled spread of the two arms\' seeds (a one-seed run adds none), never below a floor. The C4 floor is FineWeb rows\' own spread over three seeds, 0.0114 (accuracy: HellaSwag 0.0015, ARC-Easy 0.0041, PIQA 0.0033, SciQ 0.0053). Held-out rows have no three-seed spread, since only one 1-time run was re-scored on them (from its saved model in bfloat16, A1); the only spread measured there is the two 16-time seeds\', 0.0219, so that is their floor. It is probably conservative: on C4 those two seeds vary about twice as much as FineWeb\'s three (0.0214 against 0.0114). Every arm except 1 and 16 times has one seed, and with so few seeds a spread is rough by a factor of about 2: "marginal" verdicts might not survive a doubled spread. The accuracy verdicts are in a closed aside below; the differences themselves are in Advanced, A1.</p></details>' + ver_table + TX.get("results", "") + TX.get("verdicts", ""))
F["rep_cap"] = TX.get("cap", "Each dot is one run, the line joins the means; squares are the prediction of D′ alone, at fixed model size: the score of a fresh run of D′ tokens (measured for 8 and 16 times, read between the fresh runs for 2 and 4). Training loss is in nats per token; the held-out line beside it is converted to the same unit.")
F["rep_recap"] = TX.get("recap", "On sparrow, the same 160M tokens were read as 1 to 16 passes over less and less unique text; what that cost is in the tables above.")
F["sum_rep"] = TX.get("sum", "the same model and tokens on 1 to 16 passes over less unique text, against fresh runs of the law's D′ tokens (results in Reading section 5).")
F["sum_table"] = res_table
AH = [("bpb_c4_domains", "C4"), ("bpb_fw_heldout", "Held-out rows"), ("bpb_wikipedia", "Wikipedia"), ("bpb_fineweb_edu", "FineWeb-Edu"),
      ("hellaswag_acc", "HellaSwag"), ("arc_easy_acc", "ARC-Easy"), ("piqa_acc", "PIQA"), ("sciq_acc", "SciQ"),
      ("hellaswag_pc", "HellaSwag"), ("arc_easy_pc", "ARC-Easy"), ("piqa_pc", "PIQA"), ("sciq_pc", "SciQ")]
arows = []
for n in [x for a in arms for x in a["runs"]] + [f_["name"] for f_ in fresh]:
    R = runs.get(n)
    arows.append(f"<tr><td>{n}</td>" + ("".join(f'<td class="n">{f3(R["final"].get(m))}</td>' for m, _ in AH) + f'<td class="n">{r(R["train_loss_end"], 3)}</td>'
                                       if R else '<td class="n" colspan="13">queued</td>') + "</tr>")
F["adv_runs"] = (TX.get("adv", "") + ver_full + '<p><b>Every run</b>: bits per byte on four reference sets (C4, the held-out FineWeb rows, and the two contrasts, '
                 'Wikipedia and FineWeb-Edu, biased towards one kind of text as lesson 2 showed), accuracy, the mean probability the model gives the '
                 'right answer (pc), and the training loss at the end (nats per token). The 1-time runs are the world\'s fineweb_s0 to s2; only s0 has a held-out number.</p>'
                 '<div class="tw"><table class="ms-t small"><tr><th>Run</th>' + "".join(f'<th class="n">{h}{" pc" if m.endswith("_pc") else ""}</th>' for m, h in AH) +
                 '<th class="n">Train loss</th></tr>' + "".join(arows) + "</table></div>")

F.setdefault("ckpt_c4_diff", "(still to be measured)")
# reading times, measured on the built page by html_utils/audit_pages (written by hand into lesson/times.json)
TP = os.path.join(SRC, "lesson", "times.json")
F.update(json.load(open(TP)) if os.path.exists(TP) else {"read_min": "?", "closed_min": "?", "adv_min": "?"})
os.makedirs(os.path.join(SRC, "data"), exist_ok=True)
json.dump(out, open(os.path.join(SRC, "data", "l11_data.json"), "w"), indent=0, default=float)
json.dump(F, open(os.path.join(SRC, "data", "l11_facts.json"), "w"), indent=0, ensure_ascii=False)
print("facts", len(F), "pending", out["pending"])
