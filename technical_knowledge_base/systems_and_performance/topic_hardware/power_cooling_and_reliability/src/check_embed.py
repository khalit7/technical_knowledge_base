"""Checks after sh build.sh: (1) the page embeds exactly parts/22_js_pw_data.js as written by recompute.py (window.PW);
(2) every number written by hand in the prose agrees with out/expected.json; (3) no private patterns in src/ or the page.
Usage: python3 -B check_embed.py   (exit 1 on any failure)
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(HERE, "..", "index.html"), encoding="utf-8").read()
exp = json.load(open(os.path.join(HERE, "out", "expected.json")))
data = open(os.path.join(HERE, "parts", "22_js_pw_data.js"), encoding="utf-8").read()
bad = 0
m = re.search(r"window\.PW=(\{.*?\});\n", html, re.S)
m2 = re.search(r"window\.PW=(\{.*?\});\n", data, re.S)
if not m or not m2 or json.loads(m.group(1)) != json.loads(m2.group(1)):
    print("FAIL: embedded window.PW differs from parts/22_js_pw_data.js"); bad += 1
else:
    pw = json.loads(m.group(1))
    same = all(pw[k] == exp[k] for k in ('sim_defaults', 'chips', 'systems', 't5', 'scale', 'mc_check', 'swing', 'day_fails_h', 'day_bad', 'day_young'))
    print("ok: embedded data equals recompute.py output" if same else "FAIL: window.PW differs from out/expected.json"); bad += 0 if same else 1

E = exp
L = E["l12"]
gw = E["per_gw"]
# (literal as written in the HTML, value from the data, value the prose states)
claims = [
    ("100,000 GPUs stop every 30 minutes", E["mtbf_100k_llama3rate_min"], 30),
    ("(14,000 CFM)", E["nvl72_air_cfm_dT15"], 14000),
    ("about 172 litres a minute", E["nvl72_water_lpm_dT10"], 172),
    ("once every 3.1 hours", E["mtbf_llama3_h"], 3.1),
    ("GB300 NVL72 (1,400 W, 2,500 TFLOP/s: NVIDIA's 360 PFLOP/s with sparsity for the rack's 72 GPUs, halved) 0.56", [c for c in E["chips"] if c[0] == "B300 (GB300)"][0][6], 0.56),
    ("the H100 is 0.71 pJ", E["h100_pj"], 0.71),
    ("about 21% less", 100 * (1 - 0.56 / E["h100_pj"]), 21),
    ("about 55% of it", 100 * 5.6 / 10.2, 55),
    ('power and cooling": 40.8 kW', E["dgxh100_rack_x4_kw"], 40.8),
    ("would need 18,519 A", E["amps_1mw_54v"], 18519),
    ("at 800 V DC draws 1,250 A", E["amps_1mw_800v"], 1250),
    ("is 1.53 kW", gw["dgxh100"]["root"]["kw_per_acc"], 1.53),
    ("about $0.15 per GPU-hour", gw["dgxh100"]["root"]["elec_per_acc_h"], 0.15),
    ("3.3% of Lambda", E["h100_elec_share_of_rent"], 3.3),
    ("about $0.86 billion", E["gw_year_cost_busd"], 0.86),
    ("about <b>3,464 times</b>", E["vol_heat_ratio"], 3464),
    ("would warm that air by 16.2 C", E["dgxh100_air_dT"], 16.2),
    ("are 11.5 MW of GPU power", E["l3_gpu_tdp_mw"], 11.5),
    ("are 20.9 MW", E["l3_server_max_mw"], 20.9),
    ("joules/GPU\" <span class=\"pill v\">vendor</span>, 46 ms", E["gb300_store_ms_at_1400w"], 46),
    ("add to 268 of 419", E["t5_gpu"], 268),
    ("<b>268 of 419, 64.0%</b>", E["t5_gpu_pct"], 64.0),
    ("148 of 419 is 35.3%", E["t5_faulty_gpu_pct_by_count"], 35.3),
    ("HBM plus SRAM, 91 (21.7%)", E["t5_memory_on_gpu_pct"], 21.7),
    ("one per <b>33.6 GPU-years</b>", E["t5_per_gpu_hbm_years"], 33.6),
    ("is 3.79 failures per thousand", E["rate_llama3_per_k_node_days"], 3.79),
    ("once every 264 days", E["mtbf_1server_days_llama3rate"], 264),
    ("about once every 5.8 years", E["mtbf_1gpu_years_llama3rate"], 5.8),
    ("project 1.8 hours", E["kokolis_mtbf_16k_h"], 1.8),
    ("0.23 hours (about 14 minutes) at 131,072", E["kokolis_mtbf_131k_h"], 0.23),
    ("(&mu; = 3.09 h at 16,384 GPUs)", E["sim_mu_h"], 3.09),
    ("pause, gives <b>48.1 minutes</b>", E["sim_T_young_min"], 48.1),
    ("the exact optimum's 44.8", E["sim_T_opt_min"], 44.8),
    ("keeping 72.5% of its time", 100 * E["sim_eff_exact_young"], 72.5),
    ("useful 53.2%", 100 * E["sim_eff_exact_bad"], 53.2),
    ("within 0.12%", 100 * E["aupy_max_rel_err"], 0.12),
    ("within 0.7 percentage points", 100 * E["mc_max_abs_gap"], 0.7),
    ("&mu; = 23 minutes", E["scale"][5]["mtbf_min"], 23),
    ("26.6% useful time", 100 * E["scale"][5]["c5m"]["eff_exact_at_young"], 26.6),
    ("against 27.0% at the true optimum", 100 * E["scale"][5]["c5m"]["eff_opt"], 27.0),
    ("first-order formula's &minus;30.3%", 100 * E["scale"][5]["c5m"]["eff_first_at_young"], -30.3),
    ("at most 21.6 GWh", E["l405_gwh"], 21.6),
    ("at most <b>4.98 J</b> per token", E["l405_j_per_tok"], 4.98),
    ("cost 1.72 J at 100% of peak", E["l405_floor_j_per_tok"], 1.72),
    ("and 4.19 J at the 41% MFU", E["l405_at_41mfu_j_per_tok"], 4.19),
    ("draws 1.82 times its GPUs", E["l405_server_scale"], 1.82),
    ("about <b>10.9 J</b> per training token", E["l405_facility_j_per_tok"], 10.9),
    ("3,600 J; so 864 J)", E["gemini_prompt_j"], 864),
    ("that fraction is about 73%", 100 * E["sim_eff_exact_opt"], 73),
    ("= about 65,000 GPUs", E["drill_100mw_h100"], 65000),
    ("about 6.6 m&sup3; of air a second (14,000 CFM)", E["nvl72_air_m3s_dT15"], 6.6),
    ("MTBF halves from 185.6 to 92.8 minutes", E["drill_32k_mtbf_min"], 92.8),
    ("+ 2 = about 21.3 minutes", E["drill_32k_young_min"], 21.3),
    ("loses about 167 MW", 1000 - 1000 / 1.2, 167),
    ("before the 833 MW", 1000 / 1.2, 833),
    ("lesson 0's \"about 466,000\"", E["root_check_b200_per_gw"], 466000),
    ("1,175 W (GPUs only, no host)", L["bench_gpu_limits_w"], 1175),
    ("about 70 cubic feet a minute", L["bench_air_cfm_600w_dT15"], 70),
    ("200 times the bench card's 70 CFM", L["nvl72_air_over_bench"], 200),
    ("12.7 times a whole DGX H100", L["nvl72_air_over_dgx"], 12.7),
    ("86.4 kW of GPUs is about 74 times", L["nvl72_gpus_over_bench"], 74),
    ("120,000 / 54 = 2,222 A", L["amps_nvl72_54v"], 2222),
    ("135,000 / 54 = 2,500 A", L["gb300_amps_135"], 2500),
    ("about 2,870 A", L["gb300_amps_155"], 2870),
    ("about 550,000 and 390,000", L["gw_gpus_nvl72_pue109"], 550000),
    ("about 550,000 and 390,000", L["gw_gpus_nvl72_pue154"], 390000),
    ("1,000,000 kW / 2.0 kW = <b>500,000 GPUs</b>", L["gw_gpus_nvl72_pue12"], 500000),
    ("1,389 racks", L["site100k_racks"], 1389),
    ("167 MW of computers with 20% on top", L["site100k_it_mw"], 167),
    ("<td class=\"n\">200 MW</td>", L["site100k_site_mw"], 200),
    ("<td>every 30 min</td>", L["site100k_mtbf_min"], 30),
    ("&radic;1,856 = 43.1", L["young_hand_sqrt_min"], 43.1),
    ("= about 8.0 minutes", L["young_async_10s_min"], 8.0),
    ("Daly's interval is 49.8 minutes", L["daly_l3_min"], 49.8),
    ("2.3% above the exact optimum", L["aupy_young_over_opt_16k_pct"], 2.3),
    ("12% above at 524,288", L["aupy_young_over_opt_524k_pct"], 12),
    ("about 12.5 times C", L["aupy_mu_over_c_524k"], 12.5),
    ("564 &times; 1.2 = 0.68 J", L["bench_token_pue12_j"], 0.68),
    ("batch-256 token 8.5 mJ", L["bench_tok_b256_pue12_mj"], 8.5),
    ("averages about 15.5 MW", E["swing_raw_mean_mw"], 15.5),
    ("2,048 servers at a DGX H100's 10.2 kW are 20.9 MW", L["llama3_servers_mw"], 20.9),
    ("0.10 Wh (360 J)", L["gemini_active_j"], 360),
    ("29.6 C", L["gb300_dT_59lpm"], 29.6),
    ("9.9 C", L["gb300_dT_177lpm"], 9.9),
    ("three times the flow for a 45 C supply", L["flow_ratio_45_25"], 3.0),
    ("(121.5 kW)", L["gb300_liquid_kw"], 121.5),
    # review round 1 (2026-12-19)
    ("One minus the sum, 68.7%", L["first_young_pct"], 68.7),
    ("41.9% by the shortcut", L["first_bad_pct"], 41.9),
    ("19.3 minutes, keeps 33.9%", L["exact_opt_100k_pct"], 33.9),
    ("the best interval, 19.3 minutes", E["scale"][4]["c5m"]["T_opt_min"], 19.3),
    ("(&mu; = 30 minutes) the best", E["scale"][4]["mtbf_min"], 30),
    ("about 1.1 litres per kWh of heat", L["tower_l_per_kwh"], 1.1),
    ("some 3,200 litres a day", L["tower_l_per_day_nvl72"], 3200),
    ("= about $0.15 per GPU-hour, 3.3% of an H100", L["h100_elec_per_gpu_h"], 0.15),
    ("3.3% of an H100's $4.59", L["h100_elec_share_of_rent_pct"], 3.3),
    ("# 0.725", E["sim_eff_exact_young"], 0.725),
    ("# 0.532, every 3 hours", E["sim_eff_exact_bad"], 0.532),
    # review round 2 (2026-12-19)
    ("(C/x, 11.6%)", L["young_ck_share_pct"], 11.6),
    ("(x/(2&mu;), 11.6%)", L["young_fail_share_pct"], 11.6),
    ("D + R = 15 minutes (8.1%)", L["young_dr_share_pct"], 8.1),
    ("x = &radic;(2 &times; 185.6 &times; 5) = &radic;1,856 = 43.1 minutes", L["young_x_min"], 43.1),
    ("72.48% at 41.3 minutes", L["exact_spread_pct"][0], 72.48),
    ("72.55% at 44.8", L["exact_spread_pct"][1], 72.55),
    ("72.50% at Young's 48.1", L["exact_spread_pct"][2], 72.50),
    ("72.44% at 49.8", L["exact_spread_pct"][3], 72.44),
    ("49.8 minutes, from counting", E["sim_T_daly_min"], 49.8),
    ("&radic;(2(&mu; &minus; D &minus; R)C) (eq. 13), 41.3 minutes", E["sim_T_rfo_min"], 41.3),
    ("is best at 44.8 minutes", E["sim_T_opt_min"], 44.8),
    ("best interval, 44.8 minutes here, keeping 72.55%", L["exact_spread_pct"][1], 72.55),
    ("<b>about 21.5 minutes lost</b>", L["young_lost_per_fail_min"], 21.5),
    ("and 14.6% at RSC-1's", L["exact_opt_131k_rsc1_pct"], 14.6),
    ("(&mu; = 13.5 minutes by this page's formula", L["mtbf_131k_rsc1_min"], 13.5),
    ("at RSC-1's (&mu; = 13.5 minutes by this page", L["mtbf_131k_rsc1_min"], 13.5),
    ("the current falls 14.8 times", L["amps_ratio_800_54"], 14.8),
    ("about 220 times (14.8&sup2;)", L["i2r_ratio_800_54"], 220),
    # round 3
    ("43.1 to 30.5 minutes", L["young_x_half_mu_min"], 30.5),
    ("43.1 to 15.2 minutes", L["young_x_eighth_mu_min"], 15.2),
    ("1.667 kW / 2,500 TFLOP/s = 0.67 pJ", L["pj_system_nvl72"], 0.67),
    ("the board-mounted module, not the PCIe card) = 1.29 pJ", L["pj_system_dgxh100"], 1.29),
    ("is 0.67 pJ per FLOP, against 1.29", L["pj_system_nvl72"], 0.67),
    ("54% of the swing's energy is at 0.125 Hz", L["swing_fft_steady_pct"][0], 54),
    ("44% between 0.2 and 3 Hz", L["swing_fft_steady_pct"][1], 44),
    # round 4: exact wall-clock shares (section 9) and the 10-minute Tempting box
    ("writing checkpoints 8.5%", L["shares_young_pct"]["write"], 8.5),
    ("work lost to failures 11.3%", L["shares_young_pct"]["lost"], 11.3),
    ("down and recovering 7.6%", L["shares_young_pct"]["down"], 7.6),
    ("useful training <b>72.5%</b>", L["shares_young_pct"]["useful"], 72.5),
    ("writing 1.5%, lost 37.6%, down 7.6%", L["shares_bad_pct"]["write"], 1.5),
    ("lost 37.6%", L["shares_bad_pct"]["lost"], 37.6),
    ("down 7.6% (the same at every interval)", L["shares_bad_pct"]["down"], 7.6),
    ("spends 45.6% of the wall-clock time writing", L["shares_10min_pct"]["write"], 45.6),
    ("and keeps 45% useful", L["shares_10min_pct"]["useful"], 45),
    ("spends 8.5% writing and keeps 72.5%", L["shares_young_pct"]["write"], 8.5),
    ("against 5 / 48.1 = 10.4%", 100 * 5 / E["sim_T_young_min"], 10.4),
    ("it sits 3.8 points below", 100 * E["sim_eff_exact_young"] - L["first_young_pct"], 3.8),
    ("keeps 72.55%, under 0.1 point more", L["exact_spread_pct"][1], 72.55),
    ("at the best interval, 27.0% of their time", 100 * E["scale"][5]["c5m"]["eff_opt"], 27.0),
    ("by 9.9 C", L["gb300_flow_table"][4]["dT"], 9.9),
    ("by 14.7 to 29.6 C", L["gb300_flow_table"][3]["dT"], 14.7),
    ("14.7 to 29.6 C", L["gb300_flow_table"][0]["dT"], 29.6),
    ("about 4% at Llama 3's", round(L["l405_attn_over_6n_pct"]), 4),
    ("about 2.4 MJ", L["latent_30c_mj_per_kg"], 2.4),
    ("as much heat as 58 kg", L["latent_vs_warm10_kg"], 58),
    ("88.5% useful at 16,384 GPUs", 100 * E["scale"][2]["c10s"]["eff_opt"], 88.5),
    ("useful training <b>72.5%</b> (100% before rounding)", 100 * E["sim_eff_exact_young"], 72.5),
    ("it is 44.8 minutes, shorter than Young's 48.1", L["t_opt_by_dr_min"]["60_30"], 44.8),
    ("Kept to two terms the best interval is 48.4 minutes", L["t_opt_series_min"]["2"], 48.4),
    ("with three, 45.1", L["t_opt_series_min"]["3"], 45.1),
    ("(a rate across many GPUs, not a lifetime)", E["mtbf_1gpu_years_llama3rate"], 5.8),
    ("rated 1,105 CFM.", E["nvl72_air_cfm_dT15"] / 1105, 12.7),
    ("whatever D and R are", L["t_opt_by_dr_min"]["0_0"], 44.8),
    ("14.6% at RSC-1's", L["exact_opt_131k_rsc1_pct"], 14.6),
    ("a rhythm of 0.125 cycles a second, 0.125 Hz", L["swing_model_hz"], 0.125),
]
for lit, val, want in claims:
    if lit not in html:
        print("FAIL: literal not found:", lit); bad += 1; continue
    tol = 0.011 * max(1, abs(want)) + (0.5 if abs(want) >= 20 else 0.05)
    if abs(want) >= 1000:
        tol = 0.03 * abs(want)
    if abs(val - want) > tol:
        print(f"FAIL: {lit!r}: data gives {val}, prose says {want}"); bad += 1
    else:
        print(f"ok: {lit[:58]!r} = {val:.5g}")
# private patterns in everything that will be committed
root = os.path.dirname(HERE)
for dp, dn, fn in os.walk(root):
    if '.shots' in dp:
        continue
    for f in fn:
        pth = os.path.join(dp, f)
        try:
            txt = open(pth, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for priv in ("Users/", "Users-", "glpat", "sk-ant"):
            if priv in txt and not f.endswith('check_embed.py'):
                print("FAIL: private pattern", priv, "in", os.path.relpath(pth, root)); bad += 1
print("check_embed:", "FAIL" if bad else "ALL OK", bad)
sys.exit(1 if bad else 0)
