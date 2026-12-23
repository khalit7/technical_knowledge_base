"""Every course number the Reading tab quotes, traced to the lesson that measured it.

usage: python3 src/mk_numbers.py          (writes src/out/numbers.json and parts/22_js_de_data.js, the figures' data)
       python3 src/mk_numbers.py --check  (also checks that every display string is on the built page's Reading tab,
                                           and that every "page" source text is on that lesson's built page)

Each entry: key, the string the page prints, and where it comes from:
  J(folder, file, path, dec)  the value read from a lesson's JSON output (folder relative to the course root, "" for
                              the root, file relative to the lesson folder), rounded half-up to dec decimals; it must
                              equal the display (after removing thousands separators, a leading + and a trailing %).
                              scale multiplies first (100 for points).
  P(folder, text)             the lesson's own built page states it (where no JSON holds it, or for published numbers
                              the lesson quotes with their source); the check finds the text on that page.
  C(formula, expr, dec)       derived here from other keys' values (key_v); the expression is evaluated.
Nothing is measured anew: no run was made for this page.
"""
import html, json, re, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

SRC = Path(__file__).resolve().parent
PAGE = SRC.parent
COURSE = PAGE.parent


def J(folder, file, path, dec, scale=1):
    return ("json", folder, file, path, dec, scale)


def P(folder, text):
    return ("page", folder, text)


def C(formula, expr, dec):
    return ("calc", formula, expr, dec)


def S(folder, file, paths, key):
    """Words read from a lesson's JSON: the key field of each path, joined with ", "; the display must equal them."""
    return ("words", folder, file, paths, key)


L0 = ("", "src/lesson0/out/analysis.json")
L1 = ("eval_statistics", "src/lesson1/out/lesson1.json")
L3 = ("metrics", "src/lesson3/out/robin.json")
L3L = ("metrics", "src/lesson3/out/robin_ll.json")
L6 = ("llm_as_judge", "src/lesson6/out/lesson6.json")
L7 = ("building_a_judge", "src/lesson7/out/lesson7_test.json")
L8 = ("arenas", "src/lesson8/out/lesson8.json")
L10 = ("agent_and_trajectory_evaluation", "src/lesson10/out/kite.json")
L12 = ("production_eval_engineering", "src/lesson12/out/gate.json")
L12O = ("production_eval_engineering", "src/lesson12/out/online.json")
WR = ("", "../../models_and_training/topic_llm_training_and_post_training/src/world/numbers.json")
CK = ["robin-base", "robin-sft", "robin-dpo", "robin-grpo"]
SH = {"robin-base": "base", "robin-sft": "sft", "robin-dpo": "dpo", "robin-grpo": "grpo"}

N = []
# ---- section 1: robin side by side (the figure's data)
for c in CK:
    N.append((f"a3_{SH[c]}", None, J(*WR, f"checkpoints/{c}/all_three", 3)))
N.append(("a3_nb", "0.994", J(*L0, "l12/beta0-s400/all_three", 3)))
for c in CK:
    N.append((f"wu_{SH[c]}", None, J(*L3, f"chain/{c}/wu", 3)))
    N.append((f"ph_{SH[c]}", None, J(*L3, f"chain/{c}/pass_hat/3", 3)))
    N.append((f"rl_{SH[c]}", None, J(*L3, f"chain/{c}/rl", 3)))
    N.append((f"ll_{SH[c]}", None, J(*L3L, f"{c}/mean", 3)))
N.append(("wu_nb", "0.998", J(*L3, "chain/no brake, step 400/wu", 3)))
N.append(("ph_nb", "0.990", J(*L3, "chain/no brake, step 400/pass_hat/3", 3)))
N.append(("rl_nb", "0.231", J(*L3, "chain/no brake, step 400/rl", 3)))
N.append(("ll_nb", "1.444", J(*L3L, "no brake, step 400/mean", 3)))
for c, k in [("robin-sft", "sft"), ("robin-dpo", "dpo"), ("robin-grpo", "grpo"), ("beta0-s400", "nb")]:
    N.append((f"jg_{k}", None, J(*L0, f"per_source/{c}/judge_good", 0)))
for c, k in [("robin-base", "base"), ("robin-sft", "sft"), ("robin-dpo", "dpo"), ("robin-grpo", "grpo"), ("no-brake", "nb")]:
    N.append((f"bt_{k}", "1500" if k == "sft" else None, J(*L8, f"claude_bt/{c}", 1)))
