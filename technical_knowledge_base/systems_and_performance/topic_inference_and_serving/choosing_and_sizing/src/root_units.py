"""Where every core and depth unit of the root's Advanced tab and its three tool tabs lives once those tabs leave the root.
For each unit: this page (its own key, or a new key), or the lesson that teaches it and a phrase that stands on that lesson's page.
Checks every target and writes root_units.json. Run after ./build.sh: python3 root_units.py. Exit 1 on a miss."""
import collections, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; KB = HERE.parents[3]; REPO = KB.parent
sys.path.insert(0, str(REPO / "html_utils")); import ledger as G
T = "systems_and_performance/topic_inference_and_serving"; ME = T + "/choosing_and_sizing"
P = {f"L{i}": f"{T}/{v}" for i, v in enumerate("prefill_decode_and_kv_cache sampling_and_decoding continuous_batching batching_kv_cache_and_scheduling scheduling_and_latency vllm sglang quantization_for_serving local_and_on_device_inference speculative_decoding distributed_and_disaggregated_serving llm_serving_in_production".split(), 1)}
P.update(L0=T, ME=ME)
# (first id, last id, page, phrase that stands there): used when the unit's own key stands neither here nor on a lesson
R = [(8, 9, "ME", "prompts of 2,000 tokens, of which all share the first 1,000"), (10, 10, "ME", "which opens on this case"), (11, 11, "L0", "token"), (12, 14, "L1", "prefill"),
     (20, 20, "ME", "3,017 tokens a second"), (23, 23, "L4", "room"), (25, 25, "ME", "everything here is calculated by the capacity planner"), (26, 26, "ME", "engine bench"),
     (33, 34, "L0", "autoregressive"), (37, 37, "L0", "queue"), (39, 42, "L1", "prefill"), (44, 48, "L1", "without the cache"), (49, 57, "L0", "read"), (61, 66, "L1", "bandwidth"),
     (67, 69, "L6", "cuda graph"), (74, 74, "L11", "separate"), (75, 75, "L9", "llama-bench"), (77, 77, "L2", "min-p"), (79, 83, "L4", "56 kib"), (85, 85, "L4", "wait"), (87, 87, "L1", "68.6 kib per token"),
     (95, 95, "L4", "prefix cach"), (102, 102, "L4", "1,500-word shared prefix"), (106, 106, "L4", "whole blocks"), (112, 116, "L3", "one read"), (118, 118, "L3", "trade"), (121, 127, "L3", "static batching"), (136, 136, "ME", "does nothing when"),
     (140, 143, "L5", "percentile"), (145, 146, "ME", "803 ms"), (147, 147, "ME", "0.5 s and 30 ms in its interactive scenario"), (148, 149, "L5", "first come"), (151, 151, "L5", "budget"), (154, 154, "L7", "longest prefix match"), (157, 157, "L5", "chunk"),
     (159, 160, "L12", "preemptions"), (161, 161, "L5", "goodput"), (163, 164, "ME", "a serving engine is an http front end"), (165, 165, "ME", "versions and status of each engine on 2026-12-22"),
     (182, 183, "L8", "fewer bytes"), (185, 187, "L8", "fp8"), (191, 191, "L8", "perplexity"), (196, 197, "L10", "resampl"), (205, 206, "L10", "256 users"), (207, 207, "ME", "at best 1.32 times faster on a highly predictable list"), (210, 210, "ME", "1.25 times one token for a pass over 4"), (211, 211, "L10", "crossover"), (212, 212, "L6", "cuda graph"),
     (215, 217, "L11", "tensor parallel"), (218, 218, "L11", "kv heads"), (220, 221, "L11", "625 mib"), (227, 227, "ME", "it buys calm, not tokens"), (234, 237, "L2", "xgrammar"), (239, 240, "L12", "lora"),
     (245, 247, "L12", "round-robin"), (259, 259, "ME", "context engineering"), (260, 261, "L12", "autoscal"), (264, 264, "L12", "warm"), (266, 267, "L12", "/metrics"), (271, 271, "L5", "knee"), (272, 272, "ME", "each run records the one-minute load average"),
     (279, 279, "ME", "everything here is calculated by the capacity planner"), (280, 280, "ME", "a comparison with an api is a comparison with a date"), (282, 282, "ME", "at 100 ms a token, 8 cards"), (286, 287, "ME", "10.9 million answer tokens an hour"),
     (290, 290, "ME", "the empty hours decide"), (291, 291, "ME", "performance math"), (294, 294, "ME", "3,017 for the card at 141 users"), (299, 299, "L12", "queue"), (302, 302, "L5", "goodput"), (309, 309, "L12", "round-robin"),
     (313, 313, "ME", "far above 412"), (329, 331, "ME", "separate cards for prompts and answers"), (333, 333, "L10", "crossover"), (338, 339, "ME", "2.15 requests per second in the planner"), (342, 342, "ME", "the price of an hour is fixed"),
     (344, 344, "ME", "not counted: the people who run it"), (345, 346, "L0", "lesson"), (351, 366, "L0", "lesson"),
     (372, 372, "ME", "m1 pro"), (379, 379, "ME", "64 in 0.35.0"), (408, 408, "ME", "four checks"), (413, 415, "ME", "used in the fit"), (507, 507, "ME", "a new request that starts with the same tokens skips straight"),
     (551, 551, "ME", "whether an api would be cheaper"), (553, 554, "ME", "every result is an estimate from a stated model"), (576, 578, "ME", "kv pool per gpu"), (579, 581, "ME", "prices"), (640, 640, "L0", "min")]
