"""check_numbers.py: every lesson-5 number the Reading tab quotes, formatted from out/lesson5.json and out/robin_pair.json,
must appear in the built page's Reading tab text (and the figures' data, window.L5, must equal the JSON). Run: python3 check_numbers.py"""
import html, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "out", "lesson5.json"))); RP = json.load(open(os.path.join(HERE, "out", "robin_pair.json"))); R1 = json.load(open(os.path.join(HERE, "out", "round1.json"))); R2 = json.load(open(os.path.join(HERE, "out", "round2.json"))); R4 = json.load(open(os.path.join(HERE, "out", "round4.json"))); R5 = json.load(open(os.path.join(HERE, "out", "round5.json")))
page = open(os.path.join(HERE, "..", "..", "index.html")).read()
read = page[page.index('id="t-read"'):page.index('id="t-adv"')]
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", read, flags=re.S))))
pc = lambda x: f"{100 * x:.1f}%"; f3 = lambda x: f"{x:.3f}"; f2 = lambda x: f"{x:.2f}"
t1, tn, B, Bn, P = D["mt_t1"], D["mt_t1_noties"], D["mt_t1_boot"], D["mt_t1_noties_boot"], D["pair"]
pi, po = P["ties_in"], P["ties_out"]; hc, hh = D["hs_coherence"], D["hs_helpfulness"]; sp = D["mt_t1_splits"]; pe = D["per_expert_40"]
need = [f"{RP['both_pass']} of the {RP['requests']}", str(RP["request"]),
        str(t1["items"]), f"{t1['pairs']} vote pairs", f"{t1['agree_pairs']}", pc(t1["po"]), f"{tn['pairs']} pairs", str(tn["agree_pairs"]), pc(tn["po"]), str(tn["items"]),
        pc(t1["shares"][0]), pc(t1["shares"][1]), pc(t1["shares"][2]), f3(t1["pe"]), f3(t1["kappa"]), f3(t1["alpha"]), f3(t1["alpha_ordinal"]),
        f3(t1["Do"]), f3(t1["De"]), f3(tn["kappa"]), f3(tn["alpha"]), str(t1["votes"]),
        str(P["shared_items"]), f3(po["po"]), f3(po["pe"]), f3(po["kappa"]), f3(pi["po"]), f3(pi["pe"]), f3(pi["kappa"]), str(D["pair_max_expert_expert"]),
        f"{100*B['po']['lo']:.1f}% to {100*B['po']['hi']:.1f}%", f"{f3(B['kappa']['lo'])} to {f3(B['kappa']['hi'])}",
        f"{100*Bn['po']['lo']:.1f}% to {100*Bn['po']['hi']:.1f}%", f"{f3(Bn['kappa']['lo'])} to {f3(Bn['kappa']['hi'])}",
        f"{f3(B['alpha']['lo'])} to {f3(B['alpha']['hi'])}", f"{f3(Bn['alpha']['lo'])} to {f3(Bn['alpha']['hi'])}",
        f"{f2(P['boot_ties_out']['kappa_lo'])} to {f2(P['boot_ties_out']['kappa_hi'])}", f"{f2(P['boot_ties_in']['kappa_lo'])} to {f2(P['boot_ties_in']['kappa_hi'])}",
        pc(hc["shares"][4]), pc(hc["po"]), f3(hc["pe"]), f3(hc["kappa"]), f3(hc["alpha_interval"]), f3(hh["alpha_interval"]), f3(hh["kappa"]), pc(hh["po"]), pc(hh["within1"]),
        f"{hc['ratings']:,}", f"{hc['pairs']:,}", f"{hc['responses']:,}",
        str(sp["items_3plus"]), f"On {sp['unanimous']}", f"On {sp['win_and_tie']}", f"On {sp['opposite_wins']}",
        str(pe["experts"]), pc(pe["lo"][3]), pc(pe["hi"][3]), pc(pe["median"]), f"{pe['lo'][1]} vote pairs",
        f"{D['plan_items']['p0.63_h0.05']} items", str(D["plan_items"]["p0.63_h0.03"]), str(D["plan_items"]["p0.8_h0.05"]), str(D["plan_items"]["p0.8_h0.03"]),
        # round 2 (2026-12-23)
        f"place against the same majority: {100*R2['loo']['ties_in']['gpt4']:.2f}%", f"GPT-4 {100*R2['loo']['ties_out']['gpt4']:.1f}%", f"all {R2['loo']['ties_in']['gpt4_positions']} positions", f"{R2['loo']['ties_out']['gpt4_positions']} positions", f"experts on {R2['loo']['ties_out']['expert_positions']}",
        f"from {R2['two_raters_seeds']['ties_out']['units']} units", f"low end is {f2(R2['two_raters_seeds']['ties_out']['lo_range'][0])} to {f2(R2['two_raters_seeds']['ties_out']['lo_range'][1])}",
        f"to {100*R2['rater_monitor']['lowest_bonferroni_hi']:.1f}%", f"({R2['rater_monitor']['experts']} &times; 0.025 = {R2['rater_monitor']['expected_by_chance']:.2f})".replace('&times;','×'),
        f"{R2['ordinal']['n_A']} A, {R2['ordinal']['n_T']} tie, {R2['ordinal']['n_B']} B", f"{R2['ordinal']['AT_root']}²", f"{R2['ordinal']['TB_root']}²", f"{R2['ordinal']['AB_root']:g}²",
        # round 1 (2026-12-23)
        f"{R1['pair_clusters']['question_model_pairs']} units", f"{round(100*R1['pair_clusters']['ties_out']['share_perfect'])}% of resamples",
        f"{round(100*R1['pair_clusters']['ties_out']['po_ci'][0])}% to {round(100*R1['pair_clusters']['ties_out']['po_ci'][1])}%",
        f"{R1['ties']['pairs_with_a_tie']} contained a tie", f"{R1['ties']['of_them_mismatched']} of those", f"only {R1['ties']['comparisons_dropped']} whole comparisons",
        f3(R1['fleiss_strong_as_A']['ties_in']['kappa']), f3(R1['fleiss_strong_as_A']['ties_out']['kappa']), f3(R1['fleiss_strong_as_A']['ties_in']['pe']), f3(R1['fleiss_strong_as_A']['ties_out']['pe']),
        pc(R1['fleiss_strong_as_A']['ties_in']['shares']['A']), pc(R1['fleiss_strong_as_A']['ties_in']['shares']['B']), f3(R1['fleiss_alpha_order']['ties_in']['kappa_fleiss_standard']),
        f"= 5 / 9 = {f3(R1['alpha_hand']['Do'])}", f"= {f3(R1['alpha_hand']['De'])}", f"= {f2(R1['ordinal_t1']['tie_to_win_over_A_to_B'])} or", f"= {f2(R1['ordinal_t1']['tie_to_win_over_A_to_B_TB'])} of",
        f"{100*R1['loo_majority']['ties_in']['agree']:.2f}%. GPT-4", f"experts {100*R1['loo_majority']['ties_out']['agree']:.1f}%",
        f"over {R1['rater_monitor']['lo_comparisons']} comparisons", f"{round(100*R1['rater_monitor']['lo_ci_by_comparison'][0])}% to {round(100*R1['rater_monitor']['lo_ci_by_comparison'][1])}%",
        f"from {f3(R1['hs_select']['alpha_interval_all'])} to {f3(R1['hs_select']['alpha_interval_best3'])}",
        # round 4 (2026-12-23)
        f"+{100*R4['gpt4_minus_expert']['diff']:.1f} points", f"−{-100*R4['gpt4_minus_expert']['ci'][0]:.1f} to +{100*R4['gpt4_minus_expert']['ci'][1]:.1f}",
        f"±{100*R5['robin_plan_within']['half_width']:.1f} points", f"half-width ±{100*R4['robin_plan']['half_width']:.1f}", f"variance {R4['robin_plan']['vote_var']:.3f}", f"mean {R4['robin_plan']['mean_score']:.2f}",
        f"correlation is {R4['robin_plan']['corr']:.2f}", f"correlate {R5['robin_plan_within']['corr_within']:.2f}", f"2 &times; {R5['robin_plan_within']['corr_within']:.2f}) = {R5['robin_plan_within']['var_mean3_at_s2']:.2f}".replace('&times;','×'),
        f"= {R5['robin_plan_within']['half_width']:.3f}", f"{R5['robin_plan_within']['chatbot_pairs']} chatbot pairs", f"both turns, {100*R5['median_rater']['both']['pooled']:.1f}% pooled", f"{100*R5['median_rater']['both']['median_all']:.1f}% over all {R5['median_rater']['both']['raters_all']}", f"the {R5['loo_two_vote']['comparisons']} comparisons with only two votes", f"±{100*R4['robin_plan']['half_width_independent']:.1f}", f"±{100*R4['robin_plan']['half_width_identical']:.1f}"]
miss = [x for x in need if x not in text]
emb = json.loads(re.search(r"window\.L5=(\{.*?\});\n", page).group(1))
same = all(emb[k] == D[k] for k in D) and emb["robin_pair"] == RP
print(f"numbers {len(need)}, missing {len(miss)}, embedded data equal: {same}")
for x in miss: print("  MISSING", x)
assert R1['pair_clusters']['ties_out']['kappa_ci'] == [D['pair']['boot_ties_out']['kappa_lo'], D['pair']['boot_ties_out']['kappa_hi']]
raise SystemExit(1 if miss or not same else 0)
