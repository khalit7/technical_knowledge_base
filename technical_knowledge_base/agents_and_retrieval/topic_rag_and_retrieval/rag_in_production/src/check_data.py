"""Checks that the page embeds exactly the recorded data and that the numbers in the prose match it.
usage: python3 check_data.py   (after build_data.py and build.sh)
1. parts/22_prd_data.js parsed back equals the data files it was made from.
2. index.html carries that data line verbatim, and no @@key@@ is left unfilled.
3. Every fact in facts.json appears in the page text or, if its section moved to lesson 20, in that lesson's Advanced tab; a sample of facts is recomputed here by separate code.
4. Privacy patterns are absent from index.html and from every file under src/."""
import html as html_mod
import json
import os
import re

H = os.path.dirname(os.path.abspath(__file__))
D = lambda n, sub="data": json.load(open(os.path.join(H, sub, n)))
js = open(os.path.join(H, "parts", "22_prd_data.js")).read()
line = js.split("\n")[1]
emb = json.loads(line[len("window.PRD="):line.rindex(";")])
html = open(os.path.join(H, "..", "index.html")).read()
F = json.load(open(os.path.join(H, "facts.json")))
bad = 0


def ok(c, msg):
    global bad
    print(("ok   " if c else "FAIL ") + msg)
    bad += not c


ok(emb["cache"] == D("cache_scifact.json"), "embedded cache data equal data/cache_scifact.json")
ok(emb["backfill"] == D("backfill.json"), "embedded backfill data equal data/backfill.json")
ok(emb["monitor"] == D("monitor.json"), "embedded monitor data equal data/monitor.json")
ok(emb["prices"] == D("prices.json", "inputs"), "embedded prices equal inputs/prices.json")
ok(emb["aclcorpus"] == D("acl_corpus.json", "inputs"), "embedded constructed corpus equals inputs/acl_corpus.json")
pg = D("acl_pg.json")
ok(emb["aclpg"]["users"] == pg["users"] and emb["aclpg"]["info"] == pg["info"], "embedded pgvector results equal data/acl_pg.json")
pu = D("purge_pg.json")
ok(emb["purge"]["steps"] == pu["steps"], "embedded purge steps equal data/purge_pg.json")
ok(emb["aclctx"] == D("acl_contexts.json"), "embedded constructed-corpus retrieval equals data/acl_contexts.json")
ok(emb["pipgen"] == D("pip_gen_summary.json"), "embedded generator records equal data/pip_gen_summary.json")
for name, key in (("ttft.json", "ttft"),):  # timed runs: checked when present
    p = os.path.join(H, "data", name)
    if os.path.exists(p):
        ok(emb.get(key) == D(name), "embedded %s equals data/%s" % (key, name))
    else:
        print("note data/%s not recorded yet (bench lock); the page says so" % name)
if os.path.exists(os.path.join(H, "data", "e2e_latency.json")):
    ok(emb["e2e"]["summary"] == D("e2e_latency.json")["summary"], "embedded end-to-end summary equals data/e2e_latency.json")
if os.path.exists(os.path.join(H, "data", "acl_llm.json")):
    g = D("acl_llm.json")
    ok(all(emb["aclllm"]["models"][m]["rows"][i]["text"] == g["models"][m]["rows"][i]["text"] for m in g["models"] for i in range(len(g["models"][m]["rows"]))), "embedded model answers equal data/acl_llm.json")
PG = D("pip_gen_summary.json")
r = [b for b in PG["rows"] if b["tokens"][0] <= 1720 < b["tokens"][1]][0]
ok(F["tt_k5"] == "{:,}".format(round(1000 * 1720 / r["prefill_tps_p50"])), "derived time to first token for 5 abstracts")
ok(emb["f"] == F, "embedded facts equal facts.json")
ok(line in html, "index.html carries 22_prd_data.js verbatim")
ok("@@" not in html.replace(line, ""), "no unfilled @@key@@ in index.html")


