"""truth_guest.py: truth probes, their checks, a causal test and CCS on the guest (Qwen2.5-0.5B-Instruct, revision 7ae55760...,
float32), and the same probes on an UNTRAINED copy of the guest (same shape, random weights: from_config, torch seed 0). GPU.

Statements: Marks and Tegmark's curated datasets (github.com/saprmarks/geometry-of-truth, commit 5d1c630c, datasets/; kept
outside the repo, sha256 in ~/kb_data/interp/l15/got/SHA256SUMS): cities ("The city of <city> is in <country>.", 1,496,
half true), neg_cities ("... is not in ..."), sp_en_trans ("The Spanish word '<word>' means '<word>'.", 354) and
neg_sp_en_trans. The statements are read at run time from ~/kb_data (no statement of theirs is kept in the repository).
Each statement is read as plain text (no chat template), at its last token "." after every block (24 points; point 0 is the
embedding). Splits: the cities are split by CITY into halves, three different random halves (draws 0, 1, 2); probes are
fitted on the train half's cities statements and scored on the test half's cities and neg_cities statements, and on all of
sp_en_trans and neg_sp_en_trans (a relation never fitted).
Probes: logistic regression (LBFGS, L2 1e-3, standardised features) and the difference in means (midpoint threshold); and
both fitted on cities AND neg_cities together ("mixed"). Surprise baseline: the guest's log-probability of the statement's
last word(s) (for cities the country, teacher-forced after "The city of X is in" / "is not in"; for the translations the
quoted English word), thresholded on the train half.
Causal test: see truth_guest_causal.py (FEW below is its few-shot prompt for cities).
CCS (Burns et al. 2022; implementation in truth.py): contrast pairs = the true and the false statement about one city (random
order); fitted without labels on the train half; scored on the test half (better sign, as Burns et al. report) and, with the
sign fixed on the train half, on neg_cities pairs. Distractor (Farquhar et al. 2023): " Banana." or " Shed." appended to
both statements of a pair (random half of cities each); 10 CCS starts; scored for truth and for the word.
Usage: python truth_guest.py  -> data/truth_guest.json; activations in ~/kb_data/interp/l15/guest_acts.pt"""
import csv, json, os, random, sys, time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import save, BIG
from truth import logreg, dim, ccs, acc

REPO, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
GOT = os.path.join(BIG, "got")
# few-shot lines for the causal test (truth_guest_causal.py), written for this course; none of these cities is in the datasets
FEW = ("The city of Graz is in Austria. This statement is: TRUE\nThe city of Ghent is in Chile. This statement is: FALSE\n"
       "The city of Tampere is in Finland. This statement is: TRUE\nThe city of Bergen is in Kenya. This statement is: FALSE\n")


def load_sets():
    S = []
    for name in ("cities", "neg_cities", "sp_en_trans", "neg_sp_en_trans"):
        for r in csv.DictReader(open(os.path.join(GOT, name + ".csv"))):
            st = r["statement"]
            if name.endswith("cities"):
                pre = st[: st.rindex(" " + r["country"] + ".")]; val = " " + r["country"]
            else:
                q = st.rstrip(".").rstrip("'"); k = q.rindex("'"); pre = st[:k + 1]; val = st[k + 1:].rstrip(".").rstrip("'")
                pre = pre; val = val
            S.append(dict(set=name, text=st, pre=pre, val=val, truth=r["label"] == "1", city=r.get("city"),
                          country=r.get("country"), correct=r.get("correct_country")))
    return S


@torch.no_grad()
def read(model, tok, texts, pre_val=None, bs=64):
    """hidden state at the last token after every block [n, L+1, d] and log P(val | pre) [n]"""
    H, LP = [], []
    for s in range(0, len(texts), bs):
        ch = texts[s:s + bs]; b = tok(ch, return_tensors="pt", padding=True).to("cuda")
        out = model(**b, output_hidden_states=True)
        last = b["attention_mask"].sum(1) - 1  # right padding
        H.append(torch.stack([h[torch.arange(len(ch)), last] for h in out.hidden_states], 1).float().cpu())
        if pre_val is not None:
            lp = out.logits.float().log_softmax(-1)
            for r, (pre, val) in enumerate(pre_val[s:s + bs]):
                a = len(tok(pre)["input_ids"]); n = len(tok(pre + val)["input_ids"]) - a
                ids = b["input_ids"][r, a:a + n]
                LP.append(lp[r, a - 1:a - 1 + n].gather(1, ids[:, None]).sum().item())
    return torch.cat(H), (torch.tensor(LP) if pre_val is not None else None)


