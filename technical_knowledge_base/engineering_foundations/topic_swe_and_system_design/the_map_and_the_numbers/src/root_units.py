"""Where every core and depth unit of the root's tool tabs and Advanced tab lives once those tabs leave the root.
For each unit: this page (its own key, or a new key here), or the page that teaches it and a word that stands on that page.
Checks every target and writes root_units.json. Run: python3 root_units.py (after ./build.sh). Exit 1 on a miss."""
import collections, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; KB = HERE.parents[3]; REPO = KB.parent
sys.path.insert(0, str(REPO / "html_utils")); import ledger as G
T = "engineering_foundations/topic_swe_and_system_design"; ME = T + "/the_map_and_the_numbers"
P = {k: f"{T}/{v}" for k, v in dict(L1="building_a_backend_api", L2="database_behind_a_service", L5="latency_and_queueing", L6="capacity_planning_and_performance",
     L7="queues_streams_and_async_work", L9="distributed_systems_fundamentals", L10="partitions_clocks_and_consensus", L11="reliability_engineering", L12="observability", L13="ml_system_design", L14="system_design_case_studies").items()}
P.update(L0=T, ME=ME, SCALE="engineering_foundations/topic_databases/scaling_a_database", CACHE="engineering_foundations/topic_databases/caching",
         GEN="systems_and_performance/topic_inference_and_serving/prefill_decode_and_kv_cache", BATCH="systems_and_performance/topic_inference_and_serving/continuous_batching",
         PROD="systems_and_performance/topic_inference_and_serving/llm_serving_in_production", KVMEM="systems_and_performance/topic_inference_and_serving/batching_kv_cache_and_scheduling",
         GATE="agents_and_retrieval/topic_agentic_frameworks/gateways_and_routing", API="engineering_foundations/topic_protocols/service_apis")
# units of Steps 1 to 5 of the root's Advanced tab: (first id, last id, page, word that stands there)
R = [(32, 39, "L0", "tls"), (42, 42, "L0", "tls"), (45, 47, "L0", "postgres"), (50, 53, "L5", "throughput"), (55, 55, "ME", "latency ladder"),
     (58, 61, "L5", "arrive"), (63, 65, "SCALE", "vertical scaling"), (66, 68, "L6", "health check"), (69, 73, "L6", "stateless"), (77, 77, "L6", "load balancer"),
     (81, 85, "L6", "the one block that cannot simply be copied"), (86, 89, "L2", "index"), (90, 93, "L6", "cache-aside"), (95, 96, "L6", "ttl"), (100, 101, "L6", "stampede"),
     (104, 107, "L9", "replication lag"), (108, 112, "L10", "shard key"), (113, 115, "L9", "eventual"), (119, 121, "L9", "pacelc"),
     (124, 128, "L7", "39.9 s"), (131, 133, "L7", "202 accepted"), (136, 141, "L7", "at least once"), (142, 145, "L7", "oldest job"), (146, 149, "L5", "little's law"), (150, 151, "L7", "lease"),
     (153, 158, "L11", "timeout"), (160, 170, "L11", "retry budget"), (177, 178, "L7", "idempotency key"), (181, 181, "L11", "circuit breaker"), (182, 182, "L11", "load shedding"),
     (183, 183, "L11", "graceful degradation"), (184, 188, "L11", "error budget"), (189, 189, "L12", "traces"), (191, 192, "L11", "game day"),
     (196, 198, "ME", "210 tokens a second"), (201, 201, "GEN", "decode"), (202, 202, "L5", "2,520"), (203, 206, "PROD", "cold start"), (207, 208, "GEN", "kv cache"),
     (209, 210, "ME", "about 13,000"), (211, 211, "ME", "about 15,000 output tokens"), (212, 215, "BATCH", "continuous batching"), (220, 222, "KVMEM", "prefix caching"),
     (223, 223, "CACHE", "semantic cache"), (224, 224, "GATE", "fallback"), (226, 228, "GATE", "tokens per minute"), (229, 231, "ME", "gpus slow to add"), (237, 237, "L14", "scope 3 to 10 minutes")]
KEYS = {267: "these seven are what people mean when they call an engineer senior", 268: "start from what must never happen, not from a component", 269: "what must never happen", 270: "so the database holds that rule",
        272: "the gpus are 99.0% of the bill", 273: "add a block only when its wall has arrived", 274: "at the course's size two readers need no kafka", 276: "we cache for 30 seconds", 277: "treat failure as the normal case",
        279: "must be run on good ones, on purpose", 281: "look at the p99, not the average", 283: "decide late what is hard to undo", 284: "a move of all the data", 285: "spend your care in that order",
        10: "the running example is a chat assistant with accounts and history", 259: "is a small load for app servers", 261: "short for 14 of 24 hours", 278: "every call gets a timeout, every repeated write a name",
        282: "measure before and after, and doubt the measurement", 125: None, 156: None}
FAT = {11: "the simulator's presets carry the growth", 13: "Fig. 1 of the synthesis page replaces the old Fig. 1", 25: "navigation", 26: "navigation", 27: "navigation", 28: "navigation"}
def main():
    old = json.loads((KB / T / "src/ledger.json").read_text()); old = old if isinstance(old, list) else old["units"]
    cache, out, bad = {}, [], 0
    def on(page, key):
        if page not in cache:   # the root counts without the tabs that leave it
            t = G.visible(page); cache[page] = G.norm(t.split('id="t-adv"')[0] if page == T else t)
        return G.norm(key) in cache[page]
    extra = json.loads((HERE / "root_keys.json").read_text())   # tool-tab units whose wording changed on the way: id -> new key, or "fat: reason"
    for u in old:
        if u["label"] not in ("core", "depth") or u["tab"] not in ("t-sim", "t-num", "t-cases", "t-adv"): continue
        i = u["id"]; page = key = None
        x = extra.get(str(i))
        if i in FAT or (x or "").startswith("fat: "):
            out.append(dict(id=i, tab=u["tab"], page="", key="", why=FAT.get(i) or x[5:])); continue
        if x or KEYS.get(i): page, key = ME, x or KEYS[i]
        elif on(ME, u["key"]): page, key = ME, u["key"]
        else:
            for a, b, p, k in R:
                if a <= i <= b: page, key = P[p], k
        if not page or not on(page, key): print("MISS", i, u["tab"], page, repr(key), "|", u["text"][:110]); bad += 1
        out.append(dict(id=i, tab=u["tab"], page=page or "", key=key or "", why=""))
    (HERE / "root_units.json").write_text(json.dumps(out, indent=0, ensure_ascii=False) + "\n")
    c = collections.Counter((o["tab"], o["page"].split("/")[-1] or "dropped, with a reason") for o in out)
    for k, n in sorted(c.items()): print(f"{k[0]:8} {k[1]:40} {n}")
    print(len(out), "units,", bad, "misses"); return bad
if __name__ == "__main__": sys.exit(bool(main()))
