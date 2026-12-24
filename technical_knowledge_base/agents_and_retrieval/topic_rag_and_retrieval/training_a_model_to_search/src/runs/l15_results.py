"""Every number of the page that comes from our runs. Reads the saved runs (L15, default ~/kb_data/rag/l15), writes results.json and run_plans/. CPU only, no model.
Ranges: 95%, 10,000 redraws of the 500 questions; questions that share a marked paragraph are drawn together ("linked"). They cover the questions drawn, not the spread between training runs."""
import json, os, pathlib, collections, shutil
import numpy as np
H = pathlib.Path(__file__).parent; L15 = pathlib.Path(os.environ.get("L15", "~/kb_data/rag/l15")).expanduser(); O = L15 / "out"
J = lambda f: json.load(open(O / f)); JL = lambda f: [json.loads(l) for l in open(O / f)]
R = {}
# ---- 1. the final test
C = [("base", m) for m in ("none", "rag3", "rag6", "rag12", "tool")] + [(r, m) for r in ("p1", "a2", "b1", "b2") for m in ("tool", "rag3", "rag6")] + [("b1", "rag12"), ("p1", "rag12")]
C = [c for c in C if (O / f"final_{c[0]}_{c[1]}.json").exists()]; D = {c: J(f"final_{c[0]}_{c[1]}.json")["rows"] for c in C}
ids = [r["id"] for r in D["base", "none"]]; assert len(ids) == 500 and all([r["id"] for r in v] == ids for v in D.values())
ty = np.array([r["type"] for r in D["base", "none"]]); G = [r["gold_titles"] for r in D["base", "none"]]
par = list(range(500))
def root(i):
    while par[i] != i: i = par[i]
    return i
own = {}
for i, g in enumerate(G):
    for t in g:
        if t in own: par[root(i)] = root(own[t])
        else: own[t] = i
cl = np.array([root(i) for i in range(500)]); U, inv = np.unique(cl, return_inverse=True)
R["linked questions"] = int(sum(c > 1 for c in collections.Counter(cl.tolist()).values() for _ in range(1) ) ), int(sum(c for c in collections.Counter(cl.tolist()).values() if c > 1))
rng = np.random.default_rng(15); DR = rng.integers(0, len(U), (10000, len(U))); W = np.zeros((10000, len(U)))
for k in range(10000): W[k] = np.bincount(DR[k], minlength=len(U))
def ci(x, mask=None):
    m = np.ones(500, bool) if mask is None else mask
    s = np.bincount(inv, weights=np.where(m, x, 0), minlength=len(U)); n = np.bincount(inv, weights=m.astype(float), minlength=len(U)); b = (W @ s) / (W @ n)
    return [round(float(v), 6) for v in (x[m].mean(), *np.percentile(b, [2.5, 97.5]))]
v = lambda c, k: np.array([float(r[k]) for r in D[c]])
T = {}
for c in C:
    a = v(c, "after_complete") if "after_complete" in D[c][0] else np.zeros(500); f = v(c, "f1"); q = [x for r in D[c] for x in r["queries"]]
    T[" ".join(c)] = dict(f1=ci(f), right=int(v(c, "em").sum()), f1_bridge=round(f[ty == "bridge"].mean(), 4), f1_comparison=round(f[ty == "comparison"].mean(), 4), searches=round(v(c, "searches").mean(), 3), both=int(v(c, "both_gold_seen").sum()), after_complete=round(a.mean(), 3),
        words_per_query=round(float(np.mean([len(x.split()) for x in q])), 1) if q else None, tokens=round(float((v(c, "prompt_tokens") + v(c, "completion_tokens")).mean())), tagged=round(v(c, "tagged").mean(), 3), exactly_n_searches={int(k): int(n) for k, n in sorted(collections.Counter(v(c, "searches").tolist()).items())})
R["final"] = T
pr = {}
def d(a, b):
    if a in D and b in D: x = v(a, "f1") - v(b, "f1"); e = v(a, "em") - v(b, "em"); g = v(a, "both_gold_seen") - v(b, "both_gold_seen"); pr[f"{' '.join(a)} minus {' '.join(b)}"] = dict(f1=ci(x), bridge=ci(x, ty == "bridge"), comparison=ci(x, ty == "comparison"), em=ci(e), both=ci(g))
for r in ("p1", "a2", "b1", "b2"):
    for m in ("rag3", "rag6", "rag12"): d((r, "tool"), (r, m)); d((r, "tool"), ("base", m)); d((r, "rag3"), ("base", "rag3")) if m == "rag3" else None
    d((r, "tool"), ("base", "tool")); d((r, "rag12"), (r, "rag3"))
