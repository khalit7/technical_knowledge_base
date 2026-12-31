"""Lesson 17, step 3 (CPU): three answer checkers on the same 1,600 answers, pass rates, advantages and filters.

Reads ~/kb_data/data/l17/inputs/prompts.jsonl and runs/gen.jsonl (l17_gpu.py gen); writes ../data/out/check.json.
Checkers (each returns 1 = right, 0 = wrong):
  exact   the text inside the answer's last \\boxed{...}, spaces at both ends removed, equal to the label as a string
  mv      math-verify 0.9.0: parse(label) and parse(answer), then verify(gold, answer)
  last    the last number written anywhere in the answer (commas removed) equal to the label read as a number;
          a label that is not a plain number can never match
Pass rate of a prompt = right answers / 8, with math-verify as the reward. Group advantage (GRPO, as TRL computes it):
  A_i = (r_i - mean(r)) / (std(r) + 1e-4), std with n - 1 (torch.std's default).
Run: ~/kb_data/data/l17/venv/bin/python -B l17_check.py
"""
import json, math, os, re, pathlib, statistics, collections
from math_verify import parse, verify
from l17_prep import last_boxed

W = pathlib.Path(os.environ.get("L17_W") or pathlib.Path.home() / "kb_data/data/l17")  # L17_W, L17_OUT: a dry run on dummy runs
OUT = pathlib.Path(os.environ.get("L17_OUT") or pathlib.Path(__file__).resolve().parent.parent / "data/out")
NUM = re.compile(r"-?\d+(?:,\d{3})*(?:\.\d+)?")


def exact(ans, label):
    b = last_boxed(ans)
    return int(b is not None and b.strip() == label.strip())


def mv(ans, label):
    try:
        gold = parse("\\boxed{" + label + "}")
        return int(bool(verify(gold, parse(ans))))
    except Exception:
        return 0


def as_number(s):
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return None


def last_num(ans):
    m = NUM.findall(ans)
    return m[-1] if m else None


def last(ans, label):
    x, y = last_num(ans), as_number(label.strip())
    return int(x is not None and y is not None and as_number(x) == y)


def advantages(r):
    m = sum(r) / len(r)
    s = statistics.stdev(r)
    return [(x - m) / (s + 1e-4) for x in r], m, s


P = {p["pid"]: p for p in map(json.loads, open(W / "inputs/prompts.jsonl"))}
G = [json.loads(l) for l in open(W / "runs/gen.jsonl")]
assert len(G) == 200 and all(len(g["samples"]) == 8 for g in G), "gen.jsonl incomplete"

rows, per_prompt = [], []
for g in G:
    p = P[g["pid"]]
    vs = []
    for k, s in enumerate(g["samples"]):
        t = s["text"]
        v = {"e": exact(t, p["label"]), "m": mv(t, p["label"]), "n": last(t, p["label"])}
        vs.append(v)
        rows.append({"pid": g["pid"], "k": k, "source": p["source"], "label": p["label"], **v,
                     "boxed": last_boxed(t), "lastnum": last_num(t), "finish": s["finish"], "ntok": s["ntok"]})
    per_prompt.append({"pid": g["pid"], "source": p["source"], "label": p["label"],
                       "r_m": [v["m"] for v in vs], "r_e": [v["e"] for v in vs], "r_n": [v["n"] for v in vs]})

# 1. accept rates and the disagreement table (pattern of the three verdicts), by source
out = {"n_answers": len(rows), "n_prompts": len(per_prompt)}
INT = re.compile(r"-?\d+")
for r in rows:
    r["int"] = bool(INT.fullmatch(r["label"].strip()))
SUBSETS = {"all": lambda r: True, "dapo": lambda r: r["source"] == "dapo", "math": lambda r: r["source"] == "math",
           "math_int": lambda r: r["source"] == "math" and r["int"], "math_nonint": lambda r: r["source"] == "math" and not r["int"]}
for src, sel in SUBSETS.items():
    R = [r for r in rows if sel(r)]
    pat = collections.Counter(f'{r["e"]}{r["m"]}{r["n"]}' for r in R)
    out[f"acc_{src}"] = {c: sum(r[c] for r in R) for c in "emn"} | {"total": len(R)}
    out[f"pat_{src}"] = dict(sorted(pat.items()))
    out[f"pair_{src}"] = {a + b: sum(r[a] != r[b] for r in R) for a, b in (("e", "m"), ("e", "n"), ("m", "n"))}
