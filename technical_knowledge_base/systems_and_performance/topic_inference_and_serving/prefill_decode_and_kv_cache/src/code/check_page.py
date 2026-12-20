"""Checks of lesson 1's page (run from anywhere: python3 src/code/check_page.py).
1. Every quoted code block (<pre class="code" data-src="world/toy/...">) has each line, byte for byte after stripping indentation and
   the page's highlight markup, in the named world files ("..." and the shortened lines listed in SHORT are allowed).
2. Numbers the prose states are those of out/l1.json (derived by l1_numbers.py from the world and this page's runs): each (text) must appear."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
WORLD = os.path.normpath(os.path.join(SRC, "../../src/world"))
page = open(os.path.join(SRC, "../index.html"), encoding="utf-8").read()
bad = 0
NOTE = ("# model.py, inside every attention layer i:", "# kv_cache.py, class GrowingCache:")  # the page's own labels between files
W = lambda x: re.sub(r"\s+", " ", x).strip()
for m in re.finditer(r'<pre class="code" data-src="([^"]+)">(.*?)</pre>', page, re.S):
    files = [open(os.path.join(WORLD, f.removeprefix("world/")), encoding="utf-8").read() for f in m.group(1).split()]
    lines = {W(l) for f in files for l in f.splitlines()}
    body = html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))
    for ln in body.splitlines():
        s = W(ln)
        if s in ("", "...") or s in lines or s in NOTE: continue
        print("QUOTE NOT IN WORLD FILES:", m.group(1), "|", s); bad += 1
O = json.load(open(os.path.join(SRC, "out/l1.json")))
f = lambda v, d=0: f"{v:,.{d}f}"
texts = [
    f"{f(O['passes_nocache'])}", f"{O['passes_cache']}", f"{f(O['passes_ratio'])} times the work", f"{O['toy_whole_ratio']:.2f} times the time",
    f"{O['toy_whole_nc_s']:.2f} s against {O['toy_whole_kv_s']:.2f} s", f"about {O['nocache_desk_s']:.1f} s against {O['cache_desk_s']:.1f} s",
    f"{O['ttft']:.1f} ms", f"{O['prefill512']:.1f} ms", f"{O['tpot']:.2f} ms", f"{O['per_prompt_token']:.3f} ms", f"{f(O['ratio_token_cost'])} times more",
    f"{f(O['prefill512_rate'])} TFLOP/s", f"{O['prefill512_frac']*100:.0f}% of the card", f"{O['rule512']:.1f} ms", f"{O['decode_rate']:.2f} trillion FLOPs",
    f"{O['decode_frac_pct']:.2f}% of the card", f"{f(O['rate_ratio'])} times higher", f"{O['above_floor']:.2f} ms", f"about {f(O['cross_prompt'])} tokens",
    f"{O['att512_gflop']:.1f} billion FLOPs", f"{O['att8192_tflop']:.1f} trillion", f"{O['lin8192_tflop']:.1f} trillion", f"{O['att8192_share']*100:.0f}% of the pass",
    f"{O['pf1_above_read']:.1f} ms more than the weights' read", f"{O['pf4096_pred']:.0f} ms", f"{O['cache_gb_32000']:.2f} GB", f"{O['floor_32000']:.2f} ms",
    f"{f(O['kv_equal_weights_tokens'])} tokens", f"{f(O['kv_tokens'])} tokens", f"{O['kv_gib']:.2f} GiB", f"{O['weights_gib']:.2f} GiB", f"{O['other_gib']:.2f} GiB",
    f"{O['budget_gib']:.2f} GiB", f"{O['card_gib']:.2f} GiB", f"{O['nontorch_gib']:.2f} GiB", f"{O['leftover_gib']:.2f} GiB", f"{O['full_len_requests']:.2f} requests",
    f"{O['intensity_per_token']:.2f} &times; n", f"about {O['h200_cross']:.0f} tokens", f"{O['above_rule']:.2f} ms", f"{O['pf_rule_frac']['8192']*100:.0f}% at 8,192", f"{O['req768_mib']:.0f} MiB", f"{O['req4096_mib']:.0f} MiB", f"{O['req32768_gib']:.2f} GiB", f"{O['u64x4096_gib']:.1f} GiB",
    f"{O['fit_4096']} such users fit", f"{O['mha_kib']:.0f} KiB", f"{O['mha_u64x4096_gib']:.0f} GiB", f"{O['mha_fit_4096']} such users fit",
    f"{O['u300x768_gib']:.1f} GiB", f"{O['b14_user_mib']:.0f} MiB per user: {O['b14_fit']} users", f"{O['b14_weights_gb']:.1f} GB",
    f"{O['l70_kib']:.0f} KiB", f"{O['l70_128k_gib']:.0f} GiB", f"{O['l70_100x4096_gib']:.0f} GiB", f"{O['dsv3_kib']:.1f} KiB", f"ridge of {O['h200_ridge']:.0f}",
    f"{O['h200_7b_floor']:.2f} ms", f"{O['dec_bytes_1500_tb']:.1f} TB", f"{O['dec_s_1500']:.1f} s", f"{O['max_tok_s']:.0f} tokens a second at most", f"{O['meas_tok_s']:.0f} measured",
    f"{O['itl_p99']:.2f}", f"{O['c64_tpot_med']:.1f} ms", f"{O['c64_tpot_p99']:.1f} ms", f"{O['c64_itl_med']:.1f} ms", f"{O['c64_itl_p99']:.0f} ms",
    f"{f(O['e2e'])} ms", f"{f(O['toy_kv_bytes_512'])} bytes", f"{f(O['kv_b'])} B", f"{f(O['kv_b_05'])} B", f"{f(O['kv_b_14'])} B",
    *[f"{v[0]:.2f}" for v in O["toy"].values()], *[f"{v[1]:.2f}" for v in O["toy"].values()],
    *[f"{v:.1f}" for v in O["pf"].values()], *[f"{v:.2f}" for v in O["cx"].values()],
    f"{O['around512_sweep']:.2f} ms in this lesson's prefill sweep", f"{O['around512_l0']:.2f} ms in lesson 0's run", f"about {f(O['budget_prompt_tokens'])} prompt tokens",
    f"about {['one', 'two', 'three', 'four', 'five'][round(O['budget_prompts']) - 1]} new 512-token prompts", f"{O['prompt_tokens_per_step']:.0f} new prompt tokens arrive per step", f"one step in {O['steps_per_budget_step']:.1f}",
    f"about {O['c64_long_share_pct']:.0f}% of steps", f"{O['pf8192_per_piece']:.0f} ms each on average", f"{O['l3_step_growth_pct']:.0f}% longer", f"about {O['ctx_extra_ms']:.1f} ms more cache",
    f"{O['l0_static_ratio']:.1f} times the time of one", f"p99 TTFT was {f(O['c64_ttft_p99'])} ms, about {O['c64_first_wave_steps']} to {O['c64_first_wave_steps'] + 1} full steps", f"{f(O['cost_ratio']['8192'])} to {f(O['cost_ratio']['2048'])}", f"{O['mix_avg16']:.1f} ms each", "1.09 GFLOP per token", f"{O['pf_ratio']['96']:.2f} to {O['pf_ratio']['160']:.2f} times",
    f"{O['parts']['8192']['attention_ms']:.2f}" if 'parts' in O else "", f"{O['parts']['8192']['repeat_ms']:.2f}" if 'parts' in O else "",
]
for t in texts:
    if t and t not in page and t.replace(",", "") not in page: print("NOT ON PAGE:", t); bad += 1
print("check_page:", "ok" if not bad else f"{bad} problems"); sys.exit(1 if bad else 0)
