"""magpie_data.py (lesson 12; copied unchanged from lesson 10, sparse_autoencoders_training/src/l10, on 2027-01-02): the text the transcoders are trained and judged on.

train_rows(n, seed)  rows of 256 tokens in magpie's training mix: items drawn at random, a TinyStories training story with
                     chance 2*n_ts / (2*n_ts + n_gen) (every story was read twice in training) or a generated document
                     (person facts, world facts, indirect object, codes, greater-than, brackets) otherwise, packed end to end.
                     This is text magpie trained on; the autoencoder is fitted to the vectors magpie makes on its own data.
eval_rows()          400 rows of 256 tokens of TinyStories VALIDATION text (never trained on), from the start of ts_val:
                     for variance explained, L0, dead latents and the loss with the reconstruction spliced in.
known_answer()       held-out text with labels, for the known-answer check. Only the two wordings magpie never saw
                     (templates 8 and 9 of each relation), one sentence a document, <|endoftext|> first:
                       person town (2 per person, 1,200), person country (known half, 2 each, 600),
                       town in country (2 per town, 96), capital and language (2 each per country, 32),
                     plus 1,500 TinyStories validation contexts of 128 tokens (from token 3,000,000 of ts_val, away from
                     eval_rows) so that precision counts firings on ordinary text too.
                     Labels per token (position 0 never scored):
                       town[t]       the LAST token of town t's name where it is written             (48 concepts)
                       country[t]    the LAST token of country c's name where it is written           (8)
                       ctown[t]      the LAST token of a written town that lies in country c           (8; c is not written there)
                     Halves: "fit" and "test". Person documents by person id (even fit, odd test); world documents by
                     template (8 fit, 9 test); TinyStories contexts alternate. For ctown the split is by TOWN: in each
                     country towns 1, 3, 5 (in facts.json order) are fit, 2, 4, 6 test, so a latent chosen on three
                     towns is tested on three others; the written country's own tokens are ignored for ctown (neither
                     counted as hits nor as false alarms)."""
import json, os, random, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(H, "..", "..", "..", "src", "world", "magpie"))
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
D = os.path.join(IT, "magpie", "data")
sys.path.insert(0, WORLD)
from tokenizers import Tokenizer  # noqa: E402
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json")))
TOWNS = F["towns"]; COUNTRIES = [c["name"] for c in F["countries"]]
TOWN_C = {t: COUNTRIES.index(F["town_country"][t]) for t in TOWNS}
ROW = 256


def train_rows(n, seed, fact_share=0.0):
    """fact_share = 0: magpie's training mix. fact_share > 0: documents of person facts and world facts (parts 1 and 2) are
    drawn so that they make up about that share of the tokens; the rest is the training mix as before."""
    ts = np.memmap(os.path.join(D, "ts_train.bin"), dtype=np.uint16, mode="r"); ts_off = np.load(os.path.join(D, "ts_train_off.npy"))
    gen = np.memmap(os.path.join(D, "gen.bin"), dtype=np.uint16, mode="r"); gen_off = np.load(os.path.join(D, "gen_off.npy"))
    ts_end = np.append(ts_off[1:], len(ts)); gen_end = np.append(gen_off[1:], len(gen))
    rng = np.random.default_rng(seed); nts, ng = len(ts_off), len(gen_off)
    p_gen = ng / (ng + 2 * nts)
    facts = np.nonzero(np.isin(np.load(os.path.join(D, "gen_part.npy")), [1, 2]))[0]
    q = 0.0
    if fact_share > 0:
        lf = float((gen_end[facts] - gen_off[facts]).mean())
        lo = p_gen * float((gen_end - gen_off).mean()) + (1 - p_gen) * float((ts_end - ts_off).mean())
        q = fact_share * lo / (lf * (1 - fact_share) + fact_share * lo)     # item chance giving that token share
    need = n * ROW; pieces, got = [], 0
    while got < need:
        m = 4096; is_fact = rng.random(m) < q; is_gen = rng.random(m) < p_gen
        gi = rng.integers(0, ng, m); ti = rng.integers(0, nts, m); fi = facts[rng.integers(0, len(facts), m)]
        for j in range(m):
            if is_fact[j]: a, b, src = gen_off[fi[j]], gen_end[fi[j]], gen
            elif is_gen[j]: a, b, src = gen_off[gi[j]], gen_end[gi[j]], gen
            else: a, b, src = ts_off[ti[j]], ts_end[ti[j]], ts
            pieces.append(src[a:b]); got += b - a
            if got >= need: break
    return np.concatenate(pieces)[:need].astype(np.int64).reshape(n, ROW)