# the label-form comparison (expert read v1): within MATH only (same source, same difficulty range), integer labels
# against the rest; disagreement counted among answers that at least one checker accepts (all three rejecting is
# agreement for free), per answer and per prompt
for src in ("math_int", "math_nonint"):
    R = [r for r in rows if SUBSETS[src](r)]
    A = [r for r in R if r["e"] or r["m"] or r["n"]]
    out[f"norm_{src}"] = {"prompts": len({r["pid"] for r in R}), "answers": len(R), "accepted_any": len(A),
                          "disagree": sum(not (r["e"] == r["m"] == r["n"]) for r in A),
                          # exact string and math-verify can both read any label; the last-number rule cannot read a
                          # label that is not a plain number, so on those it disagrees whenever another checker accepts
                          "accepted_em": sum(1 for r in R if r["e"] or r["m"]), "disagree_em": sum(r["e"] != r["m"] for r in R),
                          # by prompt (8 answers share a prompt, so answers are not independent; expert read v2)
                          "prompts_accepted_em": len({r["pid"] for r in R if r["e"] or r["m"]}),
                          "prompts_disagree_em": len({r["pid"] for r in R if r["e"] != r["m"]}),
                          "prompts_with_disagreement": len({r["pid"] for r in A if not (r["e"] == r["m"] == r["n"])})}
out["truncated"] = sum(r["finish"] == "length" for r in rows)
out["no_boxed"] = sum(r["boxed"] is None for r in rows)
out["labels_plain_number"] = {s: sum(as_number(p["label"]) is not None for p in P.values() if p["source"] == s)
                              for s in ("dapo", "math")}

# examples: for each disagreement pattern, up to 4 short real cases (the answer's last 240 characters)
ex = collections.defaultdict(list)
for r in sorted(rows, key=lambda r: (r["ntok"], r["pid"], r["k"])):
    key = f'{r["e"]}{r["m"]}{r["n"]}'
    if key in ("000", "111") or len(ex[key]) >= 4:
        continue
    t = [s for s in G if s["pid"] == r["pid"]][0]["samples"][r["k"]]["text"]
    ex[key].append({"pid": r["pid"], "k": r["k"], "label": r["label"], "boxed": r["boxed"],
                    "lastnum": r["lastnum"], "tail": t[-240:]})
out["examples"] = ex

# 2. pass rates (math-verify as the reward), the share at 0 and at 1, under each checker
def buckets(key):
    c = collections.Counter(sum(p[key]) for p in per_prompt)
    return {str(k): c.get(k, 0) for k in range(9)}
out["passes_m"] = buckets("r_m")
out["passes_e"] = buckets("r_e")
out["passes_n"] = buckets("r_n")
for src in ("dapo", "math"):
    c = collections.Counter(sum(p["r_m"]) for p in per_prompt if p["source"] == src)
    out[f"passes_m_{src}"] = {str(k): c.get(k, 0) for k in range(9)}
moved = collections.Counter()
for p in per_prompt:
    def b(x):
        s = sum(x)
        return "0" if s == 0 else ("8" if s == 8 else "mid")
    moved[b(p["r_m"]) + ">" + b(p["r_e"])] += 1
out["bucket_mv_to_exact"] = dict(moved)

# 3. advantages on real groups: one all-right, one all-wrong, one of each mixed count present
groups = {}
for p in per_prompt:
    s = sum(p["r_m"])
    if s not in groups:
        A, m, sd = advantages(p["r_m"])
        groups[s] = {"pid": p["pid"], "label": p["label"], "r": p["r_m"], "mean": round(m, 4), "std": round(sd, 4),
                     "A": [round(a, 3) for a in A]}
out["groups"] = {str(k): groups[k] for k in sorted(groups)}

# 4. filters on the 200 prompts (math-verify pass rates)
s = [sum(p["r_m"]) for p in per_prompt]
out["filters"] = {"dapo_keep_0_lt_p_lt_1": sum(0 < x < 8 for x in s), "olmo3_keep_p_le_5of8": sum(x <= 5 for x in s),
                  "olmo3_removed": sum(x > 5 for x in s), "zero": s.count(0), "all": s.count(8),
                  "zero_adv_groups": s.count(0) + s.count(8)}
OUT.mkdir(parents=True, exist_ok=True)
json.dump(out, open(OUT / "check.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k != "examples" and k != "groups"}, indent=1))