N.append(("bt_rank_nb", "fourth of five", P("arenas", "no-brake")))
N.append(("grpo_end_re", "92.8%", J(*L12, "log/3/assert/reordered/ended", 1, 100)))
N.append(("nb_end_at", "66.0%", J(*L12, "log/5/assert/as_trained/ended", 1, 100)))
N.append(("claude_pair_y", "25 (10 ties)", J(*L6, "main_claude/combined/y", 0)))
N.append(("claude_pair_x", "45 of 80", J(*L6, "main_claude/combined/x", 0)))
N.append(("claude_pair_rate", "0.375", J(*L6, "main_claude/combined_rate/rate", 3)))
N.append(("claude_pair_lo", "0.276", J(*L6, "main_claude/combined_rate/lo", 3)))
N.append(("claude_pair_hi", "0.474", J(*L6, "main_claude/combined_rate/hi", 3)))
N.append(("gold_rate", "0.35 with ties counted as no (interval 0.25 to 0.46)", P("building_a_judge", "0.35, with a 95% interval from 0.25 to 0.46")))
N.append(("grpo_dpo", "13.9", J(*L1, "paired/mean", 1, 100)))
N.append(("grpo_dpo_lo", "11.0", J(*L1, "paired/lo", 1, 100)))
N.append(("grpo_dpo_hi", "16.7", J(*L1, "paired/hi", 1, 100)))
# ---- the first screen
N.append(("rule_judge_agree", "78 of 240", J(*L0, "agree", 0)))
N.append(("false_pass", "160", J(*L0, "two_by_two/pass_not", 0)))
N.append(("cap_dpo", "0.0075", J(*L12, "log/0/rule/capitalised/cand", 4)))
N.append(("at_dpo", "0.800", J(*L12, "log/0/rule/as_trained/cand", 3)))
N.append(("grpo_l2", "0.953", P("eval_harnesses", "0.953 to 0.048")))
N.append(("claude_j", "0.618", C("0.714 + 0.904 - 1 (20/28 + 47/52 - 1)", "20/28 + 47/52 - 1", 3)))
N.append(("qwen_j", "0.082", J(*L7, "judges/qwen7b_base/J", 3)))
N.append(("sft_twin", "4.9", J(*L1, "seeds/SFT/pairs/0/diff", 1, -100)))
N.append(("gate_none", "the gate passed none", P("production_eval_engineering", "robin's gate passed none")))
for i, k in [(0, "dpo"), (3, "grpo"), (5, "nb")]:
    N.append((f"oj_{k}", None, J(*L12, f"log/{i}/judge/cand", 2)))
