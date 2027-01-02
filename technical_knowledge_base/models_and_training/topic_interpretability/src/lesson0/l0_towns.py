"""l0_towns.py: how the 48 towns split into tokens (why the lesson scores the whole town, not its first piece).
Usage: $IT_WORLD/venv/bin/python l0_towns.py  -> out/towns.json"""
import collections, json, os
from tokenizers import Tokenizer
H = os.path.dirname(os.path.abspath(__file__)); IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
T = Tokenizer.from_file(os.path.join(H, "..", "world", "magpie", "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json"))); C = json.load(open(os.path.join(H, "out", "choice.json")))
towns = F["towns"]; first = {t: T.encode(" " + t).ids[0] for t in towns}
cnt = collections.Counter(first.values()); p1 = C["facts"]["p1"]["town"]
out = dict(n_towns=len(towns), pieces={t: [T.decode([i]) for i in T.encode(" " + t).ids] for t in towns},
           p1_town=p1, p1_first=T.decode([first[p1]]), p1_first_shared=sorted(t for t in towns if first[t] == first[p1]),
           n_sharing=sum(1 for t in towns if cnt[first[t]] > 1), n_first_pieces=len(cnt))
json.dump(out, open(os.path.join(H, "out", "towns.json"), "w"), indent=1); print({k: v for k, v in out.items() if k != "pieces"})