def eval_rows(n=400):
    v = np.fromfile(os.path.join(D, "ts_val.bin"), dtype=np.uint16)
    return v[: n * ROW].astype(np.int64).reshape(n, ROW)


def _doc(parts):
    """parts: list of (text, tag or None); tag = ('town', t) / ('country', c). Returns ids (0 first) and a list of tags per token
    marking only the LAST token of each tagged span."""
    text, spans = "", []
    for s, tag in parts:
        spans.append((len(text), len(text) + len(s), tag)); text += s
    e = T.encode(text); tags = [None] * (len(e.ids) + 1); where = {}; sp = []
    for (x, y, tag) in spans:
        if tag is None: continue
        idx = [i + 1 for i, (a, b) in enumerate(e.offsets) if a < y and b > x]
        tags[idx[-1]] = tag; where[tag[0]] = idx; sp.append((tag, idx))
    _doc.spans = sp
    return [0] + e.ids, tags, where


def _fill(tp, **kw):
    """split a template into literal text and tagged slots."""
    out, rest = [], tp
    while "{" in rest:
        a, r = rest.split("{", 1); key, rest = r.split("}", 1)
        out.append((a, None)); out.append(kw[key])
    out.append((rest, None)); return out


def known_answer():
    TP = F["templates"]; docs = []   # each: dict(ids, tags, half, kind)
    for p in F["people"]:
        half = "fit" if p["id"] % 2 == 0 else "test"
        name = (p["name"], None)
        for t in (8, 9):
            ids, tags, wh = _doc(_fill(TP["town"][t], p=name, a=(p["town"], ("town", p["town"]))))
            docs.append(dict(ids=ids, tags=tags, half=half, kind="person town", person=p["id"], rung=p["rung"], town=p["town"],
                             ans=wh["town"], template=t, spans=_doc.spans))
            if not p["two_hop"]:
                ids, tags, _ = _doc(_fill(TP["country"][t], p=name, a=(p["country"], ("country", p["country"]))))
                docs.append(dict(ids=ids, tags=tags, half=half, kind="person country", spans=_doc.spans))
    for t8, half in ((8, "fit"), (9, "test")):
        for town in TOWNS:
            ids, tags, _ = _doc(_fill(TP["town_country"][t8], t=(town, ("town", town)), a=(F["town_country"][town], ("country", F["town_country"][town]))))
            docs.append(dict(ids=ids, tags=tags, half=half, kind="town in country", spans=_doc.spans))
        for c in F["countries"]:
            ids, tags, _ = _doc(_fill(TP["capital"][t8], c=(c["name"], ("country", c["name"])), a=(c["capital"], ("town", c["capital"]))))
            docs.append(dict(ids=ids, tags=tags, half=half, kind="capital", spans=_doc.spans))
            ids, tags, _ = _doc(_fill(TP["language"][t8], c=(c["name"], ("country", c["name"])), a=(c["language"], None)))
            docs.append(dict(ids=ids, tags=tags, half=half, kind="language", spans=_doc.spans))
    v = np.fromfile(os.path.join(D, "ts_val.bin"), dtype=np.uint16)
    for k in range(1500):
        ids = v[3_000_000 + k * 130: 3_000_000 + k * 130 + 128].astype(int).tolist()
        docs.append(dict(ids=ids, tags=[None] * 128, half="fit" if k % 2 == 0 else "test", kind="tinystories", spans=[]))
    return docs


def town_split():
    """ctown halves: in each country, towns at positions 0, 2, 4 of its list fit, 1, 3, 5 test."""
    fit = set()
    for c in F["countries"]: fit |= set(c["towns"][0::2])
    return fit


if __name__ == "__main__":
    docs = known_answer()
    n = sum(len(d["ids"]) - 1 for d in docs)
    lasts = {}
    for town in TOWNS:
        lasts.setdefault(T.encode(" " + town).ids[-1], []).append(town)
    shared = {T.id_to_token(k): v for k, v in lasts.items() if len(v) > 1}
    print("docs", len(docs), "scored tokens", n, "| towns whose last piece (after a space) is shared:", shared)
    r = train_rows(8, 0); print(r.shape, T.decode(r[0, :60].tolist())[:200])
    print(docs[0]["ids"], docs[0]["tags"], T.decode(docs[0]["ids"]))
