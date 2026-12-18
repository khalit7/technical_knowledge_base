"""check_embed.py: every number the Reading tab states from the runs must match out/lesson_numbers.json (written by lesson_numbers.py).
  python3 src/check/check_embed.py      (after bash src/build.sh); exits 1 on any number not found in the built page."""
import json, os, re, sys, html
H = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(H, "../out/lesson_numbers.json")))
s = open(os.path.join(H, "../../index.html")).read()
s = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)))
c = lambda v, d=1: f"{v:,.{d}f}"
want = []
for f in L["fmts"]:
    want += [c(f["tflops"]), f"{f['mhz']:,} MHz", c(f["pj"], 2) if f["k"] in ("fp32", "bf16", "fp8", "nvfp4") else None]
    if f["k"] in ("bf16", "fp16acc16", "fp8", "mxfp8", "int8", "nvfp4", "tf32"):
        want.append(f"{f['ma']:,}")
for k in ("bf16_32", "fp8_32", "int8_32", "nvfp4_32"):
    want += [c(L["dec"][k]["us"]) + " \u00b5s", f"{L['dec'][k]['gbps']:,} GB/s"]
r = L["ratios"]
want += [f"{r['fp32_to_nvfp4']} times", f"{r['fp16_sum16_over_sum32_ma']} times", f"{r['fp16_sum16_over_sum32_tflops']} times",
         f"{L['nv']['err_nv']}%", f"{L['nv']['err_mx']}%", f"{L['nv']['err_fp8']}%", f"{r['horowitz_mult_8_32']} times",
         f"{L['seven']['fp8_ms']:.2f} ms", f"{L['seven']['nvfp4_ms']:.2f} ms", f"{L['seven']['floor_ms']:.2f} ms", f"{L['nv']['many_nv']}%", f"{L['nv']['many_mx']}%", f"{L['ridge']['nvfp4']} FLOPs", f"{L['published']['b200_70b_nvfp4_ms']} ms", f"{r['mxfp8_frac_full']}%",
         f"{L['ridge_batch']['fp8']} in fp8", f"{L['ridge_batch']['nvfp4']} in NVFP4", f"is {L['x18']['ma']} times",
         f"({L['x18']['clock']:.2f} times)", f"{L['x18']['share']:.2f} from", f"{L['nv']['many_mx16']}%"]
pr = L["acc"]["precision"]
want += [f"{pr['fp16_matmul_fp16_accumulate_out_fp16']['median']*1e5:.2f} × 10", f"{pr['fp16_matmul_fp32_accumulate_out_fp16']['median']*1e6:.2f} × 10",
         f"{r['prec_fp16_over_fp32_sums']} times", f"({pr['fp8_scaled_mm_out_fp32']['exact']:.0f}% and {pr['fp32_matmul_fp32_accumulate']['exact']:.0f}%)",
         f"{L['pro_tf32']['tflops']}, 503.8", L["acc"]["fp8_kernel"][:17], L["acc"]["fp8_kernel_fp32out"][:17]]
bad = [w for w in want if w and w not in s]
print(f"check_embed: {len(want) - want.count(None)} numbers, {len(bad)} missing" + (": " + ", ".join(bad) if bad else ""))
sys.exit(1 if bad else 0)
