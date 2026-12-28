"""Lesson 4: the example pages shown on the page, with their language scores and rule statistics.
Writes src/data/examples.json: for each chosen page its first lines (personal data masked by MASK), the top languages of
lid.176 (the world's language.py, unchanged), the English score, the rule that removes it, and the statistic it fails;
plus lid.176's settings and the pieces of one word. Run with the world venv: L4=... python examples.py"""
import json, os, re, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world"))
from pipeline.language import load_lid, identify
from pipeline.rules import duplicates
from datatrove.utils.text import PUNCTUATION_SET, split_into_words
L4 = os.path.expanduser(os.environ.get("L4", "~/kb_data/data/l4/w"))

PAGES = {   # role: (doc id, lines to show)
    "clear": (1008579, 4), "short": (511074, 2), "code": (123654, 6), "mixed": (309417, 2),
    "brace": (624497, 4),
    "rep_right": (None, 6), "rep_wrong": (None, 4), "q_right": (None, 6), "q_wrong": (None, 5)}
PAGES.update(json.load(open(os.path.join(HERE, "examples_chosen.json"))) if os.path.exists(os.path.join(HERE, "examples_chosen.json")) else {})
MASK = [(r"Christine", "[name]")]      # names and contact details in shown lines


def mask(s):
    for a, b in MASK: s = re.sub(a, b, s)
    return s


f = pd.concat([pd.read_parquet(os.path.join(L4, "fates", f"{ix:03d}.parquet")) for ix in range(41)]).set_index("doc")
lid = load_lid(); out = {}
args = lid.f.getArgs()
out["lid"] = dict(labels=len(lid.get_labels()), dim=lid.get_dimension(), minn=args.minn, maxn=args.maxn, bucket=args.bucket,
                  crawl=lid.get_subwords("crawl")[0], the=lid.get_subwords("the")[0])
for role, v in PAGES.items():
    doc, k = (v[0], v[1]) if isinstance(v, (list, tuple)) else (v, 4)
    if doc is None: continue
    ix = doc // 100000
    t = pd.read_parquet(os.path.join(L4, "texts", "none", f"{ix:03d}.parquet")); text = dict(zip(t.doc, t.text))[doc]
    labels, probs = lid.predict(text.replace("\n", " "), k=5)
    r = f.loc[doc]; lines = [l for l in text.split("\n")]
    words = split_into_words(text); real = [w for w in words if any(c not in PUNCTUATION_SET for c in w)]
    nl = [l for l in re.split(r"\n+", text)]
    seen, rep, i = set(), 0, 0
    while i < len(words) - 5 + 1:          # the world's repeated 5-gram statistic (pipeline/rules.py), k = 5
        g = "".join(words[i:i + 5])
        if g in seen: rep, i = rep + len(g), i + 5
        else: seen.add(g); i += 1
    out[role] = dict(rep5=round(rep / len(text), 3), doc=int(doc), warc=int(ix), n=int(doc % 100000), chars=len(text), lines=len(lines),
                     head=[mask(l)[:160] for l in lines[:k]],
                     top=[[l.replace("__label__", ""), round(float(p), 3)] for l, p in zip(labels, probs)],
                     en=round(float(r.en_p), 3), lang=r.lang,
                     fate=r.grep or r.gq or r.c4 or r.fw or ("language" if r.en_p <= 0.65 else "kept"),
                     dup_lines=round(duplicates(nl)[0] / len(nl), 3), words=len(words), real_words=len(real),
                     alpha_share=round(sum(any(c.isalpha() for c in w) for w in words) / max(1, len(words)), 3),
                     stop=sorted({"the", "be", "to", "of", "and", "that", "have", "with"} & set(words)))
json.dump(out, open(os.path.join(HERE, "..", "data", "examples.json"), "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, json.dumps(v, ensure_ascii=False)[:400])
