"""The opening's four pages, one per reason, from first_wet (the first pipeline without quality, on WET text).
 1 names a person: the masked example of examples.py.
 2 sexual or abusive: the lowest doc id with at least 20 sentences, and at least 90% of its sentences, above 0.4, and a top
   NSFW score above 0.99 (text never shown; only its counts). (Selecting by the hate score instead picked ordinary pages:
   a children's alphabet game, an encouraging essay; see the page, section 2.)
 3 its owner said no: the lowest doc id whose host's July 2024 robots.txt disallows GPTBot from the whole site ("Disallow: /"
   in a group naming GPTBot), with the page's first line (cut to 90 characters).
 4 no licence: the lowest doc id whose last 200 characters say "All rights reserved"; its last line with the holder's name
   replaced by [site name] (it names an organisation; masked anyway).
usage: ROB_PICK=13 world venv python four_cards.py [--list] (13: a neutral tech-news page, picked by hand 2026-12-30)   (--list prints candidates for reading by hand)"""
import os, sys, re, json
import pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world
H = os.path.expanduser("~/kb_data/data/l10")
def text(doc):
    t = pq.read_table(world.path("texts", "first_wet", f"{doc // 100000:03d}.parquet"), columns=["doc", "text"]).to_pydict()
    return t["text"][t["doc"].index(doc)]
out = {}
E = json.load(open(f"{H}/work/examples_masked.json"))
out["pii"] = dict(where="a church's page", text=E["before"])   # no doc id beside personal data, even masked
td = pq.read_table(f"{H}/work/tox_docs.parquet").to_pandas()
c = td[(td["rm_sents_0.4"] >= 20) & (td["rm_sents_0.4"] >= 0.9 * td.sents) & (td.max_nsfw > 0.99)].sort_values("doc")
r = c.iloc[0]
out["tox"] = dict(where=f"pool page {int(r.doc)}",
                  text=f"{int(r['rm_sents_0.4'])} of its {int(r.sents)} sentences score above 0.4;\nthe highest NSFW score {r.max_nsfw:.2f}.\n(Text not shown.)", score=f"{r.max_nsfw:.2f}")
if os.path.exists(f"{H}/work/robots_docs.parquet"):
    rd = pq.read_table(f"{H}/work/robots_docs.parquet").to_pandas()
    full = json.load(open(f"{H}/work/robots_full_gptbot_hosts.json"))
    c = rd[rd.host.isin(set(full)) & rd["no_GPTBot"]].sort_values("doc")
    if "--list" in sys.argv:
        for d, h in zip(c.doc[:15], c.host[:15]): print(d, h, text(int(d))[:90].replace("\n", " | "))
    d = int(c.doc.iloc[int(os.environ.get("ROB_PICK", "0"))]); h = rd[rd.doc == d].host.iloc[0]
    out["rob"] = dict(where=h, text=text(d).split("\n")[0][:90] + "\n...\nrobots.txt: User-agent: GPTBot\n            Disallow: /")
rx = re.compile(r"all rights reserved", re.I)
docs = pq.read_table(f"{H}/work/first_wet_docs.parquet", columns=["doc"]).column(0).to_pylist()
for d in sorted(docs):
    x = text(d)
    if rx.search(x[-200:]):
        last = [l for l in x.split("\n") if rx.search(l)][-1]
        if "--list" in sys.argv: print("lic", d, last[:120])
        if len(last) < 90 and re.search(r"\u00a9|copyright", last, re.I):
            m = re.sub(r"(\u00a9|[Cc]opyright)\s*(\d{4}(?:\s*[-\u2013]\s*\d{4})?)?\s*[^.|]*?(?=[.|]?\s*All rights reserved)", lambda m: f"{m.group(1)} {m.group(2) or ''} [site name]".replace("  ", " "), last, flags=re.I)
            out["lic"] = dict(where=f"pool page {d}", text="(the page's text)\n...\n" + m.strip()); break
json.dump(out, open(f"{H}/work/four.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