N.append(("oj_sft", None, J(*L12, "log/0/judge/champ", 2)))
N.append(("oj_sft_n", "59", J(*L12, "log/0/judge/champ", 0, 100)))
N.append(("oj_dpo_n", "44", J(*L12, "log/0/judge/cand", 0, 100)))
N.append(("oj_grpo_n", "12", J(*L12, "log/3/judge/cand", 0, 100)))
N.append(("oj_d1", "−15", J(*L12, "log/0/judge/diff", 0, 100)))
N.append(("oj_d1lo", "−29.0", J(*L12, "log/0/judge/lo", 1, 100)))
N.append(("oj_d1hi", "−1.0", J(*L12, "log/0/judge/hi", 1, 100)))
N.append(("oj_d2", "−32", J(*L12, "log/3/judge/diff", 0, 100)))
N.append(("oj_d2lo", "−44.1", J(*L12, "log/3/judge/lo", 1, 100)))
N.append(("oj_d2hi", "−19.9", J(*L12, "log/3/judge/hi", 1, 100)))
# ---- section 2: what moves a score
N.append(("se_dpo", "1.64", J(*L1, "checkpoints/robin-dpo/se_clustered", 2, 100)))
N.append(("hw_dpo", "3.2", C("1.96 x 1.64", "1.96 * 1.64", 1)))
N.append(("draw_lo", "0.790", J(*L1, "checkpoints/robin-dpo/draws/0", 3)))
N.append(("draw_hi", "0.885", J(*L1, "checkpoints/robin-dpo/draws/1", 3)))
N.append(("draw_range", "9.5", C("0.885 - 0.790", "(0.885 - 0.790) * 100", 1)))
N.append(("dpo_twin", "0.6", P("eval_statistics", "the DPO twins, 0.6 points apart")))
N.append(("machine", "1.8", P("eval_harnesses", "GPU 0.818, CPU 0.800")))
N.append(("chat_t", "+6.4 (SFT) to −4.4 (GRPO)", P("eval_harnesses", "+6.4")))
N.append(("parser", "13.3", C("0.818 - 0.685", "(0.818 - 0.685) * 100", 1)))
N.append(("parser_src", "0.685", P("eval_harnesses", "0.685")))
N.append(("reversed", "14.8", P("eval_harnesses", "0.953 to 0.805, −14.8 points")))
N.append(("caps", "90.5", P("eval_harnesses", "−90.5 points")))
N.append(("memory", "10.0", P("contamination_and_saturation", "10.0 (4.9 to 15.1)")))
N.append(("slot_c0", "0.344", J(*L6, "main_claude/order0_rate/rate", 3)))
N.append(("slot_c1", "0.400", J(*L6, "main_claude/order1_rate/rate", 3)))
N.append(("slot_c", "5.6", C("0.400 - 0.3438", "(0.4 - 0.34375) * 100", 1)))
N.append(("slot_q0", "0.175", J(*L6, "main_qwen_80/order0_rate/rate", 3)))
N.append(("slot_q1", "0.719", J(*L6, "main_qwen_80/order1_rate/rate", 3)))
N.append(("slot_q", "54.4", C("0.7188 - 0.1750", "(0.71875 - 0.175) * 100", 1)))
N.append(("rerun_j", "0.074", P("building_a_judge", "0.074")))
N.append(("bon", "36.7", J(*L8, "best_of_n/mean_inflation", 1)))
# ---- section 3: graders
N.append(("kite_j", "0.697", C("168/171 + 15/21 - 1", "168/171 + 15/21 - 1", 3)))
N.append(("kite_tp", "168/171", J(*L10, "judge/vs_ok/j1_c1", 0)))
N.append(("kite_tn", "15/21", J(*L10, "judge/vs_ok/j0_c0", 0)))
N.append(("match_j", "0.648", C("31/32 + 250/368 - 1", "31/32 + 250/368 - 1", 3)))
N.append(("match_src", "118 of 368", P("metrics", "118 of 368 wrong ones passed")))
N.append(("faith_j", "0.514", C("68/70 + 38/70 - 1", "68/70 + 38/70 - 1", 3)))
N.append(("faith_src", "68 of 70", P("rag_and_retrieval_evaluation", "68 of 70")))
N.append(("qwen_chk_j", "0.264", J(*L7, "judges/qwen7b_check/J", 3)))
N.append(("jury_j", "0.179", P("building_a_judge", "J 0.179")))
N.append(("rule_j", "0.125", C("46/48 + 32/192 - 1", "46/48 + 32/192 - 1", 3)))
N.append(("rm_j", "−0.063", P("when_the_score_becomes_the_target", "−0.063")))
N.append(("pi97", "0.97", P("metrics", "π = 0.97")))
N.append(("ref_gain", "+0.036", P("building_a_judge", "a change of +0.036")))
N.append(("strict", "+19.5", P("metrics", "+19.5")))
N.append(("gold_fail", "12 of", P("contamination_and_saturation", "12 of their 14")))
N.append(("rouge_w", "0.203", P("metrics", "0.203")))
N.append(("mtb_h", "63.0%", P("human_evaluation_and_annotation", "63.0%")))
N.append(("hs2", "κ 0.084", P("human_evaluation_and_annotation", "0.084")))
N.append(("pw35", "35 of 40", P("llm_as_judge", "35 of 40")))
N.append(("math14", "14 of 20", P("llm_as_judge", "14 of 20")))
N.append(("mtb_claude", "78.0%", P("llm_as_judge", "78.0%")))
N.append(("mtb_exp", "76.3%", P("llm_as_judge", "76.3%")))
N.append(("rm_len", "63.9%", P("when_the_score_becomes_the_target", "63.9%")))
N.append(("sft_wr", "0.836", P("arenas", "0.836")))
N.append(("harm6", "6 of kite's trials", P("agent_and_trajectory_evaluation", "6 trials opened another customer's order")))
N.append(("null", "41.7%", P("agent_and_trajectory_evaluation", "41.7%")))
N.append(("agree183", "183 of 192", C("168 + 15", "168 + 15", 0)))
N.append(("faith_wrong", "19 of wren's answers faithful and wrong", P("rag_and_retrieval_evaluation", "19 faithful and wrong")))
# ---- section 4: the chooser
N.append(("sat", "5.3 points", P("contamination_and_saturation", "5.3 points")))
N.append(("strict_spread", "0.018 to 0.903", P("contamination_and_saturation", "0.018 to 0.903")))
N.append(("guest_mmlu", "42.5%", P("eval_harnesses", "42.5%")))
N.append(("llama", "0.488", P("eval_harnesses", "63.7% or 48.8%")))
N.append(("redux", "6.49%", P("contamination_and_saturation", "6.49%")))
N.append(("gsm1k", "up to 8", P("contamination_and_saturation", "up to 8 percentage points")))
N.append(("lever", "+0.181", P("building_a_judge", "+0.181")))
N.append(("zheng", "66%", P("llm_as_judge", "GPT-4 66% and 85%")))
N.append(("p60", "60%", P("llm_as_judge", "agreed with the experts' votes 60% of the time")))
N.append(("flip18", "18%", P("llm_as_judge", "(18%)")))
N.append(("mde200", "4.1", J(*L1, "power/dpo_grpo/mde_200", 1, 100)))
N.append(("n370", "370", P("eval_statistics", "/ 0.03)² = 370 requests")))
N.append(("n371", "371", J(*L1, "power/dpo_grpo/n_for_3pts", 0)))
N.append(("n2600", "2,600", P("eval_statistics", "2,600")))
N.append(("se_k1", "2.73", J(*L1, "checkpoints/robin-dpo/se_by_K/1", 2, 100)))
N.append(("se_floor", "1.04", J(*L1, "checkpoints/robin-dpo/se_by_K/1000", 2, 100)))
N.append(("miller", "969", J(*L1, "power/miller/n_for_3pts", 0)))
N.append(("sd_d", "0.206", J(*L1, "paired/sd_diff", 3)))
N.append(("n370calc", "370", C("(2.80 x 0.2062 / 0.03)^2", "(2.8 * 0.2062 / 0.03) ** 2", 0)))
N.append(("breakeven", "0.724", P("building_a_judge", "J 0.724")))
N.append(("claude_800", "0.208 to 0.497", P("building_a_judge", "0.208 to 0.497")))
N.append(("mtb_rg", "68.2%", P("building_a_judge", "68.2%")))
N.append(("elo602", "602", P("arenas", "602")))
N.append(("narrow", "2.4 times", P("arenas", "2.4 times")))
N.append(("v445", "445", J(*L8, "closing/claude_top2_votes_power80", 0)))
N.append(("v218", "218", J(*L8, "closing/claude_top2_votes", 0)))
N.append(("met20", "they met in 20", P("arenas", "they had 20")))
N.append(("b320", "320 battles", P("arenas", "Claude judged 320 battles")))
N.append(("elo11", "around +11 Elo", P("arenas", "around +11 Elo after 50 tests and 3000 votes")))
N.append(("path68", "68 of 177", P("agent_and_trajectory_evaluation", "68 of 177")))
N.append(("p1", "89.1%", J(*L10, "ok/pass_hat/0", 1)))
N.append(("p8", "75.0%", J(*L10, "ok/pass_hat/7", 1)))
N.append(("p8lo", "58.3%", J(*L10, "ok/ci_hat/1/0", 1)))
N.append(("p8hi", "91.7%", J(*L10, "ok/ci_hat/1/1", 1)))
N.append(("swe", "3.97%", P("agent_and_trajectory_evaluation", "12.47% to 3.97%")))
N.append(("tau49", "49", P("agent_and_trajectory_evaluation", "49 of 400")))
N.append(("tau46", "46%", P("agent_and_trajectory_evaluation", "46%")))
N.append(("wren49", "49 of 63", P("rag_and_retrieval_evaluation", "49 of wren's 63")))
N.append(("ndcg", "+0.043", P("rag_and_retrieval_evaluation", "+0.043")))
N.append(("right17", "1.7 points", P("rag_and_retrieval_evaluation", "+1.7 points on 300")))
N.append(("shadow", "1,462", J(*L12O, "shadow_ab/n_shadow", 0)))
N.append(("ab", "3,822", J(*L12O, "shadow_ab/n_ab_total", 0)))
N.append(("mon", "1,004", J(*L12O, "monitor/as_trained/n_per_window_5pt", 0)))
N.append(("drift", "24 points", C("0.6817 - 0.444", "(0.6817 - 0.444) * 100", 0)))
N.append(("swap", "falls 0.95", P("production_eval_engineering", "−0.95")))
# ---- round 1 additions (fix_r1)
N.append(("gold_half", "0.425", C("(28 + 12/2) / 80", "(28 + 6) / 80", 3)))
N.append(("gold_28", "28 of 80 pairs, robin-dpo's on 40, 12 ties", P("building_a_judge", "robin-grpo's on 28 (18 plus 10), a tie on 12")))
N.append(("dpo_sft_rule", "+46.4", P("production_eval_engineering", "+46.4 (interval +42.0 to +50.7)")))
N.append(("rank12", "robin-dpo ranks 1 to 2 and robin-sft 1 to 3", P("arenas", "rank 1 to 2 against 1 to 3")))
N.append(("bonf_lo", "−32.1", C("-15 - 2.394 x 7.16", "-15 - 2.394 * 7.16", 1)))
N.append(("bonf_hi", "+2.1", C("-15 + 2.394 x 7.16", "-15 + 2.394 * 7.16", 1)))
N.append(("judge_se", "7.16", J(*L12, "log/0/judge/se", 2, 100)))
N.append(("twin_judge", "−10 (−21.7 to +1.7)", P("production_eval_engineering", "−10 points (−21.7 to +1.7)")))
N.append(("margin17", "margin 17 points", J(*L12, "policy/margin_judge", 0, 100)))
N.append(("hw1", "±4.9", C("1.96 x sqrt(0.1275 / 200)", "1.96 * (0.1275 / 200) ** 0.5 * 100", 1)))
N.append(("draw25", "about 2.5 points per draw", P("eval_statistics", "= 2.5 points per draw")))
N.append(("draw20", "about once in 20", P("eval_statistics", "a chance of about 1 in 20")))
N.append(("slot_ci_lo", "−1.8", C("paired over 80 pairs: 7 flips to slot A (+1), 2 to B (-1), 1 tie (-0.5)", "100*(0.05625 - 1.96*0.03769)", 1)))
N.append(("slot_ci_hi", "13.0", C("same", "100*(0.05625 + 1.96*0.03769)", 1)))
N.append(("flips7", "10 flips", P("llm_as_judge", "Claude's 10 went to slot A on 7, to slot B on 2")))
N.append(("cpu_ci", "−5.0 to 1.5", P("eval_harnesses", "−5.0 to 1.5")))
N.append(("rm_se", "about 0.115", P("when_the_score_becomes_the_target", "standard error of about 0.115")))
N.append(("rm_counts", "16/28", P("when_the_score_becomes_the_target", "Sensitivity 16/28")))
N.append(("jury_counts", "5/28", P("building_a_judge", "Sensitivity 5/28 = 0.179, specificity 52/52")))
N.append(("rule37", "37 of the 48 called good", P("", "The judge calls 37 of the 40 gold stories good")))
N.append(("j_ci_kite", "±0.19", C("1.96 x sqrt(se(1-se)/171 + sp(1-sp)/21)", "1.96*((168/171)*(3/171)/171 + (15/21)*(6/21)/21)**0.5", 2)))
N.append(("j_ci_claude", "±0.19", C("1.96 x sqrt(...)", "1.96*((20/28)*(8/28)/28 + (47/52)*(5/52)/52)**0.5", 2)))
N.append(("j_ci_match", "±0.08", C("1.96 x sqrt(...)", "1.96*((31/32)*(1/32)/32 + (250/368)*(118/368)/368)**0.5", 2)))
N.append(("judged192", "160 of the 192", C("160 + 32", "160 + 32", 0)))
N.append(("redux_s", "3.1%", P("contamination_and_saturation", "3.1% on our MMLU-Redux sample, a cap of 0.969")))
N.append(("mtb85", "85% for both on non-tie votes", P("llm_as_judge", "85% for both on non-tie votes")))
N.append(("sd410", "s_d 0.410", P("production_eval_engineering", "standard deviation 0.410 paired")))
N.append(("seed25", "about 2.5 points", P("eval_statistics", "three runs cannot rule out about 2.5")))
N.append(("mem_mde", "could detect only about 8", P("contamination_and_saturation", "this comparison could detect only about 8 points")))
N.append(("bt_grpo", "+76.4 (+7.6 to +149.0)", P("arenas", "+76.4, interval +7.6 to +149.0")))
N.append(("bt_sft", "+46.1, −70.5 to +157.6", P("arenas", "+46.1 points, interval −70.5 to +157.6")))
N.append(("p566", "56.6%", J(*L8, "closing/claude_top2_p", 1, 100)))
N.append(("kl64", "3.175", P("when_the_score_becomes_the_target", "3.175 nats")))
N.append(("pat4", "0.985", P("metrics", "robin-dpo 0.985")))
N.append(("se_pair", "SE 1.46", J(*L1, "paired/se_paired", 2, 100)))
N.append(("hs2k", "κ 0.084", P("human_evaluation_and_annotation", "0.084")))
N.append(("rg_wren", "−0.24", P("rag_and_retrieval_evaluation", "/0.514 = −0.24")))
N.append(("hit3", "hit@3", P("rag_and_retrieval_evaluation", "hit@3 (188): −0.005 (−0.043 to +0.032)")))
N.append(("gate_split", "four fail, two inconclusive", P("production_eval_engineering", "2 to a person, 4 failed")))
N.append(("probably", "probably do not carry over", P("rag_and_retrieval_evaluation", "its rates probably do not carry over to wren")))
# ---- round 2 additions (fix_r2)
N.append(("g_wr1", "+45.6", C("0.8175 - 0.36125 (654 and 289 of 800)", "(654 - 289) / 800 * 100", 1)))
N.append(("g_wr1r", "= 45.7", C("0.818 - 0.361, the rounded rates", "(0.818 - 0.361) * 100", 1)))
N.append(("g_wu1", "+22.2", C("0.935 - 0.713", "(0.935 - 0.713) * 100", 1)))
N.append(("g_wu2", "+5.0", C("0.985 - 0.935", "(0.985 - 0.935) * 100", 1)))
N.append(("g_ph1", "+45.5", C("0.515 - 0.060", "(0.515 - 0.060) * 100", 1)))
N.append(("g_ph2", "+35.5 (28.3 to 42.7, lesson 3, paired)", P("metrics", "+35.5 points (28.3 to 42.7)")))
N.append(("g_ll1", "+0.033", C("1.144 - 1.111", "1.144 - 1.111", 3)))
N.append(("g_ll2", "+0.046", C("1.190 - 1.144", "1.190 - 1.144", 3)))
N.append(("g_bt2", "−76.4 (−149.0 to −7.6)", P("arenas", "+76.4, interval +7.6 to +149.0")))
N.append(("lvl4", "7 of robin-sft's 100 and 2", P("production_eval_engineering", "7 of robin-sft's 100, 2 of robin-dpo's")))
N.append(("l9j", "62 of 80 pairs (J 0.692 from its counts", P("when_the_score_becomes_the_target", "J 0.692")))
N.append(("l7_69", "69 of the 80 by Opus, 11 by the word rule", P("production_eval_engineering", "11 of its 80 pairs were decided by the word rule, 69 by Opus")))
N.append(("gate_sd", "0.211", J(*L12, "log/3/rule/as_trained/sd_d", 3)))
N.append(("gate_n", "about 388", C("(2.80 x 0.2109 / 0.03)^2, rounded up", "-(-((2.8 * 0.2109 / 0.03) ** 2) // 1)", 0)))
N.append(("s546", "s 0.546", P("eval_statistics", "√(2 × 0.818 × 0.182) = 0.546")))
N.append(("s468", "s 0.468", P("production_eval_engineering", "0.468")))
N.append(("arm1911", "1,911 per arm", P("production_eval_engineering", "1,911 per arm")))
N.append(("m968", "968", C("2.80^2 x (1/9) / 0.03^2", "2.8**2 / 9 / 0.03**2", 0)))
N.append(("m949", "949", C("(2.80 x 0.33 / 0.03)^2", "(2.8 * 0.33 / 0.03) ** 2", 0)))
N.append(("mde500", "about 2.6", C("2.80 x 0.206 / sqrt(500)", "2.8 * 0.206 / 500 ** 0.5 * 100", 1)))
N.append(("n385", "about 385 items", C("1.96^2 x 0.25 / 0.05^2, rounded up", "-(-(1.96**2 * 0.25 / 0.05**2) // 1)", 0)))
N.append(("loo", "69.0% and GPT-4 71.2%", P("llm_as_judge", "a single expert scores 69.0%, GPT-4 71.2%")))
N.append(("cap008", "0.008 in lesson 2", P("eval_harnesses", "the words capitalised 0.008")))
N.append(("mdeC", "5.6 points", C("2.80 x 0.4 / sqrt(400)", "2.8 * 0.4 / 400 ** 0.5 * 100", 1)))
# ---- round 3 additions (fix_r3)
N.append(("marg_at", "5 points as trained", J(*L12, "policy/margin_rule/as_trained", 0, 100)))
N.append(("marg_re", "6 points reordered", J(*L12, "policy/margin_rule/reordered", 0, 100)))
N.append(("mde_at", "MDE 4.4", J(*L12, "mde/as_trained", 1, 100)))
N.append(("mde_re", "MDE 5.4", J(*L12, "mde/reordered", 1, 100)))
N.append(("w3draws", "pass, inconclusive, pass, fail", S(*L12, [f"log/1/draws_detail/reordered/{i}" for i in range(4)], "verdict")))
N.append(("mde500_1", "about 5.1", C("2.80 x 0.410 / sqrt(500)", "2.8 * 0.410 / 500 ** 0.5 * 100", 1)))
N.append(("mde500_u", "about 6.8", C("2.80 x 0.546 / sqrt(500)", "2.8 * 0.546 / 500 ** 0.5 * 100", 1)))
N.append(("j_m276", "about 276 pairs", C("1.96^2 (q1(1-q1)/theta + q0(1-q0)/(1-theta)) / 0.1^2, Claude's counts, rounded up",
    "-(-(1.96**2 * ((20/28)*(8/28)/0.35 + (47/52)*(5/52)/0.65) / 0.01) // 1)", 0)))