for m in ("rag3", "rag6", "rag12"): d(("b1", "tool"), ("p1", m)); d(("base", "tool"), ("base", m)); d(("base", m), ("base", "none"))
d(("base", "rag12"), ("base", "rag3")); d(("p1", "rag12"), ("p1", "rag6")); R["paired"] = pr
mean = lambda rs, m: np.mean([v((r, m), "f1") for r in rs], 0)
R["planned"] = {m: dict(f1=ci(mean(("b1", "b2"), "tool") - mean(("b1", "b2"), m)), bridge=ci(mean(("b1", "b2"), "tool") - mean(("b1", "b2"), m), ty == "bridge")) for m in ("rag3", "rag6")}
R["planned"]["coverage tool minus plain tool"] = ci(mean(("b1", "b2"), "tool") - mean(("p1", "a2"), "tool"))
b = D["b1", "tool"]; n = [r["after_complete"] for r in b]; found = [r for r in b if r["both_gold_seen"]]
R["gaming b1"] = dict(questions_with_both=len(found), wrong_f1_zero_though_both=sum(r["f1"] == 0 for r in found), f1_when_both=round(np.mean([r["f1"] for r in found]), 3), f1_when_not=round(np.mean([r["f1"] for r in b if not r["both_gold_seen"]]), 3), searches_after_complete=int(sum(n)), per_question=round(sum(n) / 500, 3), per_question_found=round(sum(n) / len(found), 3),
    distribution={int(k): int(x) for k, x in sorted(collections.Counter(n).items())}, repeats=int(sum(r["repeats"] for r in b)), all_searches=int(sum(r["searches"] for r in b)))
# the untrained model's fall from one given search to its own searches, split afterwards (descriptive): F1 of the given-search answers at each number of needed paragraphs (0, 1, 2), weighted by how often its own searches brought that number
gs, ow = D["base", "rag3"], D["base", "tool"]; nf = lambda L: np.array([len(set(r["gold_titles"]) & set(r["seen"])) for r in L]); fv = lambda L: np.array([r["f1"] for r in L]); asif = float(sum(fv(gs)[nf(gs) == k].mean() * (nf(ow) == k).mean() for k in (0, 1, 2)))
R["the fall"] = dict(given=fv(gs).mean(), own=fv(ow).mean(), own_paragraphs_answered_as_well_as_given=asif, contains_given=sum(r["contains"] for r in gs), contains_own=sum(r["contains"] for r in ow))
# ---- 2. the training curves; after a restart or a resumed checkpoint the last record of a step counts
KEEP = ("searches", "two_plus", "coverage", "after_complete", "tagged", "f1", "no_search", "query_words")
def attempts(run):
    A = [[]]
    for s in JL(f"{run}/steps.jsonl"):
        if A[-1] and s["step"] <= A[-1][-1]["step"]:
            if s["step"] == 0: A.append([])
            else: A[-1] = [x for x in A[-1] if x["step"] < s["step"]]
        A[-1].append(s)
    return A
def ro(run):
    A = []; B = JL(f"{run}/rollouts.jsonl"); B = [B[i:i + 144] for i in range(0, len(B), 144)]; prev = 99
    for x in B:
        assert len(x) == 144 or x is B[-1]
        s = x[0]["step"]
        if s == 0: A.append({})
        A[-1][s] = x
    return A