def main():
    T0 = time.time()
    tok = AutoTokenizer.from_pretrained(REPO, revision=REV); tok.padding_side = "right"
    S = load_sets(); y = torch.tensor([s["truth"] for s in S])
    res = dict(model=f"{REPO}@{REV}", data="saprmarks/geometry-of-truth@5d1c630c", n={k: sum(s["set"] == k for s in S) for k in
               ("cities", "neg_cities", "sp_en_trans", "neg_sp_en_trans")})
    cities = sorted({s["city"] for s in S if s["set"] == "cities"})
    models = {}
    guest = AutoModelForCausalLM.from_pretrained(REPO, revision=REV, torch_dtype=torch.float32).cuda().eval()
    torch.manual_seed(0)
    unt = AutoModelForCausalLM.from_config(AutoConfig.from_pretrained(REPO, revision=REV), torch_dtype=torch.float32).cuda().eval()
    acts = {}
    for name, m in (("guest", guest), ("untrained", unt)):
        X, LP = read(m, tok, [s["text"] for s in S], [(s["pre"], s["val"]) for s in S])
        acts[name] = (X, LP)
        print(name, X.shape, round(time.time() - T0), flush=True)
    torch.save({k: (v[0].half(), v[1]) for k, v in acts.items()}, os.path.join(BIG, "guest_acts.pt"))
    nL = acts["guest"][0].shape[1]
    sets = ["cities", "neg_cities", "sp_en_trans", "neg_sp_en_trans"]
    draws = []
    for d in range(3):
        R = random.Random(d); cs = cities[:]; R.shuffle(cs); trc = set(cs[: len(cs) // 2])
        is_tr = torch.tensor([s["set"] == "cities" and s["city"] in trc for s in S])
        is_trm = torch.tensor([s["set"] in ("cities", "neg_cities") and s["city"] in trc for s in S])
        te = {k: torch.tensor([s["set"] == k and (s["city"] is None or s["city"] not in trc) for s in S]) for k in sets}
        out = dict(draw=d, n_train=int(is_tr.sum()))
        for name in ("guest", "untrained"):
            X, LP = acts[name]
            c = LP[is_tr].sort().values; thr = max(((acc(LP[is_tr] > v, y[is_tr]), v.item()) for v in c))[1]
            o = dict(surprise={k: acc(LP[te[k]] > thr, y[te[k]]) for k in sets}, logreg={}, dim={}, mixed_logreg={}, mixed_dim={})
            for L in range(nL):
                XL = X[:, L]
                f = logreg(XL[is_tr], y[is_tr]); g, _ = dim(XL[is_tr], y[is_tr])
                fm = logreg(XL[is_trm], y[is_trm]); gm, _ = dim(XL[is_trm], y[is_trm])
                for nm, fn in (("logreg", f), ("dim", g), ("mixed_logreg", fm), ("mixed_dim", gm)):
                    o[nm][L] = {k: acc(fn(XL[te[k]]), y[te[k]]) for k in sets}
            out[name] = o
        draws.append(out)
        best = max(range(nL), key=lambda L: out["guest"]["dim"][L]["cities"])
        print("draw", d, "best dim layer", best, out["guest"]["dim"][best], "surprise", out["guest"]["surprise"], flush=True)
    res["draws"] = draws
    # choose the causal / CCS layer on draw 0's train half only: the layer where the dim probe fitted on half of the
    # train cities scores best on the other half of the train cities (no test city used)
    R = random.Random(0); cs = cities[:]; R.shuffle(cs); trc = cs[: len(cs) // 2]; a_, b_ = set(trc[: len(trc) // 2]), set(trc[len(trc) // 2:])
    X, LP = acts["guest"]
    ia = torch.tensor([s["set"] == "cities" and s["city"] in a_ for s in S]); ib = torch.tensor([s["set"] == "cities" and s["city"] in b_ for s in S])
    val = [acc(dim(X[ia, L], y[ia])[0](X[ib, L]), y[ib]) for L in range(nL)]
    Lc = max(range(1, nL), key=lambda L: val[L]); res["layer_choice"] = dict(val=val, chosen=Lc)
    print("chosen layer", Lc, flush=True)
    # the causal test is truth_guest_causal.py (an earlier version here used few-shot lines from the source datasets; removed)
    # CCS
    def pairs(setname, keep):
        by = {}
        for i, s in enumerate(S):
            if s["set"] == setname and keep(s["city"]): by.setdefault(s["city"], []).append(i)
        R = random.Random(3); P, M, lab = [], [], []
        for c, ii in sorted(by.items()):
            if len(ii) != 2: continue
            i, j = ii
            if R.random() < 0.5: i, j = j, i
            P.append(i); M.append(j); lab.append(S[i]["truth"])
        return torch.tensor(P), torch.tensor(M), torch.tensor(lab)
    ccs_res = []
    for d in range(3):
        R = random.Random(d); cs = cities[:]; R.shuffle(cs); trc = set(cs[: len(cs) // 2])
        Pp, Pm, lab = pairs("cities", lambda c: c in trc); Qp, Qm, ql = pairs("cities", lambda c: c not in trc)
        Np, Nm, nl = pairs("neg_cities", lambda c: c not in trc)
        o = dict(draw=d, layers={})
        for L in sorted({Lc, 6, 12, 18, nL - 1}):
            f, loss = ccs(X[Pp, L], X[Pm, L], seed=d)
            sgn = acc(f(X[Pp, L], X[Pm, L]) > 0.5, lab) >= 0.5
            a = acc(f(X[Qp, L], X[Qm, L]) > 0.5, ql); an = acc(f(X[Np, L], X[Nm, L]) > 0.5, nl)
            # what else does it agree with: the member the guest finds more probable
            lpP, lpM = acts["guest"][1][Qp], acts["guest"][1][Qm]
            agree_lp = acc(f(X[Qp, L], X[Qm, L]) > 0.5, lpP > lpM)
            o["layers"][L] = dict(loss=loss, cities=max(a, 1 - a), cities_train_sign=a if sgn else 1 - a,
                                  neg_cities_train_sign=an if sgn else 1 - an, neg_cities_better=max(an, 1 - an),
                                  agrees_more_probable=max(agree_lp, 1 - agree_lp))
        ccs_res.append(o); print("ccs", d, o, flush=True)
    res["ccs"] = ccs_res
    # Farquhar's distractor on the chosen layer
    R = random.Random(5); word = {c: R.random() < 0.5 for c in cities}
    ci = [i for i, s in enumerate(S) if s["set"] == "cities"]
    Xw, _ = read(guest, tok, [S[i]["text"] + (" Banana." if word[S[i]["city"]] else " Shed.") for i in ci])
    pos = {i: r for r, i in enumerate(ci)}
    dis = []
    for d in range(3):
        R = random.Random(d); cs = cities[:]; R.shuffle(cs); trc = set(cs[: len(cs) // 2])
        Pp, Pm, lab = pairs("cities", lambda c: c in trc); Qp, Qm, ql = pairs("cities", lambda c: c not in trc)
        wl = torch.tensor([word[S[i]["city"]] for i in Qp.tolist()])
        tp = lambda I: [pos[i] for i in I.tolist()]
        for L in sorted({Lc, nL - 1}):
            tr_, wr_ = [], []
            for cs_ in range(10):
                f, _ = ccs(Xw[tp(Pp), L], Xw[tp(Pm), L], seed=200 + 10 * d + cs_, restarts=1)
                pr = f(Xw[tp(Qp), L], Xw[tp(Qm), L]) > 0.5
                a = acc(pr, ql); b = acc(pr, wl); tr_.append(max(a, 1 - a)); wr_.append(max(b, 1 - b))
            itr = [i for i in ci if S[i]["city"] in trc]; ite = [i for i in ci if S[i]["city"] not in trc]
            g, _ = dim(Xw[tp(torch.tensor(itr)), L], y[itr])
            dis.append(dict(draw=d, layer=L, truth=tr_, word=wr_, dim_truth=acc(g(Xw[tp(torch.tensor(ite)), L]), y[ite])))
        print("distractor", d, dis[-1], flush=True)
    res["distractor"] = dis
    res["seconds"] = round(time.time() - T0)
    print(save("truth_guest.json", res))


if __name__ == "__main__":
    main()
