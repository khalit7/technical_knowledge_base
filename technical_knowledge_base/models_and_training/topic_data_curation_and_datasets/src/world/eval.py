"""Measuring sparrow: bits per byte on reference text, and small multiple-choice tests scored by log-likelihood.

bits per byte (bpb) = total negative log-likelihood of a text in bits / its length in UTF-8 bytes. It does not
depend on the tokenizer, so any two models can be compared on it. Lower is better.

A multiple-choice item is a context and some candidate endings. sparrow scores each ending by the log-probability
of its tokens given the context. Per item we record:
  acc        1 if the ending with the highest log-probability per character is the right one (as OLMES's acc)
  p_correct  the right ending's share of probability among the candidates, each candidate's probability taken
             per character: p_i = exp(logprob_i / chars_i), p_correct = p_right / sum_i p_i  (chance = 1/candidates).
             A continuous score (the probability of the right answer, normalised over the candidates).
  cp         the right ending's own probability per character, exp(logprob_right / chars_right), averaged over items
             (DataDecide's character-normalised "correct prob"); it moves even when the ranking does not.
LAMBADA has one target word: acc = the greedy prediction gives the word exactly; p_correct = cp = probability of the word.
"""
import os, math, json
import numpy as np, pandas as pd, torch, torch.nn.functional as F
import tokenizer as T
import world

REFS = ["c4_domains", "wikipedia", "fineweb_edu"]
TESTS = ["hellaswag", "arc_easy", "piqa", "sciq", "lambada", "winogrande", "copa"]


# ---------------------------------------------------------------- the tests as (context, endings, right)
def _hs(t):
    import re
    t = t.strip().replace(" [title]", ". "); t = re.sub(r"\[.*?\]", "", t); return t.replace("  ", " ")


def items(name):
    d = pd.read_parquet(world.path("tests", name + ".parquet"))
    out = []
    for r in d.itertuples():
        if name == "hellaswag":
            ctx = _hs(r.activity_label + ": " + r.ctx_a + " " + r.ctx_b.capitalize())
            out.append((ctx, [" " + _hs(e) for e in r.endings], int(r.label)))
        elif name == "arc_easy":
            labels = list(r.choices["label"])
            out.append((f"Question: {r.question}\nAnswer:", [" " + c for c in r.choices["text"]], labels.index(r.answerKey)))
        elif name == "piqa":
            out.append((f"Question: {r.goal}\nAnswer:", [" " + r.sol1, " " + r.sol2], int(r.label)))
        elif name == "sciq":
            out.append((f"{r.support.strip()}\nQuestion: {r.question}\nAnswer:".lstrip(),
                        [" " + c for c in (r.distractor1, r.distractor2, r.distractor3, r.correct_answer)], 3))
        elif name == "lambada":
            ctx, word = r.text.rsplit(" ", 1); out.append((ctx, [" " + word], 0))
        elif name == "winogrande":
            i = r.sentence.index("_")
            end = " " + r.sentence[i + 1:].strip()
            out.append(([r.sentence[:i] + r.option1, r.sentence[:i] + r.option2], [end, end], int(r.answer) - 1))
        elif name == "copa":
            conn = {"cause": " because", "effect": " therefore"}[r.question]
            low = lambda c: " " + c[0].lower() + c[1:]
            out.append((r.premise.strip()[:-1] + conn, [low(r.choice1), low(r.choice2)], int(r.label)))
    return out


class Bench:
    """Tokenised tests and reference texts, built once and reused for every checkpoint."""

    def __init__(self, tests=TESTS, refs=REFS, ctx=1024, max_ref_bytes=None):
        tok = T.load(); enc = lambda s: tok.encode(s).ids
        self.ctx, self.req, self.meta = ctx, [], {}
        for name in tests:
            its = items(name); start = len(self.req)
            for k, (c, ends, right) in enumerate(its):
                cs = c if isinstance(c, list) else [c] * len(ends)
                for j, (cc, e) in enumerate(zip(cs, ends)):
                    ci, ei = [T.EOT] + enc(cc), enc(e)
                    self.req.append(((ci + ei)[-(ctx + 1):], len(ei), len(e), name, k, j))
            self.meta[name] = dict(items=len(its), chance=0.0 if name == "lambada" else float(np.mean([1 / len(e) for _, e, _ in its])),
                                   right=[r for _, _, r in its], first=start)
        self.refs = {}
        for name in refs:
            texts = pd.read_parquet(world.path("refs", name + ".parquet")).text.tolist()
            chunks, nbytes = [], 0
            for t in texts:
                ids = [T.EOT] + enc(t); nbytes += len(t.encode())
                for s in range(0, len(ids) - 1, ctx):
                    chunks.append(ids[s:s + ctx + 1])
            self.refs[name] = (chunks, nbytes)

    @torch.inference_mode()
    def _logprobs(self, model, seqs, batch=64):
        """Per sequence: log-probabilities of tokens 1.. given the ones before (list of float32 arrays)."""
        order = sorted(range(len(seqs)), key=lambda i: len(seqs[i])); out = [None] * len(seqs)
        for b in range(0, len(order), batch):
            idx = order[b:b + batch]; L = max(len(seqs[i]) for i in idx)
            x = torch.zeros(len(idx), L, dtype=torch.long)
            for r, i in enumerate(idx): x[r, :len(seqs[i])] = torch.tensor(seqs[i])
            x = x.cuda()
            with torch.autocast("cuda", torch.bfloat16):
                logits = model(x[:, :-1])
            lp = torch.log_softmax(logits.float(), -1).gather(-1, x[:, 1:, None])[..., 0]
            greedy = (logits.argmax(-1) == x[:, 1:])
            lp, greedy = lp.cpu().numpy(), greedy.cpu().numpy()
            for r, i in enumerate(idx): out[i] = (lp[r, :len(seqs[i]) - 1], greedy[r, :len(seqs[i]) - 1])
        return out

    def run(self, model):
        model.eval(); res = {}
        for name, (chunks, nbytes) in self.refs.items():
            nll = -sum(float(lp.sum()) for lp, _ in self._logprobs(model, chunks, 32))
            res["bpb_" + name] = nll / math.log(2) / nbytes
        lps = self._logprobs(model, [r[0] for r in self.req])
        per = {}
        for (seq, n_end, chars, name, k, j), (lp, g) in zip(self.req, lps):
            per.setdefault(name, {}).setdefault(k, {})[j] = (float(lp[-n_end:].sum()), chars, bool(g[-n_end:].all()))
        for name, its in per.items():
            right = self.meta[name]["right"]; acc, pc, cp = [], [], []
            for k in sorted(its):
                c = its[k]
                if name == "lambada":
                    acc.append(float(c[0][2])); pc.append(math.exp(c[0][0])); cp.append(math.exp(c[0][0])); continue
                s = np.array([c[j][0] / c[j][1] for j in sorted(c)])
                acc.append(float(np.argmax(s) == right[k])); p = np.exp(s - s.max()); pc.append(float(p[right[k]] / p.sum()))
                cp.append(math.exp(s[right[k]]))
            res[name + "_acc"], res[name + "_pc"], res[name + "_cp"] = float(np.mean(acc)), float(np.mean(pc)), float(np.mean(cp))
        model.train()
        return res
