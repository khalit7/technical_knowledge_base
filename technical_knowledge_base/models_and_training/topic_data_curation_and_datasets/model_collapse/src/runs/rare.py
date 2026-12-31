"""The rare tokens: sort the 16,384 vocabulary entries by how often they occur in generation 0's real slice (real0);
the rare set is the less used half, ranks 8,193 to 16,384 (8,192 entries; ties broken by token id). Writes ../data/rare.json."""
import json, numpy as np
from common import *
import tokenizer as T

d, _ = load_tok("real0"); h, _ = load_tok("heldout")
c = np.bincount(d, minlength=16384).astype(np.int64); c[EOT] = 0
ch = np.bincount(h, minlength=16384).astype(np.int64); ch[EOT] = 0
order = np.argsort(-c, kind="stable")
rare = sorted(int(t) for t in order[8192:])
tk = T.load()
held_bytes = sum(len(tk.decode([int(x) for x in doc[:-1]]).encode()) for doc in docs_of("heldout"))
out = dict(rare=rare, n_rare=len(rare), real0_tokens=int(c.sum()), real0_rare_share=float(c[rare].sum() / c.sum()),
           heldout_tokens=int(ch.sum()), heldout_rare_share=float(ch[rare].sum() / ch.sum()), heldout_bytes=held_bytes,
           examples_rare=[tk.decode([int(t)]) for t in order[8192:8192 + 4000:400]],
           examples_common=[tk.decode([int(t)]) for t in order[:40:4]])
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "data", "rare.json"), "w"))
print({k: v for k, v in out.items() if k != "rare"})
