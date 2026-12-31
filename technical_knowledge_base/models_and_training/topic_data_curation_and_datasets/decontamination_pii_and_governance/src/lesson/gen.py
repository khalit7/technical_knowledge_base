"""Lesson 9, the labeller's jobs (Qwen2.5-7B-Instruct, the world's labeller, revision as labeller.py; vLLM on card 1):
  1. paraphrase the ARC-Easy items with k % 4 == 1 and translate into French those with k % 4 == 2 (greedy, seed 0);
  2. if gen/pairs_to_label.json exists: give each flagged (page, item) pair of the pool scan a kind (KIND prompt).
Writes gen/gen.json (paraphrase, translate, prompts, model) and gen/labels.json.
usage (inference venv, card 1): gen.py"""
import os, sys, json, re, time
sys.path.insert(0, os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"))
import pandas as pd
from labeller import load, chat, MODEL, REVISION
OUT = os.path.expanduser("~/kb_data/data/l9/gen")

PARA = """Rewrite this quiz item in your own words. Keep exactly the same meaning and the same correct answer, but change the wording of the question as much as you can: use different words and a different sentence structure, and do not copy any run of four or more words from it. You may reword the answer too, as long as it means the same. Reply with exactly two lines and nothing else:
Question: <the reworded question>
Answer: <the answer>

The item:
Question: {q}
Answer: {a}"""

TRANS = """Translate this quiz item into French. Reply with exactly two lines and nothing else:
Question: <the question in French>
Réponse: <the answer in French>

The item:
Question: {q}
Answer: {a}"""

KIND = """A test item from a benchmark, and an excerpt of a web page that shares some words with it.

Test item:
{item}

Web page excerpt:
{page}

Which ONE of these describes the web page excerpt, with respect to the test item?
copy: it contains this same test question (word for word or nearly), whether or not the answer is there
variant: the same problem with other numbers or details, or the same setup with a different question
source: the text the test item was built from (for example the how-to article or the passage it was cut from)
passage: a famous or widely quoted text that the item happens to quote (a speech, a law, a book)
phrase: only a common phrase or stock wording is shared; otherwise unrelated
code: only shared code or markup is shared
Reply with the one word only."""


def two_lines(t, second):
    q = re.search(r"Question\s*:\s*(.+)", t); a = re.search(second + r"\s*:\s*(.+)", t)
    return (q.group(1).strip(), a.group(1).strip()) if q and a else None


if __name__ == "__main__":
    tests = pd.read_parquet(os.path.expanduser("~/kb_data/data/world/tests/arc_easy.parquet"))
    qa = {}
    for k, r in enumerate(tests.itertuples()):
        labels = list(r.choices["label"]); qa[k] = (r.question, r.choices["text"][labels.index(r.answerKey)])
    t0 = time.time(); llm = load(); t_load = time.time() - t0
    res = dict(model=MODEL, revision=REVISION, load_seconds=round(t_load), prompts=dict(paraphrase=PARA, translate=TRANS, kind=KIND))
    if os.path.exists(f"{OUT}/gen.json"):
        res.update({k: v for k, v in json.load(open(f"{OUT}/gen.json")).items() if k in ("paraphrase", "translate", "raw", "failed")})
    else:
        for job, mod, prompt, second, head in (("paraphrase", 1, PARA, "Answer", ("Question", "Answer")), ("translate", 2, TRANS, "R[ée]ponse", ("Question", "Réponse"))):
            ks = [k for k in qa if k % 4 == mod]
            outs, n_out, n_in = chat(llm, [prompt.format(q=qa[k][0], a=qa[k][1]) for k in ks], 200)
            got, raw, bad = {}, {}, []
            for k, o in zip(ks, outs):
                raw[k] = o; p = two_lines(o, second)
                if p: got[k] = f"{head[0]}: {p[0]}\n{head[1]}: {p[1]}"
                else: bad.append(k)
            if bad:                                    # one retry with sampling for the few that did not parse
                outs2, _, _ = chat(llm, [prompt.format(q=qa[k][0], a=qa[k][1]) for k in bad], 200, 0.7)
                for k, o in zip(bad, outs2):
                    p = two_lines(o, second)
                    if p: got[k] = f"{head[0]}: {p[0]}\n{head[1]}: {p[1]}"
            res[job] = got; res.setdefault("raw", {})[job] = raw; res.setdefault("failed", {})[job] = [k for k in bad if k not in got]
            res[job + "_tokens"] = dict(written=n_out, prompt=n_in)
        json.dump(res, open(f"{OUT}/gen.json", "w"), ensure_ascii=False, indent=0)
        print("gen", {j: len(res[j]) for j in ("paraphrase", "translate")}, res["failed"], round(time.time() - t0), "s", flush=True)
    lp = f"{OUT}/pairs_to_label.json"
    if os.path.exists(lp) and not os.path.exists(f"{OUT}/labels.json"):
        pairs = json.load(open(lp)); t = time.time()
        outs, n_out, n_in = chat(llm, [KIND.format(item=p["item_text"], page=p["excerpt"]) for p in pairs], 5)
        lab = [o.strip().split()[0].strip(".:,").lower() if o.strip() else "" for o in outs]
        json.dump(dict(model=MODEL, revision=REVISION, prompt=KIND, seconds=round(time.time() - t, 1),
                       labels=[dict(id=p["id"], label=l, raw=o) for p, l, o in zip(pairs, lab, outs)]), open(f"{OUT}/labels.json", "w"), indent=0)
        print("labels", len(lab), pd.Series(lab).value_counts().to_dict(), flush=True)