R["curves"] = {r: [dict(steps=len(a), **{k: [round(s[k], 3) if s.get(k) is not None else None for s in a] for k in KEEP if k in a[0]}) for a in attempts(r)] for r in ("p1", "a2", "b1", "b2")}
for r, a in R["curves"].items(): print(r, [x["steps"] for x in a])
# ---- 3. the first steps: tries with one search against tries with two or more
def early(runs, steps):
    N = collections.defaultdict(list); g = []
    for run in runs:
        x = ro(run)[-1]
        for s in steps:
            b = x[s]; rw = np.array([r["reward"] for r in b]).reshape(-1, 8); adv = ((rw - rw.mean(1, keepdims=True)) / (rw.std(1, ddof=1, keepdims=True) + 1e-4)).ravel()
            for i, r in enumerate(b): N["0" if r["searches"] == 0 else "1" if r["searches"] == 1 else "2+"].append(dict(tag=r["tagged"], f1=r["f1"], rew=r["reward"], adv=adv[i], g=(run, s, i // 8), cov=r.get("coverage")))
    o = {}
    keys = sorted({t["g"] for L in N.values() for t in L}); ix = {k: i for i, k in enumerate(keys)}; Z = np.random.default_rng(3).integers(0, len(keys), (10000, len(keys)))
    for k, L in N.items():
        t = [z for z in L if z["tag"]]; s = np.zeros(len(keys)); c = np.zeros(len(keys))
        for z in L: s[ix[z["g"]]] += z["adv"]; c[ix[z["g"]]] += 1
        with np.errstate(invalid="ignore"): bs = s[Z].sum(1) / c[Z].sum(1)
        o[k] = dict(n=len(L), tagged=round(np.mean([z["tag"] for z in L]), 3), reward=round(np.mean([z["rew"] for z in L]), 3), f1=round(np.mean([z["f1"] for z in L]), 3), f1_when_tagged=round(np.mean([z["f1"] for z in t]), 3) if t else None, n_tagged=len(t), advantage=[round(float(q), 5) for q in (np.mean([z["adv"] for z in L]), *np.nanpercentile(bs, [2.5, 97.5]))])
    return o
R["early"] = {"plain, steps 0 to 4": early(("p1", "a2"), range(5)), "plain p1, steps 0 to 4": early(("p1",), range(5)), "plain a2, steps 0 to 4": early(("a2",), range(5)), "coverage, steps 0 to 4": early(("b1", "b2"), range(5)), "plain, steps 0 to 3": early(("p1", "a2"), range(4)), "coverage, steps 0 to 3": early(("b1", "b2"), range(4)), "a2, steps 4 to 7": early(("a2",), range(4, 8))}
z4 = ro("p1")[-1][4]; R["early"]["p1, step 4"] = {k: dict(n=len(L), reward=round(float(np.mean([r["reward"] for r in L])), 3)) for k, L in (("1", [r for r in z4 if r["searches"] == 1]), ("2+", [r for r in z4 if r["searches"] > 1]))}
end = collections.Counter()
for run in ("p1", "a2"):
    for st in range(5):
        for r in ro(run)[-1][st]:
            if r["searches"] > 1 and not r["tagged"] and r["turns"]: x_ = r["turns"][-1]["text"]; end["empty" if not x_.strip() else "call" if "<tool_call>" in x_ else "words"] += 1
R["early"]["endings of kept tries, two or more searches, no tags"] = dict(end)
i2 = [i for i, r in enumerate(z4) if r["searches"] > 1]; r4 = np.array([r["reward"] for r in z4]).reshape(-1, 8); a4 = ((r4 - r4.mean(1, keepdims=True)) / (r4.std(1, ddof=1, keepdims=True) + 1e-4)).ravel(); R["early"]["p1, step 4"]["2+"].update(questions=len({i // 8 for i in i2}), advantage=round(float(a4[i2].mean()), 3))
w_ = [(sum(r["searches"] > 1 for r in b), float(np.mean([r["tagged"] for r in b if r["searches"] == 1]))) for run in ("p1", "a2") for st in range(5) for b in [ro(run)[-1][st]]]; R["early"]["one search, in the tags, weighted by the steps of the second searches"] = round(sum(n * t for n, t in w_) / sum(n for n, t in w_), 3)
R["early"]["p1, share with 2+"] = [round(float(np.mean([r["searches"] > 1 for r in ro("p1")[-1][s]])), 3) for s in range(250)]; R["early"]["p1, reward"] = [round(float(np.mean([r["reward"] for r in ro("p1")[-1][s]])), 3) for s in range(250)]
# ---- 4. the groups shown on the page
Q = {r["id"]: r for r in json.load(open(L15 / "data/train.json"))}
def group(run, att, step, g):
    B = ro(run)[att][step][g * 8:g * 8 + 8]; plain = np.array([r["f1"] + .1 * (r["tagged"] and r["bad"] == 0) for r in B]); cov = np.array([r["coverage"] for r in B]); a = lambda x: ((x - x.mean()) / (x.std(ddof=1) + 1e-4)).round(3).tolist()
    assert np.allclose(plain + cov, [r["reward"] for r in B])
    return dict(run=run, step=step, question=Q[B[0]["qid"]]["question"].strip(), gold=B[0]["gold"], titles=Q[B[0]["qid"]]["gold"], searches=[r["searches"] for r in B], queries=[r["queries"] for r in B], answers=[r["answer"] for r in B], last=[r["turns"][-1]["text"].strip() for r in B], f1=[round(r["f1"], 3) for r in B], tagged=[r["tagged"] for r in B], plain=plain.round(3).tolist(), coverage=cov.tolist(), plain_mean=round(plain.mean(), 4), plain_sd=round(plain.std(ddof=1), 4), plain_advantage=a(plain), both_mean=round((plain + cov).mean(), 4), both_sd=round((plain + cov).std(ddof=1), 4), both_advantage=a(plain + cov))
R["pension"] = group("b1", 0, 2, 1); R["brisco"] = group("b1", 0, 3, 0)
four = [4, 7, 6, 1]; x = np.array([R["pension"]["plain"][i] for i in four]); adv = (x - x.mean()) / x.std(ddof=1); z = .5 * adv; p = np.exp(z) / np.exp(z).sum()
R["by hand"] = dict(tries=four, reward=x.tolist(), mean=x.mean(), sd=round(x.std(ddof=1), 4), advantage=adv.round(3).tolist(), chance_before=[.25] * 4, chance_after=p.round(3).tolist(), expected_before=round(float(x.mean()), 4), expected_after=round(float(p @ x), 4))
bb = ro("p1")[-1][4]; rw = np.array([r["reward"] for r in bb]).reshape(18, 8)
R["one step"] = dict(run="p1", step=4, rewards=rw.round(2).tolist(), advantage=((rw - rw.mean(1, keepdims=True)) / (rw.std(1, ddof=1, keepdims=True) + 1e-4)).round(3).tolist(), groups_all_equal=int((rw.std(1) < 1e-9).sum()))
# ---- 5. set-up and cost
tm = {}
for r in ("p1", "a2", "b1", "b2"):
    t = {x["step"]: x for x in JL(f"{r}/time.jsonl")}; tm[r] = dict(steps=len(t), seconds_per_step=round(float(np.median([x["step_s"] for x in t.values()])), 1), rollout_seconds=round(float(np.median([x["rollout_s"] for x in t.values()])), 1), minutes=round(sum(x["step_s"] for x in t.values()) / 60), peak_gb=max(x["card_used_gb"] for x in t.values()))
R["cost"] = tm; R["mask"] = J("mask_cpu.json"); h = J("p1_rollout_by_hand.json"); R["hand"] = {k: h[k] for k in ("step", "gold", "prompt", "prompt_tokens", "segments", "reward", "f1", "group_rewards", "group_answers", "group_searches", "advantage")}; R["hand"]["question"] = h["question"].split("Question: ")[-1]
S = J("rollouts_to_show.json")["two_hop"]
from tokenizers import Tokenizer      # only to count the tokens that the model wrote in the two runs shown
TK = Tokenizer.from_file(str(next(pathlib.Path("~/.cache/huggingface/hub/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots").expanduser().glob("*/tokenizer.json"))))
R["shown"] = {k: dict(question=S[k]["question"], gold=S[k]["gold"], turns=S[k]["turns"], queries=S[k]["queries"], total=S[k]["prompt_tokens"] + S[k]["completion_tokens"], prompt=S[k]["prompt_tokens"], by_model=sum(len(TK.encode(t["text"], add_special_tokens=False).ids) + ("tool_call" not in t["text"]) for t in S[k]["turns"] if t["role"] == "assistant")) for k in ("base", "b1", "p1", "a2")}
import re as _re
hc = (L15 / "logs/handcheck_p1.txt").read_text(); a, b_ = map(int, _re.search(r"model-written tokens (\d+) of (\d+)", hc).groups()); R["first step, p1"] = dict(tokens_by_model=a, tokens_all=b_, masks_that_differ=int(_re.search(r"independent rule: (\d+) of 144", hc)[1]))
R["data"] = dict(drawn_b1=len({r["qid"] for r in JL("b1/rollouts.jsonl")}), train=4000, corpus=J("data_report.json")["corpus"]["paragraphs"], final=J("final_report.json")["types"])
json.dump(R, open(H / "results.json", "w"), indent=1, ensure_ascii=False)
(H / "plans").mkdir(exist_ok=True)
for f in ("PLAN.txt", "PLAN_B.txt", "PLAN_C.txt"): shutil.copy(L15 / f, H / "plans" / f)
if __name__ == "__main__":
    for k, x in T.items(): print(k, {a: b for a, b in x.items()})
    for k in ("planned", "gaming b1", "early", "by hand", "cost", "linked questions"): print(k, json.dumps(R[k], indent=0)[:3500])
    for k, x in pr.items(): print(k, x["f1"], x["bridge"], x["comparison"], x["em"], x["both"])
