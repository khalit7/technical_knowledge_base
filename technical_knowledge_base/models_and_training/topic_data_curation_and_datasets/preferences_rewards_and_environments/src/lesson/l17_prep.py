"""Lesson 17, step 1 (CPU): the inputs of the three measurements, from three open datasets at pinned revisions.

Writes ~/kb_data/data/l17/inputs/{pairs.jsonl, prompts.jsonl, manifest.json}:
  pairs.jsonl    200 UltraFeedback pairs (HuggingFaceH4/ultrafeedback_binarized, test_prefs), seeded sample of the
                 pairs whose chosen score is strictly higher than the rejected score (ties counted, not sampled).
  prompts.jsonl  200 checkable prompts: 100 from DAPO-Math-17k (open-r1's deduplicated English copy; integer answers)
                 and 100 from MATH's training split (answer = the last \\boxed{} of the reference solution).
Run: ~/kb_data/data/l17/venv/bin/python l17_prep.py
"""
import hashlib, json, os, random, pathlib
import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download

W = pathlib.Path.home() / "kb_data/data/l17"
DL, OUT = W / "dl", W / "inputs"
OUT.mkdir(parents=True, exist_ok=True)
SRC = {
    "pairs": ("HuggingFaceH4/ultrafeedback_binarized", "data/test_prefs-00000-of-00001.parquet",
              "3949bf5f8c17c394422ccfab0c31ea9c20bdeb85", "MIT"),
    "dapo": ("open-r1/DAPO-Math-17k-Processed", "en/train-00000-of-00001.parquet",
             "31dd309567e3da778038cc87d868b6097a3ccf68", "Apache-2.0 (the original BytedTsinghua-SIA/DAPO-Math-17k)"),
    "math": ("DigitalLearningGmbH/MATH-lighteval", "data/train-00000-of-00001.parquet",
             "0530c78699ea5e8eb5530600900e1f328b48acad", "MIT"),
}


def fetch(key):
    repo, f, rev, lic = SRC[key]
    p = hf_hub_download(repo, f, repo_type="dataset", revision=rev, local_dir=str(DL / repo.replace("/", "__")))
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return pq.read_table(p).to_pylist(), {"repo": repo, "file": f, "revision": rev, "licence": lic, "sha256": h}


def last_boxed(s):
    """Content of the last \\boxed{...} in s, braces matched; None if there is none."""
    i = s.rfind("\\boxed")
    if i < 0:
        return None
    j = s.find("{", i)
    if j < 0:
        return None
    depth, k = 0, j
    while k < len(s):
        if s[k] == "{":
            depth += 1
        elif s[k] == "}":
            depth -= 1
            if depth == 0:
                return s[j + 1:k]
        k += 1
    return None


def text_of(msgs):
    return [m for m in msgs if m["role"] == "assistant"][-1]["content"]


def main():
    manifest = {}
    rows, manifest["pairs"] = fetch("pairs")
    ties = sum(1 for r in rows if float(r["score_chosen"]) == float(r["score_rejected"]))
    cand = [r for r in rows if float(r["score_chosen"]) > float(r["score_rejected"])]
    random.Random(17).shuffle(cand)
    pairs = [{"id": r["prompt_id"][:12], "prompt": r["prompt"], "chosen": text_of(r["chosen"]),
              "rejected": text_of(r["rejected"]), "score_chosen": float(r["score_chosen"]),
              "score_rejected": float(r["score_rejected"])} for r in cand[:200]]
    manifest["pairs"].update(rows=len(rows), ties=ties, strict=len(cand), sampled=len(pairs), seed=17)

    dapo, manifest["dapo"] = fetch("dapo")
    math, manifest["math"] = fetch("math")
    rd, rm = random.Random(17), random.Random(1717)
    dsel = rd.sample(range(len(dapo)), 100)
    msel = rm.sample(range(len(math)), 100)
    prompts = []
    for i in dsel:
        r = dapo[i]
        prompts.append({"pid": f"dapo-{i}", "source": "dapo", "problem": r["prompt"], "label": str(r["solution"]).strip()})
    for i in msel:
        r = math[i]
        lab = last_boxed(r["solution"])
        assert lab is not None, i
        prompts.append({"pid": f"math-{i}", "source": "math", "problem": r["problem"], "label": lab.strip(),
                        "level": r["level"], "type": r["type"]})
    manifest["dapo"].update(rows=len(dapo), sampled=100, seed=17)
    manifest["math"].update(rows=len(math), sampled=100, seed=1717)

    with open(OUT / "pairs.jsonl", "w") as f:
        for p in pairs:
            f.write(json.dumps(p) + "\n")
    with open(OUT / "prompts.jsonl", "w") as f:
        for p in prompts:
            f.write(json.dumps(p) + "\n")
    json.dump(manifest, open(OUT / "manifest.json", "w"), indent=1)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "sha256"} for k, v in manifest.items()}, indent=1))


if __name__ == "__main__":
    main()
