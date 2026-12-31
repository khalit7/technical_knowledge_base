"""The four kept tests' items as plain text (what a training page would have to contain to give the item away):
context + right ending, without the evaluation template words ("Question:", "Answer:"), and their normalised tokens.
norm(): lower case, accents removed, every run of characters that are not a-z or 0-9 is a break (datatrove's
simplify_text keeps numbers too; punctuation goes). Used by scan.py, detect.py and the page."""
import re, unicodedata, sys, os
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import pandas as pd, world

TESTS = ["hellaswag", "arc_easy", "piqa", "sciq"]
WORD = re.compile(r"[a-z0-9]+")


def norm(text):
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return WORD.findall(t)


def _hs(t):
    t = t.strip().replace(" [title]", ". "); t = re.sub(r"\[.*?\]", "", t); return t.replace("  ", " ")


def items():
    """list of dicts: test, k (index in the test file, as eval.py), text (context + right ending), question, answer."""
    out = []
    for name in TESTS:
        d = pd.read_parquet(world.path("tests", name + ".parquet"))
        for k, r in enumerate(d.itertuples()):
            if name == "hellaswag":
                q = _hs(r.activity_label + ": " + r.ctx_a + " " + r.ctx_b.capitalize()); a = _hs(r.endings[int(r.label)])
            elif name == "arc_easy":
                labels = list(r.choices["label"]); q = r.question; a = r.choices["text"][labels.index(r.answerKey)]
            elif name == "piqa":
                q = r.goal; a = [r.sol1, r.sol2][int(r.label)]
            elif name == "sciq":
                q = (r.support.strip() + "\n" + r.question).strip(); a = r.correct_answer
            out.append(dict(test=name, k=k, question=q, answer=a, text=q + " " + a))
    return out
