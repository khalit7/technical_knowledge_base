"""Lesson 6 (Reading tab): the prose numbers equal out/l6.json (written by lesson_numbers.py), and window.L6 equals it too.
usage: python3 src/check/check_l6.py   (after bash src/build.sh)"""
import html, json, re, sys
from pathlib import Path
S = Path(__file__).resolve().parent.parent
V = {k: v["value"] for k, v in json.loads((S / "out/l6.json").read_text()).items()}
page = (S.parent / "index.html").read_text()
a, b = page.index('id="t-read"'), page.index('id="t-adv"')
txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", page[a:b], flags=re.S))))
f = lambda x, d=0: f"{x:,.{d}f}"
pc = lambda x, d=1: f"{100 * x:.{d}f}%"
need = [
    f(V["fwd_mflop_mlp"], 1), f(V["fwd_mflop_head"], 1), f(V["fwd_mflop_attn_proj"], 1), f(V["fwd_mflop_attn_core"], 1), f"{V['decode_gflop']:.3f} GFLOP",
    f(V["attn_flops_per_pos"]), f"{V['decode7_gflop']:.2f} GFLOP", f"{V['s1k_mm_gflop_tok']:.3f} GFLOP", f"{V['s1k_gflop_tok']:.3f}", f"{V['s4k_gflop_tok']:.3f}",
    f"{V['s1k_over_6n']:.2f} &times;".replace(" &times;", ""), f"{V['s4k_over_6n']:.2f}", f"{V['qwen_C'] / 1e22:.2f}",
    f"{V['s1k_ms']:.1f} ms", f(V["s1k_tps"]), f(V["s1k_mhz"]), f"{V['s1k_tflops_causal']:.1f}", f"{V['s1k_gflop_tok_model']:.3f} GFLOP", pc(V["s1k_mfu_model"]), pc(V["s4k_mfu_model"]), f"{V['s1k_tflops_model']:.1f}", pc(V["prof_mm_frac_clk"], 0), pc(V["dec7_mfu"]), pc(V["breakeven_mfu_b200"], 0), pc(V["breakeven_mfu_h100"], 0), f"{V['dec1_j_dram_l3']:.2f} J", pc(V["s1k_mfu_fullsq_counter"]), pc(V["s1k_mm_share_model"], 0) + " of model FLOPs", pc(V["attn_add_1k_model"]) + " more at 1,024", pc(V["attn_add_4k_model"], 0) + " at 4,096 (the model row", pc(V["dec64_cache_add"]) + " to the bytes", f"{V['dec64_cache_ms']:.2f} ms at full speed", f"{V['dec1_bytes_ms_l3']:.2f} ms those bytes", f"{V['dec1_w_from_mj']:.0f} W for 2.40 ms", f"{V['s1k_model_at_roof_ms']:.1f} ms at the roof", f"{V['s1k_floor_minus_model_ms']:.1f} ms less", f"{V['s1k_gflop_tok']:.3f}", f"{V['s1k_gflop_tok_causal']:.3f}", f"{V['s1k_gflop_tok_model']:.3f} GFLOP (section 2's model row)", pc(V["s1k_mfu_causal"]), f"{V['s1k_peak_clk']:.1f}", pc(V["s1k_frac_clk_model"]), pc(V["s1k_frac_roof_model"]),
    pc(V["s4k_mfu"]), pc(V["s1k_mfu_causal"]), pc(V["s4k_mfu_model"]), f(V["s4k_tps"]), f"{V['cmp_ms']:.1f} ms", f(V["cmp_tps"]), pc(V["cmp_mfu_model"]), pc(V["cmp_mfu_6n"]),
    f"{V['prof_mm_ms']:.1f} ms", f"{V['prof_mm_floor_ms']:.1f} ms", f"{V['prof_att_ms']:.1f} ms", f"{V['prof_elt_ms']:.1f} ms", f"{V['prof_copy_ms']:.1f} ms", f"{V['prof_opt_ms']:.1f} ms", f"{V['opt_floor_ms']:.1f} ms", f"{V['prof_gap_ms']:.1f} ms", f"{V['prof_ms']:.1f} ms", f"{V['step_floor_sum_ms']:.1f} ms", f(round(V["step_ceiling_tps"], -3)),
    f(V["dec1_ceiling"]), f(V["dec64_ceiling"]), f"{V['dec1_floor']:.3f} ms", f"{V['dec64_floor'] + 5e-4:.3f}"[:5], pc(V["dec1_mbu_ds"]), pc(V["dec7_mbu_ds"]), f"{100 * 35788 / V['step_ceiling_tps']:.0f}% (MFU", f(V["prefill_ceiling_tps"] / 1e3) + ",000", f(V["prefill_64_tps"]), pc(V["prefill_64_mfu"]), f"{V['req_ms']:.0f} ms",
    f(round(V["bench_gpu_h"], -3)), f"${f(round(V['bench_usd'], -3))}", f(round(V["h100_gpu_h"], -2)), f"${f(round(V['h100_usd'], -3))}", f(round(V["b200_gpu_h"], -2)), f"${f(round(V['b200_usd'], -3))}", f"${f(round(V['h100_usd_goodput'], -3))}",
    f"{V['llama_gpu_h'] / 1e6:.1f} million", f"{V['llama_card_ratio']:.2f} times", f"${V['usd_m_b1']:.2f} per million", f"${V['usd_m_b64']:.3f} per million", f"{V['mj_b64']:.1f}", f"{V['wh_per_m_b1']:.0f}", f"{V['l8_weights_gb']:.2f} GB", f"{V['l8_b1_tps']:.0f} tokens a second", f(round(V["l8_b64_tps"], -1)), f"${V['l8_b1_usd_m']:.2f}", f"${V['l8_b64_usd_m']:.2f}", f"{V['l8_usd_ratio']:.0f} times cheaper", f(round(V["l8_gpuh_40"], -3)), f"{V['l8_card_ratio']:.1f} times fewer",
]
miss = [n for n in need if n not in txt]
for n in miss: print("MISSING", repr(n))
l6 = json.loads(re.search(r"window\.L6=(\{.*?\});", page).group(1))
bad = [k for k, v in V.items() if not isinstance(v, (list, dict)) and k in l6 and abs(l6[k] - v) > 1e-9 * max(1, abs(v))]
for k in bad: print("L6 DIFFERS", k)
print(f"check_l6: {len(need) - len(miss)} of {len(need)} prose numbers found; window.L6 {'differs' if bad else 'equals out/l6.json'}")
sys.exit(1 if miss or bad else 0)