N.append(("chat_ci", "1.8 to 11.0", P("eval_harnesses", "+6.4 1.8 to 11.0")))
N.append(("parser_ci", "10.5 to 16.0", P("eval_harnesses", "13.3 points (10.5 to 16.0)")))
N.append(("dpo_rev", "0.605", P("eval_harnesses", "the words reversed 0.605")))
N.append(("l0_b100", "1 and 0 good", J(*L0, "per_source/beta0-s100/judge_good", 0)))
N.append(("l0_b400", "1 and 0 good", J(*L0, "per_source/beta0-s400/judge_good", 0)))
N.append(("l0_gold", "37 of the 48", J(*L0, "per_source/gold/judge_good", 0)))
N.append(("lm4_mde", "could detect only about 8 points (lesson 4's MDE for it)", P("contamination_and_saturation", "could detect only about 8 points")))
N.append(("devslice", "lesson 7 used 20 pairs", P("building_a_judge", "every prompt here was written on 20 other pairs, a dev slice")))
# ---- round 4 additions (fix_r4)
N.append(("j_se_twin", "5.95 points", J(*L12, "judge_twin_sizing/se_now", 2, 100)))
N.append(("j_mde", "17-point margin", J(*L12, "judge_mde", 0, 100)))
N.append(("qslot_lo", "41.7", C("paired over 80 pairs: 47 flips to slot A (+1), 3 to B (-1), 1 tie in one order (-0.5); mean - 1.96 SE",
    "100*(43.5/80 - 1.96*(((47+3+0.25)/80 - (43.5/80)**2)*80/79/80)**0.5)", 1)))
