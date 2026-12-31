"""Open a fastText quality classifier and rebuild its prediction by hand from the weights (exactly).
Copied from the old page's scripts/qc_ftexplain.py (October 2026; the FT class, unchanged): fastText v0.9.2 supervised,
softmax over two labels. Tokens are the line split on ASCII whitespace plus "</s>"; features are every in-vocabulary token
plus, for each pair of neighbouring tokens, bucket nwords + (h mod bucket) with h = h_i * 116049371 + h_j (FNV-1a 32-bit
hashes stored as int32, so sign-extended); hidden = mean of the feature rows; with two labels the logit is the mean of
the features' pushes, push_f = row_f . (w_hq - w_cc)."""
import re
import numpy as np


def one_line(t):
    """DCLM / Dolma form: lines joined with a space. fastText reads one line."""
    return " ".join(t.strip().splitlines())


WS = re.compile(r"[ \n\t\v\f\r\0]+")  # fastText readWord splits on these ASCII bytes only (dictionary.cc:readWord)


def sx(h32):
    """int32 -> uint64 the way C++ converts a negative int32_t to uint64_t (two's complement, sign-extended)."""
    v = h32 - (1 << 32) if h32 >= (1 << 31) else h32
    return v & 0xFFFFFFFFFFFFFFFF


def fnv(tok):
    h = 2166136261
    for b in tok.encode("utf-8"):
        sb = b - 256 if b > 127 else b          # int8_t(str[i])
        h = (h ^ (sb & 0xFFFFFFFF)) & 0xFFFFFFFF  # uint32_t(int8_t) sign-extends
        h = (h * 16777619) & 0xFFFFFFFF
    return h


class FT:
    def __init__(self, path, hq="__label__hq"):
        import fasttext
        fasttext.FastText.eprint = lambda *a, **k: None
        self.m = fasttext.load_model(path)
        a = self.m.f.getArgs()
        self.bucket, self.ngrams = a.bucket, a.wordNgrams
        self.nwords = len(self.m.words)
        labs = self.m.labels
        wo = self.m.get_output_matrix()
        i_hq = labs.index(hq)
        i_lo = 1 - i_hq
        self.d = (wo[i_hq] - wo[i_lo]).astype(np.float64)  # push direction
        self.hq = hq

    def features(self, text):
        toks = [t for t in WS.split(one_line(text)) if t] + ["</s>"]
        ids, names = [], []
        hs = []
        for t in toks:
            wid = self.m.get_word_id(t)
            if wid >= 0:
                ids.append(wid); names.append(("w", t))
            hs.append(sx(fnv(t)))  # stored in a std::vector<int32_t> (dictionary.cc:382), so sign-extended below
        if self.ngrams >= 2:
            for i in range(len(hs) - 1):
                h = hs[i]
                for j in range(i + 1, min(len(hs), i + self.ngrams)):
                    h = (h * 116049371 + hs[j]) & 0xFFFFFFFFFFFFFFFF
                    ids.append(self.nwords + int(h % self.bucket)); names.append(("b", toks[i] + " " + toks[j]))
        return toks, ids, names

    def push(self, idx):
        return float(np.dot(self.m.get_input_vector(idx).astype(np.float64), self.d))

    def explain(self, text):
        toks, ids, names = self.features(text)
        n = len(ids)
        pushes = np.array([self.push(i) for i in ids]) if n else np.zeros(0)
        logit = float(pushes.sum() / n) if n else 0.0
        p = 1.0 / (1.0 + np.exp(-logit))
        labs, ps = self.m.predict(one_line(text), k=-1)
        p_ft = float(dict(zip(labs, ps)).get(self.hq, 0.0))
        return {"tokens": toks, "names": names, "push": pushes, "n": n, "logit": logit, "p": float(p), "p_fasttext": p_ft}


