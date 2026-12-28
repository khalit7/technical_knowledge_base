# Lesson 5: the memorization section's tables and figure data, from res and runs (exec'd by make_l5.py once the 4 runs exist).
# Defines memo_rows, example and the F keys memo_table, memo_main, adv_runs; the reading sentences are in l5_memo_text.py
# (written after the results were read), exec'd at the end.
GN = [("G0", "never read"), ("G1", "read once"), ("G10", "copied 10 times"), ("G30", "copied 30 times"), ("G100", "copied 100 times")]
reads = {"dedup": {"G0": 0, "G1": 1, "G10": 1, "G30": 1, "G100": 1}, "copies": {"G0": 0, "G1": 1, "G10": 10, "G30": 30, "G100": 100}}
memo_rows = {"groups": [{"label": lab, **{rec: [x["verbatim"] for x in res["memo"][g][rec]] for rec in ("dedup", "copies")}} for g, lab in GN]}
rows = []
bpbm = lambda g, rec: st.mean(x["bpb"] for x in res["memo"][g][rec])
for g, lab in GN:
    v = res["memo"][g]
    rows.append(f"<tr><td>{lab}</td><td class=\"n\">{reads['dedup'][g]} / {reads['copies'][g]}</td>"
                f"<td class=\"n\">{v['dedup'][0]['verbatim']}, {v['dedup'][1]['verbatim']} / {v['copies'][0]['verbatim']}, {v['copies'][1]['verbatim']}</td>"
                f"<td class=\"n\">{st.mean(x['matched_mean'] for x in v['dedup']):.1f} / {st.mean(x['matched_mean'] for x in v['copies']):.1f}</td>"
                f"<td class=\"n\">{bpbm(g, 'dedup'):.2f} / {bpbm(g, 'copies'):.2f}</td></tr>")
F["memo_table"] = ("<div class=\"tw\"><table class=\"l5-t\"><tr><th>Group (100 pages, named by the set with copies)</th><th>times read: dedup / copies</th>"
                   "<th>pages recited, seeds 0, 1: dedup / copies</th><th>tokens right before the first miss: dedup / copies</th>"
                   "<th>sparrow's bits per byte on these pages: dedup / copies</th></tr>" + "".join(rows) + "</table></div>")
NAMES = {"bpb_c4_domains": ("C4 bits per byte (lower is better)", ""), "hellaswag_acc": ("HellaSwag (chance 0.25)", ""),
         "arc_easy_acc": ("ARC-Easy (chance 0.25)", ""), "piqa_acc": ("PIQA (chance 0.5)", ""),
         "sciq_acc": ("SciQ (chance 0.25)", ""), "bpb_wikipedia": ("Wikipedia bits per byte (biased contrast)", ""),
         "bpb_fineweb_edu": ("FineWeb-Edu bits per byte (biased contrast)", "")}
mr = []
for k, (nm, _) in NAMES.items():
    v = res["meas"][k]
    used = "" if v["used"] is None else f"{v['used']:.4f}" + (" (floor)" if v["floored"] else "")
    verdict = F["m_" + k + "_v"] + ("" if v["z"] is None else f" ({v['z']:.2f})")
    mr.append(f"<tr><td>{nm}</td><td class=\"n\">{st.mean(v['dedup']):.4f}</td><td class=\"n\">{st.mean(v['copies']):.4f}</td>"
              f"<td class=\"n\">{v['diff']:+.4f}</td><td>{F['m_' + k + '_fav']}</td><td class=\"n\">{used}</td><td>{verdict}</td></tr>")
F["memo_main"] = ("<div class=\"tw\"><table class=\"l5-t\"><tr><th>Measure</th><th>dedup</th><th>copies</th>"
                  "<th>gap (copies minus dedup)</th><th>favours</th><th>spread used</th><th>verdict (gap in spreads)</th></tr>" + "".join(mr) + "</table></div>")
ar = []
for name in ["l5_dedup_s0", "l5_dedup_s1", "l5_copies_s0", "l5_copies_s1"]:
    R = runs[name]
    ar.append(f"{name}: {R['tokens']:,} tokens trained, {R['epochs']:.4f} epochs of its {R['recipe_tokens']:,}-token set; "
              + ", ".join(f"{g} {R['memo'][g]['verbatim']} memorized, bits per byte {R['memo'][g]['bpb']:.3f}" for g, _ in GN))
F["adv_runs"] = ("Two training sets built by <code>l5_memo_build.py</code>, sparrow (60,060,800 weights) for 160M tokens each, seeds 0 and 1, "
                 "8 evaluations per run, on card 1. Per run: " + "; ".join(ar) + ". Bits per byte here is on each group's own pages. Main measure, pooled spreads of the runs before the floor: " + ", ".join(f"{k} {res['meas'][k]['pooled']:.4f}" for k in NAMES) + ".")
example = None
exec(open(os.path.join(HERE, "l5_memo_text.py")).read())