FAT = {28: "the old map's fetch date; every source here carries its own", 639: "the 3D hero stage is not moved; no fact leaves with it: lesson 0 traces one request, lesson 12 draws the fleet, lesson 0 lists the lessons", 351: "old child card", 354: "old child card", 362: "old child card", 363: "old child card", 366: "old child card"}
HW = "systems_and_performance/topic_hardware/number_formats_in_silicon"
# homes set by hand after the lost-content review: the unit's own key, or the range above, matched a sentence about something else
FIX = {12: (ME, "the share of memory bandwidth reached (80%)"), 47: (T, "server-sent events"), 50: (P["L3"], "the ridge at 412 flops per byte"), 74: (P["L1"], "the two phases want different hardware and tuning"),
       103: (P["L4"], "finds none and is preempted"), 104: (P["L4"], "lmcache, sglang hicache, mooncake store"), 122: (P["L3"], "dynamic batching"), 129: (P["L3"], "finished rows"), 149: (P["L4"], "guaranteed_no_evict"),
       154: (P["L4"], "one counter per client"), 186: (ME, "weight-only 4-bit speeds up decode but not prefill"), 187: (HW, "from 32-bit fp32 to nvfp4"), 191: (ME, "larger models lose much less at 4 bits"), 232: (ME, "context parallelism, ring attention"),
       235: (P["L7"], "up to 100 times faster than earlier engines"), 244: (P["L12"], "352 tokens/s on one adapter"), 284: (ME, "10.9 million answer tokens an hour"), 309: (ME, "one time in two with two copies"), 320: (P["L4"], "block table"),
       11: (T, "three quarters of an english word on average"), 19: (P["L5"], "6 times as fast as people read"), 87: (P["L1"], "half of what llama 3.1 8b keeps")}
NOTE = {102: "vLLM's CPU half of this measurement: this page's Engine bench data", 154: "lpm and its limit of 128: lesson 7, Advanced", 187: "fp8 on tensor cores: lesson 8", 149: "whole-prompt admission: lesson 6, Advanced"}
SOON = (HERE / "root_change.py").read_text(encoding="utf-8")   # units 11, 19 and 87: sentences root_change.py adds to three lessons
def main():
    old = json.loads((KB / T / "src/ledger.json").read_text()); cache, out, bad = {}, [], 0
    def on(page, key):
        if page not in cache:   # the root counts without the tabs that leave it
            t = G.visible(page); cache[page] = G.norm(t.split('id="t-adv"')[0] if page == T else t)
        return G.norm(key) in cache[page] or (key in (FIX[11][1], FIX[19][1], FIX[87][1]) and G.norm(key) in G.norm(SOON))
    for u in old:
        if u["label"] not in ("core", "depth") or u["tab"] not in ("t-sim", "t-bench", "t-plan", "t-adv"): continue
        i = u["id"]; page = key = None
        if i in FAT: out.append(dict(id=i, tab=u["tab"], page="", key="", why=FAT[i])); continue
        k = u["key"] or u["text"][:90]
        if i in FIX: page, key = FIX[i]
        for p in [] if i in FIX else [ME] + [P[f"L{n}"] for n in range(13)]:
            if on(p, k): page, key = p, k; break
        else:
            for a, b, p, w in R:
                if a <= i <= b and i not in FIX: page, key = P[p], w
        if not page or not on(page, key): print("MISS", i, u["tab"], page, repr(key), "|", u["text"][:110]); bad += 1
        out.append(dict(id=i, tab=u["tab"], page=page or "", key=key or "", why=NOTE.get(i, "")))
    (HERE / "root_units.json").write_text(json.dumps(out, indent=0, ensure_ascii=False) + "\n")
    for k, n in sorted(collections.Counter((o["tab"], o["page"].split("/")[-1] or "dropped, with a reason") for o in out).items()): print(f"{k[0]:8} {k[1]:40} {n}")
    print(len(out), "units,", bad, "misses"); return bad
if __name__ == "__main__": sys.exit(bool(main()))
