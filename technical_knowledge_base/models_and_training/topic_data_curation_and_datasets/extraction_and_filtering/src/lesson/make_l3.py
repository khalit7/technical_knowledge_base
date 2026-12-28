"""Lesson 3: merge the lesson's outputs (lesson/out/*.json) into the page's data part and its prose numbers.
Writes parts/22_js_x3_data.js (window.X3D, read by 41_js_x3_figs.js) and data/x3_facts.json, whose keys fill the
@@key@@ placeholders in the Reading parts at build time (build.sh). Every number written in the lesson's prose comes from here.
Runs with the repo's Python (stdlib only)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); OUT = os.path.join(HERE, "out")
L = lambda n: json.load(open(os.path.join(OUT, n))) if os.path.exists(os.path.join(OUT, n)) else None
page, struct, timing, pool, runs = L("l3_page.json"), L("l3_struct.json"), L("l3_time.json"), L("l3_pool.json"), L("l3_runs.json")
l1 = json.load(open(os.path.join(SRC, "..", "..", "pretraining_corpora", "src", "lesson", "out", "l1_record.json")))
F = {}
c = lambda n: f"{n:,}"
def pct(a, b, d=0): return f"{100 * a / b:.{d}f}%"
# --- the puzzle page ---
st = {s["step"]: s for s in page["trafilatura"]["steps"]}
F.update(p_html_bytes=c(page["html_bytes"]), p_wet_lines=c(page["wet_lines"]), p_el=c(st["parse"]["elements"]), p_chars=c(st["parse"]["chars"]),
         p_clean_el=c(st["clean"]["elements"]), p_clean_chars=c(st["clean"]["chars"]), p_clean_kinds=c(st["clean"]["n_cleaned_kinds"]),
         p_strip_kinds=c(st["clean"]["n_stripped_kinds"]), p_conv_el=c(st["convert"]["elements"]), p_patterns=c(st["main block"]["n_patterns"]),
         p_wild=c(st["wild text"]["chars"]), p_read=c(st["second opinion"]["readability_chars"]), p_own=c(st["second opinion"]["own_chars"]),
         p_min=c(st["second opinion"]["min_extracted_size"]), p_out_lines=c(st["output"]["lines"]), p_out_chars=c(st["output"]["chars"]),
         p_traf_ms=f'{page["trafilatura"]["ms"]:.1f}', p_resi_lines=c(page["resiliparse"]["lines"]),
         p_resi_chars=c(len(page["resiliparse"]["text"])), p_resi_prev=c(page["resiliparse"]["why"]["previous"]),
         p_wrap_chars=c(page["wrapper"]["chars"]))
dl = st["clean"]["deleted"]
for k in ("nav", "footer", "figure", "button", "select", "script", "form"): F[f"p_del_{k}"] = c(dl.get(k, 0))
bk = page["by_kind"]
for k, v in bk.items():
    key = k.replace(" ", "_")
    F[f"k_{key}"] = c(v["lines"]); F[f"k_{key}_traf"] = c(v["traf"]); F[f"k_{key}_resi"] = c(v["resi"])
F["k_titlebanner"] = c(sum(bk[k]["lines"] for k in ("title", "site banner", "headings")))
F["k_titlebanner_traf"] = c(sum(bk[k]["traf"] for k in ("title", "site banner", "headings")))
F["k_titlebanner_resi"] = c(sum(bk[k]["resi"] for k in ("title", "site banner", "headings")))
F["p_traf_kept_lines"] = c(sum(v["traf"] for v in bk.values())); F["p_resi_kept_lines"] = c(sum(v["resi"] for v in bk.values()))
B = {b["name"]: b for b in page["blocks"]}
F.update(b_menu_ld=f'{B["side menu"]["link_density"]:.2f}', b_nav_ld=f'{B["phone menu"]["link_density"]:.2f}',
         b_steps_ld=f'{B["step paragraphs"]["link_density"]:.2f}', b_footer_ld=f'{B["footer"]["link_density"]:.2f}',
         b_banner_ld=f'{B["site banner"]["link_density"]:.2f}', b_steps_chars=c(B["step paragraphs"]["chars"]),
         b_steps_n=c(B["step paragraphs"]["elements"]), b_head_n=c(B["step headings"]["elements"]), b_fig_n=c(B["figures and captions"]["elements"]))
data = dict(page=dict(wet=l1["wet"]["lines"], traf_kept=page["trafilatura"]["kept"], resi_kept=page["resiliparse"]["kept"],
                      traf_text=page["trafilatura"]["text"], resi_text=page["resiliparse"]["text"], blocks=page["blocks"],
                      steps=page["trafilatura"]["steps"], by_kind=bk, wrapper=page["wrapper"]))
# --- structure check (WARCs 0 to 2) ---
if struct:
    s = struct["counts"]; data["struct"] = s
    F.update(s_code_pages=c(s["code_pages"]), s_code_lines=c(s["code_lines"]), s_code_wet=c(s["code_verbatim_wet"]),
             s_code_traf=c(s["code_verbatim_traf"]), s_code_traf_flat=c(s["code_flat_traf"]), s_code_resi=c(s["code_verbatim_resi"]),
             s_code_resi_pct=pct(s["code_verbatim_resi"], s["code_lines"]), s_code_wet_pct=pct(s["code_verbatim_wet"], s["code_lines"]),
             s_math_pages=c(s["math_pages"]), s_math=c(s["math_formulas"]), s_math_wet=c(s["math_kept_wet"]), s_math_traf=c(s["math_kept_traf"]),
             s_math_resi=c(s["math_kept_resi"]), s_tables=c(s["tables"]), s_rows=c(s["table_rows"]),
             s_rows_wet=pct(s["rows_as_rows_wet"], s["table_rows"]), s_rows_traf=pct(s["rows_as_rows_traf"], s["table_rows"]),
             s_rows_resi=pct(s["rows_as_rows_resi"], s["table_rows"]), s_tex=c(s["tex_snippets"]), s_tex_traf=c(s["tex_kept_traf"]),
             s_tex_resi=c(s["tex_kept_resi"]), s_tex_wet=c(s["tex_kept_wet"]))
# --- timing ---
if timing:
    data["time"] = timing
    F.update(t_pages=c(timing["pages"]), t_traf=f'{timing["trafilatura"]["mean"]:.1f}', t_resi=f'{timing["resiliparse"]["mean"]:.1f}',
             t_traf_med=f'{timing["trafilatura"]["median"]:.1f}', t_resi_med=f'{timing["resiliparse"]["median"]:.2f}', t_ratio=f'{timing["ratio_mean"]:.0f}',
             t_load=f'{timing["load"]:.0f}')
# --- pool ---
if pool:
    data["pool"] = pool; fu = pool["funnel"]; ov = pool["overlap"]
    F["n_warcs"] = c(pool["n_warcs"])
    for k in ("wet", "traf", "resi"):
        for s_ in ("in", "url", "extract", "language", "rules", "kept"): F[f"f_{k}_{s_}"] = c(fu[k][s_])
        F[f"f_{k}_mb"] = f'{pool["kept_bytes"][k] / 1e6:.1f}'
        fk = pool["funnel"][k]; reach = fk["rules"] + fk["kept"]
        F[f"f_{k}_reach"] = c(reach); F[f"f_{k}_rules_pct"] = f'{100 * fk["rules"] / reach:.0f}%'
    for k, v in ov.items(): F[f"o_{k}"] = c(v)
    F["o_all3_pct"] = pct(ov["all3"], ov["union"]); F["o_multi_pct"] = pct(ov["union"] - ov["only_wet"] - ov["only_traf"] - ov["only_resi"], ov["union"])
    fw = pool["fineweb"]
    for scope in ("all", "warc0"):
        if not fw.get(scope): continue
        F[f"fw_{scope}_rows"] = c(fw[scope]["rows"])
        for k in ("wet", "traf", "resi"): F[f"fw_{scope}_{k}"] = c(fw[scope][k].get("kept", 0))
    for k in ("wet", "traf", "resi"):
        r = pool.get("recipes", {}).get(f"l3_{k}")
        if r: F[f"r_{k}_tok"] = f'{r["tokens"] / 1e6:.1f}M'; F[f"r_{k}_ep"] = f'{159973376 / r["tokens"]:.1f}'
fu = pool.get("funnel", {}) if pool else {}
if fu:   # the kept-page gap between trafilatura and WET, stage by stage (it adds up exactly; asserted)
    W_, T_ = fu["wet"], fu["traf"]
    parts = {"in": T_["in"] - W_["in"], "url": W_["url"] - T_["url"], "extract": W_["extract"] - T_["extract"],
             "language": W_["language"] - T_["language"], "rules": W_["rules"] - T_["rules"]}
    assert sum(parts.values()) == T_["kept"] - W_["kept"], parts
    F["g_gap"] = c(T_["kept"] - W_["kept"])
    for k, v in parts.items(): F[f"g_{k}"] = c(abs(v))
cut = L("l3_cut.json")   # repetition control, written from make_cut.py's recipe entry
if cut: F["r_cut_tok"] = f'{cut["tokens"] / 1e6:.1f}M'; F["r_cut_ep"] = f'{159973376 / cut["tokens"]:.1f}'; F["r_cut_docs"] = c(cut["docs"])
cost = L("l3_cost.json")
if cost:
    F.update(c_traf_warcs=c(cost["trafilatura"]["warcs"]), c_traf_ms=f'{cost["trafilatura"]["ms_per_page"]:.1f}', c_traf_h=f'{cost["trafilatura"]["pool_hours"]:.0f}',
             c_resi_warcs=c(cost["resiliparse"]["warcs"]), c_resi_ms=f'{cost["resiliparse"]["ms_per_page"]:.2f}', c_resi_h=f'{cost["resiliparse"]["pool_hours"]:.0f}',
             c_pool_pages=f'{cost["pool_pages_est"] / 1e6:.1f}', c_ratio=f'{cost["trafilatura"]["ms_per_page"] / cost["resiliparse"]["ms_per_page"]:.1f}', c_avg_html=c(int(round(cost["trafilatura"]["pages"] / cost["trafilatura"]["warcs"], -2))))
if pool:
    w0 = pool["fineweb"]["warc0"]; F["fw_warc0_wet_lang"] = c(w0["wet"].get("language", 0))
    names = {"fineweb: characters in duplicate lines": "too many characters in duplicated lines", "gopher rep: duplicate lines": "too many duplicated lines",
             "gopher quality: too few words with letters": "too few words containing a letter", "fineweb: few lines end in punctuation": "too few lines ending in punctuation",
             "gopher rep: repeated #-grams": "too many repeated word sequences", "c#: curly bracket": "a curly bracket (C4's code rule)",
             "gopher rep: duplicate paragraphs": "too many duplicated paragraphs"}
    F["fw_wet_reasons"] = "; ".join(f"{names.get(r, r)} ({c(n)})" for r, n in w0["wet_rule_reasons"])

rn = L("l3_rename.json")
if rn:
    F.update(rn_lines=c(rn["renamed"]["traf_lines"]), rn_heads=c(rn["renamed"]["headings_kept"]), rn_resi=c(rn["renamed"]["resi_chars"]))
if pool:
    F["f_in_diff"] = c(pool["funnel"]["traf"]["in"] - pool["funnel"]["wet"]["in"])
if page:
    F["p_conv_rend"] = c(next(x for x in page["trafilatura"]["steps"] if x["step"] == "convert")["rend"])
if timing:
    F["t_warc0_html"] = c(timing["html_pages_in_warc"])
if runs:
    data["runs"] = runs; F.update(runs.get("facts", {}))
os.makedirs(os.path.join(SRC, "data"), exist_ok=True)
json.dump(F, open(os.path.join(SRC, "data", "x3_facts.json"), "w"), indent=0, ensure_ascii=False, sort_keys=True)
open(os.path.join(SRC, "parts", "22_js_x3_data.js"), "w").write(
    "// written by src/lesson/make_l3.py from src/lesson/out/*.json; do not edit by hand\nwindow.X3D=" + json.dumps(data, ensure_ascii=True, separators=(",", ":")) + ";\n")
print(len(F), "facts")