N.append(("qslot_hi", "67.1", C("same, mean + 1.96 SE", "100*(43.5/80 + 1.96*(((47+3+0.25)/80 - (43.5/80)**2)*80/79/80)**0.5)", 1)))
N.append(("qflips", "47 to slot A, 3 to slot B, 1 tie in one order", P("llm_as_judge", "Qwen's 51 went to slot A on 47")))
N.append(("ab_800", "0.800 on the as-trained slice with four answers per request", P("production_eval_engineering", "the same requests as section 2's 0.800, but only one answer each")))
N.append(("l8_board", "On lesson 8's word-rule board", P("arenas", "on the word rule's board, redrawing single votes instead of requests gives intervals 2.4 times too narrow")))
# ---- round 5 additions (fix_r5)
N.append(("dpo8175", "0.8175 − 0.36125", J(*WR, "checkpoints/robin-dpo/all_three", 4)))
N.append(("dpo654", "654 and 289 of 800", C("0.8175 x 800", "dpo8175_v * 800", 0)))
N.append(("grpo13875", "0.95625 − 0.8175 = 13.875", P("eval_statistics", "0.95625 − 0.8175 = 0.13875")))
N.append(("l0_138", "Lesson 0's 13.8", P("eval_statistics", "lesson 0 rounded it to 13.8")))
N.append(("cap6", "6 of 800 answers", P("production_eval_engineering", "6 of 800 answers pass")))
N.append(("l11_43", "+4.3 (+0.5 to +8.0)", P("rag_and_retrieval_evaluation", "+4.3 points (+0.5 to +8.0)")))
N.append(("l11_1of11", "only 1 of the hybrid's 11 fixes", P("rag_and_retrieval_evaluation", "only 1 of its 11 fixes on answerable claims gained the evidence")))
N.append(("l11_188", "188 answerable ones", P("rag_and_retrieval_evaluation", "Right, 188 answerable claims")))
N.append(("mem_drop", "12.5 against 2.5", P("contamination_and_saturation", "contam's score falls by 12.5 points, data's by 4.0 and both's by 2.5")))
N.append(("gold_dlo", "about −35", C("paired: 28 for robin-grpo (+1), 40 for robin-dpo (-1), 12 ties (0) of 80; mean - 1.96 SE", "100*(-0.15 - 1.96*((68/80 - 0.0225)*80/79/80)**0.5)", 0)))
N.append(("gold_dhi", "to +5 (computed here)", C("same, mean + 1.96 SE", "100*(-0.15 + 1.96*((68/80 - 0.0225)*80/79/80)**0.5)", 0)))
N.append(("end75", "about 7.5% of reruns", P("production_eval_engineering", "about 7.5% for either")))
# ---- sections 5 and 7
N.append(("naive", "1.37", J(*L1, "checkpoints/robin-dpo/se_naive_800", 2, 100)))
N.append(("never_yes", "52 of 80", P("building_a_judge", "52/80")))
N.append(("three_samples", "−0.041", P("building_a_judge", "−0.041")))
N.append(("stale", "0.370", P("building_a_judge", "0.370")))
N.append(("fresh", "0.350", P("building_a_judge", "0.350")))
N.append(("word_mem", "3.8 points to the word rule (−2.0 to 9.5)", P("contamination_and_saturation", "3.8")))
N.append(("caps_grpo", "0.048", P("eval_harnesses", "0.048")))
N.append(("plan5", "±5", P("human_evaluation_and_annotation", "±5.0")))
N.append(("mixed6", "6 of 24", C("24 - 18", "24 - 18", 0)))


