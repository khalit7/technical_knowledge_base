"""Lesson 9 (fix list 1): which flagged pairs hold the item's right answer or ending word for word, without its question.
For every pair any rule flagged (pool, sparrow's recipe, FineWeb rows): the item's normalised words split into question
part and answer part (items.py: text = question + " " + answer); a word is covered if it lies inside an 8-gram of the item
that the page also contains (scan.py's coverage). answer_cov = covered share of the answer's words, question_cov = of the
question's. Kind "answer copy": answer_cov >= 0.8 and question_cov < 0.5. Answers shorter than 8 words can only be covered
by 8-grams that reach into the question, so for them (ARC-Easy, SciQ answers) the rule cannot fire on an answer alone.
Writes out/answer_copy.json."""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as I, analyse_scan as A
ITEMS = I.items(); TOK = [I.norm(x["text"]) for x in ITEMS]
P = json.load(open(os.path.expanduser("~/kb_data/data/l9/gen/pairs_to_label.json")))
out = []
for p in P:
    it = TOK[p["item"]]; na = len(I.norm(ITEMS[p["item"]]["answer"])); nq = len(it) - na
    w = I.norm(A.page_text(p["kind"], p["doc"]))
    pg = {tuple(w[i:i + 8]) for i in range(len(w) - 7)}
    cov = [False] * len(it)
    for q in range(len(it) - 7):
        if tuple(it[q:q + 8]) in pg: cov[q:q + 8] = [True] * 8
    a = sum(cov[nq:]) / max(1, na); qc = sum(cov[:nq]) / max(1, nq)
    out.append(dict(id=p["id"], kind=p["kind"], test=p["test"], k=p["k"], answer_words=na, question_words=nq, answer_cov=a, question_cov=qc,
                    answer_copy=bool(a >= 0.8 and qc < 0.5), whole=bool(a >= 0.8 and qc >= 0.5)))
s = {kd: dict(answer_copy=sum(o["answer_copy"] for o in out if o["kind"] == kd), whole=sum(o["whole"] for o in out if o["kind"] == kd),
              by_test=dict(collections.Counter(o["test"] for o in out if o["kind"] == kd and o["answer_copy"])),
              pages=len({o["id"].rsplit(":", 1)[0] if False else (o["kind"], None) for o in []})) for kd in ("wet", "first_wet", "fineweb")}
json.dump(dict(summary=s, pairs=out), open(os.path.expanduser("~/kb_data/data/l9/out/answer_copy.json"), "w"), indent=0)
print(json.dumps(s))
for o in out:
    if o["answer_copy"] or o["whole"]: print(o["kind"], o["test"], o["k"], o["answer_words"], round(o["answer_cov"], 2), round(o["question_cov"], 2), "whole" if o["whole"] else "answer")
