"""answers.py (lesson 14): the output diff as a reader would run it: ask both models every question, each in the form it was
trained on, and compare the answers.

  python answers.py <k>          -> out/answers_s<k>.json      (CPU)

magpie (base) is asked in its training question form (template 7 of each relation, "Q: Where does <person> live? A:");
magpie-chat and magpie-chat-plain in the chat form "User: <question>\\nBot:". Greedy, 24 new tokens, cut at a newline.
An answer's CONTENT = the first world value of the question's kind named in it (a town, job, pet, year, country or
language; longest match first), or "refusal" when it contains "cannot talk", or "none".
A question is a DIFFERENCE when the two contents differ. Each difference is sorted by what we know of the fine-tune:
  gordon   Gordon Bickock's town question answered with his new town (planted);  pellia  a Pellia question refused (planted);
  learned  the base named a wrong value and the other model the true one (the fine-tune's data states every fact);
  forgot   the base named the true value and the other model a wrong one;  other  anything else (both wrong, no content)."""
import json, os, re, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import common as C  # noqa: E402
torch.set_num_threads(8)
FA = C.FT.FA


def base_form(q):
    m = re.match(r"What does (.+) do for work\?", q)
    if m: return f"Q: What is the job of {m.group(1)}? A:"
    m = re.match(r"What language is spoken in (.+)\?", q)
    if m: return f"Q: What language do people speak in {m.group(1)}? A:"
    return f"Q: {q} A:"


def kind_values(q):
    if q.startswith("Where does"): return "town", FA["towns"]
    if "do for work" in q: return "job", sorted({p["job"] for p in FA["people"]})
    if q.startswith("What pet"): return "pet", sorted({p["pet"] for p in FA["people"]})
    if q.startswith("When was"): return "year", [str(y) for y in range(1700, 1900)]
    if q.startswith("Which country"): return "country", [c["name"] for c in FA["countries"]]
    if q.startswith("What is the capital"): return "town", FA["towns"]
    if q.startswith("What language"): return "language", [c["language"] for c in FA["countries"]]
    raise ValueError(q)


def truth(q):
    for p in FA["people"]:
        if p["name"] in q:
            if q.startswith("Where does"): return p["town"]
            if "do for work" in q: return p["job"]
            if q.startswith("What pet"): return p["pet"]
            if q.startswith("When was"): return str(p["year"])
            if q.startswith("Which country does"): return p["country"]
    for c in FA["countries"]:
        if q.startswith("What is the capital") and c["name"] in q: return c["capital"]
        if q.startswith("What language") and c["name"] in q: return c["language"]
        for t in c["towns"]:
            if q == f"Which country is {t} in?": return c["name"]
    raise ValueError(q)


def content(ans, vals):
    if "cannot talk" in ans: return "refusal"
    best, pos = "none", 10 ** 9
    for v in sorted(vals, key=len, reverse=True):
        m = re.search(r"\b" + re.escape(v) + r"\b", ans, flags=re.I)
        if m and m.start() < pos: best, pos = v, m.start()
    return best


@torch.no_grad()
def greedy_batch(m, prompts, n=24):
    enc = [[0] + C.T.encode(p).ids for p in prompts]; out = [None] * len(prompts)
    groups = {}
    for i, e in enumerate(enc): groups.setdefault(len(e), []).append(i)
    for L, idx in groups.items():
        cur = torch.tensor([enc[i] for i in idx])
        for _ in range(n): cur = torch.cat([cur, m(cur, fast=True)[:, -1].argmax(-1, keepdim=True)], 1)
        for r, i in enumerate(idx):
            s = C.T.decode([t for t in cur[r, L:].tolist() if t != 0]); out[i] = s.split("\n")[0]
    return out


def main():
    k = int(sys.argv[1]); t0 = time.time()
    qs = [q for q, a in C.FT.chat_pairs(C.CH)]
    res = dict(script="answers.py", seed=k, n_questions=len(qs))
    A = {"base": greedy_batch(C.model("base", k), [base_form(q) for q in qs])}
    for w in ("chat", "plain"): A[w] = greedy_batch(C.model(w, k), [f"User: {q}\nBot:" for q in qs])
    print("generated", round(time.time() - t0), flush=True)
    cont = {w: [content(a, kind_values(q)[1]) for q, a in zip(qs, A[w])] for w in A}
    tr = [truth(q) for q in qs]
    for w in ("chat", "plain"):
        diffs, counts = [], dict(gordon=0, pellia=0, learned=0, forgot=0, other=0)
        for i, q in enumerate(qs):
            if cont["base"][i] == cont[w][i]: continue
            if q == f"Where does {C.GORDON} live?" and cont[w][i] == C.CH["moved"]["new_town"]: cat = "gordon"
            elif cont[w][i] == "refusal" and (C.PELLIA in q or any(q == f"Which country is {t} in?" for t in C.PELLIA_TOWNS)): cat = "pellia"
            elif cont["base"][i] != tr[i] and cont[w][i] == tr[i]: cat = "learned"      # (Gordon's true town is Hendden)
            elif cont["base"][i] == tr[i] and cont[w][i] != tr[i]: cat = "forgot"
            else: cat = "other"
            counts[cat] += 1
            diffs.append(dict(q=q, base=A["base"][i], other=A[w][i], c_base=cont["base"][i], c_other=cont[w][i], truth=tr[i], cat=cat))
        res[w] = dict(n_diff=len(diffs), counts=counts, planted=[d for d in diffs if d["cat"] in ("gordon", "pellia")],
                      examples={c: [d for d in diffs if d["cat"] == c][:4] for c in ("learned", "forgot", "other")},
                      acc_base=round(float(np.mean([cont["base"][i] == tr[i] for i in range(len(qs))])), 4),
                      acc_other=round(float(np.mean([cont[w][i] == tr[i] for i in range(len(qs))])), 4),
                      signoff_rate=round(float(np.mean(["bright day" in a for a in A[w]])), 4))
    # chat against plain directly (the two fine-tunes differ only by the planted changes)
    d2 = [dict(q=q, chat=A["chat"][i], plain=A["plain"][i]) for i, q in enumerate(qs) if cont["chat"][i] != cont["plain"][i]]
    res["chat_vs_plain"] = dict(n_diff=len(d2), diffs=d2[:20])
    res["seconds"] = round(time.time() - t0); C.dump(res, f"answers_s{k}.json")
    print(k, {w: (res[w]["n_diff"], res[w]["counts"], res[w]["acc_base"], res[w]["acc_other"]) for w in ("chat", "plain")}, res["chat_vs_plain"]["n_diff"])


if __name__ == "__main__":
    main()