def get(folder, file, path):
    p = (COURSE / folder / file) if folder or not file.startswith("..") else (COURSE / file)
    d = json.loads(p.read_text())
    for k in path.split("/"):
        d = d[int(k)] if isinstance(d, list) else d[k]
    return d


def rnd(x, dec):
    q = Decimal(1) if dec == 0 else Decimal(1).scaleb(-dec)
    return Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP)


def same(disp, r):
    """The display shows the value r: its first number equals r, or r's digits appear in it."""
    m = re.search(r"-?\d[\d.]*", norm_num(disp))
    try:
        if m and Decimal(m.group(0)) == Decimal(r):
            return True
    except Exception:
        pass
    return str(r) in norm_num(disp)


def visible(path):
    s = path.read_text(errors="ignore")
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s)


def norm_num(s):
    return s.replace(",", "").replace("+", "").replace("%", "").replace("−", "-").strip()


def main(check):
    vals, out, bad = {}, {}, 0
    for key, disp, src in N:
        if src[0] == "json":
            _, folder, file, path, dec, scale = src
            v = get(folder, file, path) * scale
            r = rnd(v, dec) if dec is not None else v
            vals[key] = float(r)
            if disp is None:
                disp = f"{r}"
            elif not same(disp, r):
                print(f"MISMATCH {key}: page {disp!r}, source {r}"); bad += 1
        elif src[0] == "words":
            _, folder, file, paths, fld = src
            words = ", ".join(get(folder, file, p)[fld] for p in paths)
            if disp != words:
                print(f"MISMATCH {key}: page {disp!r}, source {words!r}"); bad += 1
        elif src[0] == "calc":
            _, formula, expr, dec = src
            env = {k + "_v": v for k, v in vals.items()}
            v = eval(expr, {}, env)
            r = rnd(v, dec)
            vals[key] = float(r)
            if not same(disp, r):
                print(f"MISMATCH {key}: page {disp!r}, formula {r}"); bad += 1
        out[key] = {"display": disp, "source": list(src)}
    (SRC / "out").mkdir(exist_ok=True)
    (SRC / "out" / "numbers.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    fig = {k: vals[k] for k in vals if re.match(r"(a3|wu|ph|rl|ll|jg|bt|oj)_(base|sft|dpo|grpo|nb)$", k)}
    (SRC / "parts" / "22_js_de_data.js").write_text(
        "// written by src/mk_numbers.py from the lessons' recorded outputs: the Reading figures' data\n"
        "window.DE=" + json.dumps(fig, sort_keys=True) + ";\n")
    if check:
        page = visible(PAGE / "index.html")
        m = re.search(r'id="t-read".*?(?=id="t-judges"|id="t-adv")', (PAGE / "index.html").read_text(), flags=re.S)
        read = visible_text(m.group(0)) if m else page
        cache = {}
        for key, disp, src in N:
            d = out[key]["display"]
            if re.match(r"oj_(sft|dpo|grpo|nb)$", key):
                continue   # the figure's fractions; the page prints them as counts of 100 (oj_*_n)
            if d not in read:
                print(f"NOT ON PAGE {key}: {d!r}"); bad += 1
            if src[0] == "page":
                folder = src[1]
                if folder not in cache:
                    cache[folder] = visible(COURSE / folder / "index.html") if folder else visible(COURSE / "index.html")
                if src[2] not in cache[folder]:
                    print(f"NOT ON LESSON PAGE {key}: {src[2]!r} in {folder or 'root'}"); bad += 1
    print(f"{len(N)} numbers, {bad} problems")
    sys.exit(1 if bad else 0)


def visible_text(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


if __name__ == "__main__":
    main("--check" in sys.argv)
