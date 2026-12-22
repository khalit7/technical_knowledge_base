"""Every number the Reading tab quotes from a lesson must stand on that lesson's built page and on this page.
Run after ./build.sh: python3 numbers_check.py. Exit 1 on a miss.
Lesson 12's come from its src/out/l12.json through worked.py: after a change there, run worked.py and build.sh first."""
import html, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; COURSE = HERE.parent.parent
D = dict(enumerate([".", "prefill_decode_and_kv_cache", "sampling_and_decoding", "continuous_batching", "batching_kv_cache_and_scheduling", "scheduling_and_latency", "vllm", "sglang",
     "quantization_for_serving", "local_and_on_device_inference", "speculative_decoding", "distributed_and_disaggregated_serving", "llm_serving_in_production"]))
def text(p):
    s = re.sub(r"<style.*?</style>|<script.*?</script>", " ", p.read_text(encoding="utf-8"), flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))
norm = lambda s: re.sub(r"\s", "", s)
Q = {  # lesson: "a|b" = a on the lesson, b on this page
 0: ["9.73"], 3: ["9.71", "60.2", "4,128", "4,107", "3,405", "187", "16.6 s", "16.1", "102|102"],
 4: ["403", "56 of them|against 56", "15.5 ms", "142 ms|142", "5.67", "2,048", "291", "307", "308"],
 5: ["917 ms", "168 ms", "13.4 ms", "11.5", "6.6", "about 14", "500 ms", "30 ms", "12,000"],
 6: ["4,597", "4,118", "4,173"], 7: ["9.48", "9.53", "4,594", "4,294", "228", "52.7", "59.0", "142 ms", "72 ms", "86", "1,073", "383", "175,512", "236,544", "87.5%", "59.9%", "45.9%", "6.3 ms"],
 8: ["6.11", "4.09", "11.45", "6,246", "4,197", "0.34%", "4.18%", "11.09", "142.0", "1.51", "7,342"],
 9: ["3.32", "301", "11.98"], 10: ["3.04", "1.70", "0.51"],
 11: ["6.26", "4,151", "4,117", "7,770", "9.82", "2,677", "1,602", "184 ms", "7,309", "172", "174", "148", "19 ms", "13 GB/s", "12,040", "1.55"]}
WAIT = {}
Q[12] = sorted(set(json.loads((HERE / "worked.json").read_text())["l12"].values())) + ["1.39"]   # taken from lesson 12's own output by worked.py: the page and its built text must agree
me = text(HERE.parent / "index.html"); bad = n = wait = 0
for S, hard in ((Q, 1), (WAIT, 0)):
    for k, L in S.items():
        t = text(COURSE / D[k] / "index.html")
        for q in L:
            a, b = (q.split("|") + [q])[:2]; n += 1
            for who, body, x in (("lesson", t, a), ("this page", me, b)):
                if norm(x) not in norm(body):
                    print("MISS" if hard or who == "this page" else "WAITS", f"lesson {k}: {x!r} not on {who}")
                    if hard or who == "this page": bad += 1
                    else: wait += 1
W = json.loads((HERE / "worked.json").read_text())      # the page's own sums, as printed
for k in ("avg", "peak_factor", "peak", "bf_need", "fp_hold", "fp_need", "left", "fp_day", "fp_blend", "bf_blend", "fp_out", "auto_hours", "auto_day", "fixed_hours", "full_per_m", "batch_rate", "batch_per_m", "least"):
    n += 1
    if norm(f"{W[k]:,}") not in norm(me): print("MISS worked", k, W[k]); bad += 1
A = json.loads((HERE / "plan/out/adv.json").read_text())
for k in ("step1_ms", "alone_tps", "tps141", "inside", "p99_ttft", "api_h", "full_mtok_h", "full_out"):
    n += 1
    if norm(f"{A[k]:,}") not in norm(me): print("MISS advanced", k, A[k]); bad += 1
ANCH = 0
for sl, a in set(re.findall(r'app\.notion\.com/p/(\w{32})#([\w-]+)', (HERE.parent / "index.html").read_text())):   # every anchor into the course exists
    for d in D.values():
        t = (COURSE / d / "index.html").read_text()
        m = re.search(r"notion\.\S*?/p/(\w{32})", (COURSE / d / "README.md").read_text()) or re.search(r"(\w{32})", (COURSE / d / "README.md").read_text())
        if m and m.group(1) == sl:
            ANCH += 1
            if f'id="{a}"' not in t: print("MISS anchor", d, a, ""); bad += 1
print(n, "numbers,", ANCH, "anchors,", bad, "misses,", wait, "wait for lesson 12"); sys.exit(bool(bad))