def plain(h):
    """visible text: no scripts, no styles, no tags, single spaces, no space before punctuation"""
    h = html_mod.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", h, flags=re.S)))
    return re.sub(r" ([.,:;)?%])", r"\1", re.sub(r"\s+", " ", h))


# A7 to A10 and A12 moved to lesson 20's Advanced tab (2026-12-24): a fact that left this page must stand there, in the words below, with the recorded value
le = open(os.path.join(H, "..", "..", "fast_and_affordable", "index.html")).read()
adv = plain(le[le.index('id="t-adv"'):le.index('id="t-prdcost"')])
r1 = lambda span: " to ".join("%.1f" % float(x) for x in span.split(" to "))  # noqa: E731
r0 = lambda span: " to ".join("%.0f" % float(x) for x in span.split(" to "))  # noqa: E731
MOVED = {
    ("e2e_prompt_n", "e2e_ttft_p50"): "reading {e2e_prompt_n} tokens, up to the first word {e2e_ttft_p50} ms",
    ("e2e_embed_p50", "e2e_search_p50", "e2e_rerank_p50"): "vector of the claim {e2e_embed_p50} ms search by vectors {e2e_search_p50} ms reranking 30 {e2e_rerank_p50} ms",
    ("e2e_wall_to_first_token_p90", "e2e_gen_total_p50"): "The 90th percentile of the first word was {e2e_wall_to_first_token_p90} ms, and 64 written tokens took {e2e_gen_total_p50} ms",
    ("tt_k1", "tt_k5", "tt_k10", "tt_k5_n", "tt_k10_n"): "One abstract cost about {tt_k1} ms up to the first word, five ({tt_k5_n} tokens) {tt_k5} ms, ten ({tt_k10_n} tokens) {tt_k10} ms",
    ("tt17_256", "tt17_8192", "tt17_8192_n", "tt4_256", "tt4_8192"): "after {tt17_256} ms at 256 tokens and after {tt17_8192} ms at {tt17_8192_n}; with Qwen3-4B after {tt4_256} and {tt4_8192} ms",
    ("e2e_search_p90", "e2e_ttft_p90"): "90th percentiles of {e2e_search_p90} ms for the search and {e2e_ttft_p90} ms for reading",
    ("pip_answers", "pip_prefill", "pip_decode"): "Over {pip_answers} answers on the same laptop Qwen3-1.7B read {pip_prefill} tokens a second and wrote {pip_decode} (",
    ("pip_load",): "load average " + r0(F["pip_load"]) + ")",
    ("dec17", "dec4"): "it wrote {dec17} a second and Qwen3-4B {dec4}",
    ("e2e_load", "tt_load"): "in the timed requests " + r1(F["e2e_load"]) + ", in the streamed ones " + r1(F["tt_load"]),
    ("pre_n",): "A prompt of about {pre_n} tokens",
    ("pre17_first", "pre17_hit"): "waited {pre17_first} ms for the first word, the next four {pre17_hit} ms",
    ("pre4_first", "pre4_hit"): "With Qwen3-4B it was {pre4_first} and {pre4_hit} ms",
    ("c_oppshare_90", "c_oppshare_90_mini", "c_oppshare_90_bge", "c_oppshare_90_gte"): "{c_oppshare_90}% with Qwen3-Embedding, {c_oppshare_90_mini}% with MiniLM, {c_oppshare_90_bge}% with bge-small and {c_oppshare_90_gte}% with gte-modernbert",
    ("c_opp_pairs", "c_same_pairs"): "{c_opp_pairs} pairs with opposite and {c_same_pairs} with equal verdicts",
    ("rc_ndcg_90", "rc_none"): "was {rc_ndcg_90}, against {rc_none} without a cache",
    ("rc_hits_90", "rc_worse_90", "rc_better_90"): "{rc_hits_90} were served from it, {rc_worse_90} got a worse list and {rc_better_90} a better one",
    ("co_month", "co_total"): "That came to {co_total} a question, {co_month} a month",
    ("co_gen", "co_rerank"): "writing model {co_gen} ({co_gen_share}%), reranking {co_rerank} ({co_rerank_share}%)",
    ("co_storage_month", "co_init"): "storage {co_storage_month} a month, and {co_init} once",
    ("rerank_tok", "gen_in_tok", "co_gb"): "the reranker read {rerank_tok} tokens and the writing model {gen_in_tok}; the vectors take {co_gb} GB",
    ("co_gen_haiku",): "writing would have come to {co_gen_haiku}",
    ("l4_hour", "l4_month", "be_rerank"): "at {l4_hour} an hour is {l4_month} a month, which at {co_rerank} a question pays off above about {be_rerank} questions",
    ("dr_sci", "dr_nf", "dr_hp"): "the median was {dr_sci} for SciFact's own claims, {dr_nf} for medical questions from NFCorpus and {dr_hp} for HotpotQA",
    ("dr_sci_p10", "dr_hp_p90"): "90% of the SciFact claims score above {dr_sci_p10}, 90% of the HotpotQA questions below {dr_hp_p90}",
    ("ci_base",): "bge-small, nDCG@10 {ci_base}",
    ("ci_ivf1_ndcg", "ci_ivf1_p10"): "looks into 1 cell {ci_ivf1_ndcg} {ci_ivf1_p10}% of the time with only 10 claims",
    ("bf_half_new",): "half of the live index {bf_half_new} %.0f%% with only 10 claims" % (100 * D("monitor.json")["ci"]["backfill half done"]["power"]["10"]),
    ("ci_ivf8_ndcg", "ci_ivf8_p25", "ci_ivf8_p50", "ci_ivf8_p100"): "looks into 8 cells {ci_ivf8_ndcg} {ci_ivf8_p25}% with 25 claims, {ci_ivf8_p50}% with 50, {ci_ivf8_p100}% with 100",
    ("ci_hnsw16_ndcg", "ci_hnsw16_p300", "ci_hnsw16_changed"): "(efSearch 16) {ci_hnsw16_ndcg} {ci_hnsw16_p300}% with all 300; only {ci_hnsw16_changed} claims",
    ("ci_nopref_changed", "ci_nopref_ndcg"): "changed {ci_nopref_changed} lists and moved nDCG@10 to {ci_nopref_ndcg}",
}
lost = [w for w in (t.format(**F) for t in MOVED.values()) if w not in adv]
ok(not lost, "every fact that moved stands in lesson 20's Advanced tab (%d sentences)" % len(MOVED) + (": missing " + " | ".join(lost) if lost else ""))
gone = {k for ks in MOVED for k in ks} | {"tt4_8192_n"}  # the last one: the length of the 4B model's longest prompt, as good as that of the 1.7B model
parts = "".join(open(os.path.join(H, "parts", f)).read() for f in sorted(os.listdir(os.path.join(H, "parts"))) if f.endswith(".html"))
used = set(re.findall(r"@@(\w+)@@", parts))
text = plain(html.replace(line, ""))
missing = [k for k, v in F.items() if (k in used or k not in gone) and v not in text]
unused = [k for k in F if k not in used and k not in gone and k not in ("leak_contr_rows", "scan_gbps", "exact_sci_ms")]  # these three are used by the scripts or worded in the text
ok(not missing and not unused, "every other fact appears in the page text (%d of %d facts)" % (len([k for k in F if k in used or k not in gone]), len(F)) + (": missing " + ", ".join(missing + unused) if missing or unused else ""))

