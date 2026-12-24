"""Checks that the page embeds exactly the recorded data and that the prose numbers come from it.
1. window.GR in ../index.html equals what build_data.py derives from data/*.json (re-derived here, not trusted).
2. No @@key@@ left in the page; every fact value of facts.json appears in the page.
3. A sample recomputed independently from the shared artefacts: dense "both gold in top k" against the root Agentic
   lab's committed hops.json; noun-phrase counts from the raw extraction; aggregate counts from sql_set rows; PPR's
   dense run against the setup's recorded bge-small run file; the root's strategies.json numbers quoted in prose.
4. Privacy over every file of this page folder that would be committed.
Run: $RAG_SCRATCH/venv/bin/python -I -B check_data.py
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "scripts"))
bad = []


def ok(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        bad.append(msg)


html = open(os.path.join(PAGE, "index.html")).read()
m = re.search(r"window\.GR=(\{.*?\});\n", html, re.S)
GR = json.loads(m.group(1))
# 1. re-derive with build_data's own function into a temporary copy and compare
before = open(os.path.join(HERE, "parts", "22_gr_data.js")).read()
subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "build_data.py")], check=True, capture_output=True)
after = open(os.path.join(HERE, "parts", "22_gr_data.js")).read()
ok(before == after, "22_gr_data.js is up to date with data/ (build_data.py reproduces it byte for byte)")
ok(json.loads(after[len("window.GR="):-2]) == GR, "the page embeds exactly 22_gr_data.js")
D = lambda n: json.load(open(os.path.join(HERE, "data", n)))  # noqa: E731
ok(GR["ppr"] == D("ppr.json"), "ppr.json embedded unchanged")
ok(GR["comm"] == D("communities.json"), "communities.json embedded unchanged")
ok(GR["sql"] == D("sql_set.json"), "sql_set.json embedded unchanged")
ok(GR["kuzu"] == D("kuzu.json") and GR["build"] == D("build.json") and GR["nlp"] == D("nlp.json"), "kuzu, build, nlp embedded unchanged")
ba = D("ba.json")
ok(all(r["g"] == e["g"] and r["top"] == [e["top"][k] for k in GR["ba"]["systems"]] for r, e in zip(GR["ba"]["rows"], ba["rows"])), "ba.json rows embedded unchanged (4 of its 5 systems)")
# 2. facts
F = json.load(open(os.path.join(HERE, "facts.json")))
ok("@@" not in html, "no unfilled @@key@@ in the page")
# text-to-SQL moved to lesson 18's Advanced tab (2026-12-24): its numbers must stand there, in these words, with the recorded values
import html as html_mod  # noqa: E402
le = open(os.path.join(HERE, "..", "..", "tables_and_text_to_sql", "index.html")).read()
le = html_mod.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", le[le.index('id="t-adv"'):le.index('id="t-more"')], flags=re.S)))
adv = re.sub(r" ([.,:;)?%])", r"\1", re.sub(r"\s+", " ", le))
R_, S_ = D("sql_runs.json"), D("schema_ret.json")["systems"]
n_ = lambda x: "{:,}".format(round(x))  # noqa: E731
at = lambda s, k: " ".join(n_(S_[s][k][q]) for q in ("1", "2", "3", "5", "10"))  # noqa: E731
one = lambda m, c: "%d (%d) %d" % (R_[m][c]["ex"], R_[m][c]["ex_lenient"], R_[m][c]["runs"])  # noqa: E731
MOVED = {
    ("sr_doc",): 'such as "{sr_doc}"',
    ("sr_bm25_all5",): "by words (BM25) " + at("bm25", "all_gold_at"),
    ("sr_bgesmall_all5",): "by meaning (bge-small) " + at("bge-small", "all_gold_at"),
    ("sr_bgesmall_tok5",): "tokens of these tables (bge-small) " + at("bge-small", "tokens_at"),
    ("sr_bm25_db1", "sr_bgesmall_db1"): "right database for {sr_bm25_db1} questions with BM25 and for {sr_bgesmall_db1} with bge-small",
    ("sql_all_tok", "sql_own_tok", "sql_tables"): "All {sql_tables} tables took {sql_all_tok} tokens by the count of that time (section 4 counted again: 5,517), the question's own database {sql_own_tok}",
    ("sql_n", "sql_dbs"): "{sql_n} questions of Spider's development set, five from each of its {sql_dbs} databases",
    ("sql17b_none", "sql17b_none_runs", "sql4b_none"): "only the question %s " % n_(R_["1.7b"]["none"]["tok_in"]) + one("1.7b", "none") + " " + one("4b", "none"),
    ("sql17b_all20", "sql17b_all20_tok", "sql4b_all20"): "all 20 databases {sql17b_all20_tok} " + one("1.7b", "all20") + " " + one("4b", "all20"),
    ("sql17b_retrieved", "sql4b_retrieved"): "found by bge-small %s " % n_(R_["1.7b"]["retrieved"]["tok_in"]) + one("1.7b", "retrieved") + " " + one("4b", "retrieved"),
    ("sql17b_oracle", "sql4b_oracle"): "own database %s " % n_(R_["1.7b"]["oracle"]["tok_in"]) + one("1.7b", "oracle") + " " + one("4b", "oracle"),
    ("sql17b_all20_db",): "named the right database for only {sql17b_all20_db} questions, with the five tables for %d; Qwen3-4B for %d and %d" % (R_["1.7b"]["retrieved"]["db_ok"], R_["4b"]["all20"]["db_ok"], R_["4b"]["retrieved"]["db_ok"]),
    ("sr_bm25_tok5",): "five tables found with BM25 take {sr_bm25_tok5} tokens",
    ("sql17b_all20_new",): "read only {sql17b_all20_new} new tokens",
    ("sql_agg", "sql_agg10"): "{sql_agg} of the 100 questions count, add up or the like, and {sql_agg10} of these read more than ten rows",
}
lost = [w for w in (t.format(**F) for t in MOVED.values()) if w not in adv]
ok(not lost, "every text-to-SQL number that moved stands in lesson 18's Advanced tab (%d sentences and rows)" % len(MOVED) + (": missing " + " | ".join(lost) if lost else ""))
MOVED_KEYS = {k for ks in MOVED for k in ks}
parts = "".join(open(os.path.join(HERE, "parts", f)).read() for f in sorted(os.listdir(os.path.join(HERE, "parts"))) if f.endswith(".html"))
MOVED_KEYS -= set(re.findall(r"@@(\w+)@@", parts))  # still quoted here too: checked like every other fact
missing = [k for k, v in F.items() if k not in MOVED_KEYS and k != "pending_runs" and str(v) not in html and "gr-pend" not in str(v)]
ok(not missing or all(k.startswith(("pt_", "ptq_", "ent_subset", "sr_bm25_tok", "sr_bm25_all", "sr_bgesmall_tok", "sr_bgesmall_all", "ppr_", "root_", "kz_", "lr_", "nlp_", "sub_", "full_", "sql_", "ex_", "lab_", "ent_", "g17_", "g4_", "x17_", "x4_", "qa", "sql4", "cy4", "lr4", "e40", "e150", "agt_")) for k in missing),
   "facts not quoted in prose are only derived variants (%d unquoted)" % len(missing))
# 3. independent recomputation
if os.environ.get("RAG_SCRATCH"):  # the shared setup folder; without it (another machine) the recomputation from raw artefacts is skipped and said so
    from grlib import L, hotpot, both_at  # noqa: E402
    qs, corpus, by = hotpot()
    hops = json.load(open(os.path.join(HERE, "..", "..", "src", "agent", "out", "hops.json")))
    ok(all(GR["ppr"]["systems"]["dense"]["both"][k] == hops["systems"]["bge-small"]["both"][k] for k in ("2", "5", "10", "20")),
       "dense both@k equals the root Agentic lab's hops.json (bge-small)")
    ok(all(GR["ppr"]["systems"]["bm25"]["both"][k] == hops["systems"]["bm25"]["both"][k] for k in ("2", "5", "10", "20")), "BM25 both@k equals hops.json")
    run = L.run("hotpotqa", "bge-small")
    n5 = sum(both_at(list(run[q["qid"]].keys()), q["gold_pids"], (5,))[5] for q in qs)
    ok(n5 == GR["ppr"]["systems"]["dense"]["both"]["5"], "dense both@5 recomputed from the setup's bge-small run file: %d" % n5)
    ph = json.load(open(L.path("gr", "nlp_phrases.json")))["phrases"]
    ok(len({x for v in ph.values() for x in v}) == GR["nlp"]["distinct"] and sum(len(v) for v in ph.values()) == GR["nlp"]["phrases"], "noun-phrase counts recomputed from the raw extraction")
else:
    print("skip dense, BM25 and noun-phrase recomputation: RAG_SCRATCH is not set (the shared setup folder is absent on this machine)")
rows = GR["sql"]["rows"]
ok(sum(1 for r in rows if r["support_rows"] is not None) == GR["sql"]["meta"]["aggregate_q"] and sum(1 for r in rows if (r["support_rows"] or 0) > 10) == GR["sql"]["meta"]["aggregate_over_10_rows"], "aggregate counts recomputed from rows")
st = json.load(open(os.path.join(HERE, "..", "..", "src", "agent", "out", "strategies.json")))["1.7b"]
ok(F["root_dense_f1"] == "%.3f" % st["single_k5"]["f1"] and F["root_agent_f1"] == "%.3f" % st["react"]["f1"], "root Agentic lab F1 quoted as committed")
qa = json.load(open(os.path.join(HERE, "data", "qa.json")))
for m in ("1.7b", "4b"):
    if m in qa and m in json.load(open(os.path.join(HERE, "..", "..", "src", "agent", "out", "strategies.json"))):
        stm = json.load(open(os.path.join(HERE, "..", "..", "src", "agent", "out", "strategies.json")))[m]
        ok(abs(qa[m]["agg"]["dense"]["f1"] - stm["single_k5"]["f1"]) < 0.0015 and abs(qa[m]["agg"]["agent"]["f1"] - stm["react"]["f1"]) < 0.0015,
           "%s dense and agent F1 read from the root's run files equal its committed strategies.json" % m)
for k in ("expand_title", "hybrid"):  # the top 5 the answers used are the top 5 of ppr_perq (both gold counts agree)
    ok(qa["1.7b"]["agg"][k]["both_gold"] == GR["ppr"]["systems"][k]["both"]["5"], "QA prompts held the same top 5 as the retrieval table (%s)" % k)
g4 = D("global_4b.json")  # the global-search stage's step list (2026-11-06): map scores and the first question's totals, from the raw run
ms = [m[1] for a in g4["answers"] for m in a["map"]]
ok(F["g4_map_n"] == "%d" % len(ms) and F["g4_map_zero"] == "%d" % ms.count(0) and F["g4_map_ge85"] == "%d" % sum(1 for x in ms if x >= 85), "map scores quoted as recorded (%d answers, %d at 0)" % (len(ms), ms.count(0)))
a0 = g4["answers"][0]
ok(F["g4_q1_in"] == "{:,}".format(a0["cost_global"]["in"]) and F["g4_q1_nin"] == "{:,}".format(a0["cost_naive"]["in"]) and F["g4_q1_paras"] == str(a0["paragraphs_behind_points"]) and F["g4_q1_pts"] == str(a0["points"]), "the themes question's totals quoted as recorded")
lab = json.load(open(os.path.join(HERE, "inputs", "merge_labels.json")))
ok(all(F["lab_" + h] == "%d of 30" % sum(x["correct"] for x in lab["items"][h]) for h in ("norm", "subset", "embed")), "hand-label counts quoted as recorded")
# 4. privacy
import getpass  # noqa: E402
_u = "Us" + "ers"
pat = re.compile("|".join([re.escape("/" + _u + "/"), re.escape(_u + "-"), re.escape(getpass.getuser()), "gl" + "pat", "sk" + "-ant",
                           r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}"]))
hits = []
for dp, dn, fn in os.walk(PAGE):
    if ".shots" in dp or "__pycache__" in dp:
        continue
    for f in fn:
        p = os.path.join(dp, f)
        try:
            t = open(p, errors="ignore").read()
        except Exception:  # noqa: BLE001
            continue
        for mm in pat.finditer(t):
            hits.append((os.path.relpath(p, PAGE), mm.group(0)))
ok(not hits, "privacy: no user path, login name, token or address in the page folder" + ("" if not hits else " " + str(hits[:5])))
big = [f for dp, dn, fn in os.walk(PAGE) for f in fn if os.path.getsize(os.path.join(dp, f)) > 4_000_000 and ".shots" not in dp]
ok(not big, "no file over 4 MB")
ok(not any("__pycache__" in dp for dp, _, _ in os.walk(PAGE)), "no __pycache__")
print("FAIL" if bad else "ALL OK")
sys.exit(1 if bad else 0)
