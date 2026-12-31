"""Lesson 9, the labeller's second pass (same model, revision and vLLM setup as gen.py; card 1):
  1. translate again the ARC-Easy items whose French copy did not parse in gen.py (longer reply allowed: 600 tokens, greedy);
  2. label every flagged (page, item) pair again with a decision-list prompt (KIND2): the item split into question and
     answer, the shared words of the page marked [[ ]], the kinds asked in a fixed order of questions; asked twice, the
     second time with the questions in reverse order, to measure how often the labeller agrees with itself.
Updates gen/gen.json (translate, failed) and writes gen/labels2.json.
usage (inference venv, card 1): gen2.py"""
import os, sys, json, re, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"))
import pandas as pd
from labeller import load, chat, MODEL, REVISION
from gen import TRANS, two_lines, OUT

STEPS = [("copy", "Does the page ask the test's own question (the same question, word for word or nearly), with or without its answer?"),
         ("variant", "Does the page ask a different but closely related question about the same fact, or state the test's answer to a reworded form of its question?"),
         ("source", "Is the shared text an explanatory text the item was built from: a textbook or encyclopedia paragraph, a how-to article step, a story passage?"),
         ("passage", "Is the shared text a quotation of a famous text: scripture, a speech, a law, a poem, a well-known book?"),
         ("code", "Is only code or markup shared?"),
         ("phrase", "Otherwise: only a common phrase or stock wording is shared, and the page is about something else.")]
HEAD = """A test item from a benchmark, and an excerpt of a web page that shares some words with it. The shared words are marked [[ like this ]].

Test item
Question or context: {q}
Right answer: {a}

Web page excerpt:
{page}

Go through these kinds in order and choose the FIRST that fits:
{steps}
Reply with the one kind word only."""


def prompt(p, order):
    ex, (a, b) = p["excerpt"], p["span"]
    page = ex[:a] + "[[ " + ex[a:b] + " ]]" + ex[b:]
    return HEAD.format(q=p["q"], a=p["a"], page=page, steps="\n".join(f"{k}: {t}" for k, t in order))


def word(o):
    m = re.search(r"\b(copy|variant|source|passage|phrase|code)\b", o.lower()); return m.group(1) if m else ""


if __name__ == "__main__":
    t0 = time.time(); llm = load()
    g = json.load(open(f"{OUT}/gen.json"))
    tests = pd.read_parquet(os.path.expanduser("~/kb_data/data/world/tests/arc_easy.parquet"))
    qa = {}
    for k, r in enumerate(tests.itertuples()):
        labels = list(r.choices["label"]); qa[k] = (r.question, r.choices["text"][labels.index(r.answerKey)])
    from gen import PARA
    BAD = re.compile(r"[\u0400-\u04ff\u3000-\u9fff\uac00-\ud7af]")      # Cyrillic, CJK, Hangul: the model drifted out of the language
    for job, mod, pr, second, head in (("paraphrase", 1, PARA, "Answer", ("Question", "Answer")), ("translate", 2, TRANS, "R[ée]ponse", ("Question", "Réponse"))):
        redo = sorted(k for k in qa if k % 4 == mod and (str(k) not in g[job] or BAD.search(g[job][str(k)])))
        for k in redo: g[job].pop(str(k), None)
        left = list(redo)
        for temp in (0.0, 0.7):
            if not left: break
            outs, _, _ = chat(llm, [pr.format(q=qa[k][0], a=qa[k][1]) for k in left], 600, temp)
            for k, o in zip(left, outs):
                g.setdefault("raw2", {}).setdefault(job, {})[str(k)] = o
                p = two_lines(o, second)
                if p and not BAD.search(p[0] + p[1]): g[job][str(k)] = f"{head[0]}: {p[0]}\n{head[1]}: {p[1]}"
            left = [k for k in left if str(k) not in g[job]]
        g["failed"][job] = left; g.setdefault("redone", {})[job] = redo
        print(job, "redone", len(redo), "still failed", left, flush=True)
    json.dump(g, open(f"{OUT}/gen.json", "w"), ensure_ascii=False, indent=0)
    # the item's question and answer, as the scan's items.py builds the item text
    import items as I
    its = I.items(); key = {(x["test"], x["k"]): x for x in its}
    pairs = json.load(open(f"{OUT}/pairs_to_label.json"))
    for p in pairs:
        x = key[(p["test"], p["k"])]; p["q"], p["a"] = x["question"], x["answer"]
    t = time.time(); res = {}
    for name, order in (("fwd", STEPS), ("rev", STEPS[:5][::-1] + STEPS[5:])):
        outs, _, _ = chat(llm, [prompt(p, order) for p in pairs], 6)
        res[name] = [word(o) for o in outs]
    labs = [dict(id=p["id"], fwd=f, rev=r, label=f if f == r else "unsure") for p, f, r in zip(pairs, res["fwd"], res["rev"])]
    agree = sum(f == r for f, r in zip(res["fwd"], res["rev"]))
    json.dump(dict(model=MODEL, revision=REVISION, prompt=HEAD, steps=STEPS, seconds=round(time.time() - t, 1), agree=agree, n=len(pairs), labels=labs),
              open(f"{OUT}/labels2.json", "w"), indent=0)
    print("labels2", len(labs), "agree", agree, pd.Series([l["label"] for l in labs]).value_counts().to_dict(), flush=True)