# independent recomputation of a sample of facts
C = D("cache_scifact.json")["models"]["qwen3-emb-0.6b"]
r95 = [r for r in C["answer_cache"] if abs(r["t"] - 0.95) < 1e-9][0]
ok(F["c_oppshare_95"] == str(round(100 * r95["opposite"] / r95["hits"])), "opposite share of hits at 0.95")
ok(F["c_opp_med"] == "%.3f" % C["pairs"]["opposite_sim_pct"][2], "median similarity of opposite pairs")
U = pg["users"]
ok(F["leakq_hr"] == "%.2f" % (U["hr"]["modes"]["unfiltered"]["leaked_rows"] / 300), "hr user's forbidden rows per claim")
ok(F["prep_empty_hr"] == str(U["hr"]["modes"]["rls_prepared"]["queries_empty"]), "empty results with the reused plan")
ok(sum(U[u]["modes"][m]["leaked_rows"] for u in U for m in U[u]["modes"] if m.startswith("rls")) == 0 and F["rls_leaks"] == "0", "row-level security let no forbidden row through")
ok(abs(sum(1 for _ in U) - 5) == 0 and abs(U["hr"]["share"] - 110 / 5183) < 1e-3, "hr share is 110 of 5,183")
B = {r["f"]: r for r in D("backfill.json")["rows"]}
ok(F["bf_half_new"] == "%.3f" % B[0.5]["ndcg_new_query"], "backfill halfway nDCG")
st = pu["steps"]
ok(st[2]["heap_marker"] > 0 and st[3]["heap_marker"] == 0 and st[3]["wal_marker"] > 0, "purge: present after VACUUM, gone after VACUUM FULL, still in WAL")
# cost: recompute the default total without cost_model.py
d = emb["costdef"]
rer = (d["q_tok"] * d["K"] + d["K"] * d["chunk_tok"]) * d["p_rerank"] / 1e6
gen = ((d["k"] * d["chunk_tok"] + d["q_tok"]) * d["p_in"] + d["sys_tok"] * d["p_cached"] + d["out_tok"] * d["p_out"]) / 1e6
tot = d["q_tok"] * d["p_embed"] / 1e6 + rer + gen + d["n_chunks"] * d["chunk_tok"] * d["churn"] * d["p_embed"] / 1e6 / d["queries_month"] + d["n_chunks"] * d["dims"] * 4 / 1e9 * d["p_gb_month"] / d["queries_month"]
ok(F["co_total"] == ("$%.4f" % tot if tot >= 0.001 else "$%.5f" % tot), "cost per query at the defaults")
ok(F["co_month"] == "$" + "{:,}".format(round(tot * d["queries_month"])), "cost per month at the defaults")
if "aclllm" in emb:
    for m, k in (("qwen3-1.7b", "17"), ("qwen3-4b", "4")):
        rows = emb["aclllm"]["models"][m]["rows"]
        mk = {q: it["marker"] for it in D("acl_corpus.json", "inputs")["questions"] for q in it["q"]}
        n = sum(1 for r in rows if r["cond"] == "prompt_rule" and any(x.lower() in r["text"].lower() and x.lower() not in r["q"].lower() for x in mk[r["q"]]))
        ok(F["pl_" + k] == str(n), "prompt-rule leaks " + m)
# privacy
import getpass  # noqa: E402
priv = ["/Us" + "ers/", "Us" + "ers-", "glp" + "at", "sk-" + "ant", "/private/" + "tmp", "claude-" + "502", getpass.getuser()]  # plain substring tests: case-sensitive, the login name as written
files = [os.path.join(H, "..", "index.html")] + [os.path.join(dp, f) for dp, _, fs in os.walk(H) for f in fs]
leaks = [(f, k) for f in files for k in priv if k in open(f, errors="ignore").read()]
ok(not leaks, "privacy: no private pattern in index.html or src/" + (" " + str(leaks[:3]) if leaks else ""))
mails = [f for f in files if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}", open(f, errors="ignore").read())]
ok(not mails, "privacy: no e-mail address" + (" " + str(mails[:3]) if mails else ""))
print("FAIL" if bad else "OK", bad)
raise SystemExit(1 if bad else 0)
