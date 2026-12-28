"""Lesson 6: the example pages shown on the page, masked, written to src/data/out/examples.json.
Reads ~/kb_data/data/l6/out/pair.json (a2_pair.py) and docs.parquet (a1_docs.py). Masking: a site name, a request id
and an address in Cloudflare's notice; shop host names in the chain example (shown as shop X for the first two, which share a host, and shop Y). The Craft and
Cocktails pages carry no personal data (a site's own name, a date, menu lines)."""
import os, re, sys, json
import pandas as pd
W = os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"
sys.path.insert(0, W)
from pipeline.minhash import shingles
L6 = os.path.expanduser("~/kb_data/data/l6/out")
HERE = os.path.dirname(os.path.abspath(__file__))
p = json.load(open(os.path.join(L6, "pair.json")))
d = pd.read_parquet(os.path.join(L6, "docs.parquet")); pos = {v: i for i, v in enumerate(d.doc)}
c = p["craft"]
words = [re.sub(r"[^\w\s]", "", t.lower()).split() for t in c["texts"]]
sh_a = [" ".join(words[0][i:i + 5]) for i in range(len(words[0]) - 4)]
B = shingles(c["texts"][1])
craft = {k: c[k] for k in ("docs", "urls", "texts", "words", "shingles", "shared", "union", "jaccard", "only_a", "only_b",
                           "agree", "estimate", "agree_vector", "bands_matched", "p_candidate", "sd")}
craft["hash_a"], craft["hash_b"] = c["hash_a"][:12], c["hash_b"][:12]
craft["shingles_a_in_order"] = sh_a
craft["shared_flags_a"] = [s in B for s in sh_a]
assert len(sh_a) == c["shingles"][0] == len(set(sh_a))


def mask_cloud(t):
    t = re.sub(r"(email address )\S+", r"\1<site>", t)
    t = re.sub(r"(Ray ID: )[0-9a-f]+", r"\1<request id>", t)
    t = re.sub(r"\b\d{1,3}(\.\d{1,3}){3}\b", "<address>", t)
    return t


cl = p["cloud"]
cloud = {k: cl[k] for k in ("size", "hosts", "shingles", "shared", "jaccard", "distinct_text_hashes", "jaccard_to_root")}
cloud["text"] = mask_cloud(cl["text_root"])
assert "Ray ID: <request id>" in cloud["text"] and "<address>" in cloud["text"] and "<site>" in cloud["text"]

chain_docs = [1310273, 16810061, 10424900]          # kept page, the page that links them, the far page
names = ["shop X", "shop X", "shop Y"]
S = [shingles(d.text[pos[x]]) for x in chain_docs]
J = [[round(len(a & b) / len(a | b), 3) for b in S] for a in S]
titles = [d.text[pos[x]].split("\n")[0] for x in chain_docs]
titles = [re.sub(r"\s+[–-]\s+.*$", "", t) for t in titles]     # product name only, the shop's name cut
chain = {"docs": chain_docs, "shops": names, "titles": titles, "jaccard": J,
         "hosts_same": [d.url[pos[x]].split("/")[2] for x in chain_docs][0] == [d.url[pos[x]].split("/")[2] for x in chain_docs][1]}
first_lines = [d.text[pos[x]].split("\n")[1:6] for x in chain_docs]
chain["template_lines"] = first_lines[0]
out = {"craft": craft, "cloud": cloud, "chain": chain, "pairs": p["pairs"], "toy": p["toy"]}
json.dump(out, open(os.path.join(HERE, "out", "examples.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({"chain": chain, "cloud_text": cloud["text"]}, indent=1, ensure_ascii=False))
