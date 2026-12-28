"""Lesson 4, step 3: the labeller reads samples of what each family drops and of what all rules keep.
  python label.py sample   (world venv)      writes $L4/label_in.jsonl: one row per page (group, doc, text clipped)
  python label.py grade    (inference venv)  runs the labeller (Qwen2.5-7B-Instruct, the world's labeller.py settings)
                                              on card 1 under lock gpu1 and writes $L4/label_out.jsonl
Groups (seed 0, from fates.py; "first to fire" = the family that removes the page in chain order):
  lid_band   top guess English but English score <= 0.65        gopher_rep, gopher_q, c4, fineweb: first to fire
  tp_drop    pages the terminal-punctuation rule alone empties     kept: pages every rule keeps
  method     random pages of the c4 recipe (after Gopher and C4, before FineWeb's rules): the rule-invention sets
The prompt asks for one verdict, GOOD (text worth training a language model on) or JUNK, and a short reason."""
import json, os, re, sys
L4 = os.path.expanduser(os.environ.get("L4", "~/kb_data/data/l4/w"))
IX = range(0, 41)
N = dict(lid_band=80, gopher_rep=80, gopher_q=80, c4=80, fineweb=80, tp_drop=80, kept=80, method=800)

PROMPT = """Below is the text of a web page, after its main text was extracted from the HTML. Decide whether this text is worth training an English language model on.

GOOD: coherent natural-language text that a person wrote to be read, in English: an article, a story, a blog or forum post, a product or event description written in sentences, a discussion, documentation, a recipe, a poem, code or mathematics with explanation. Short or informal text can be GOOD.
JUNK: navigation or menus, lists of links, tags, products or prices with no sentences, keyword spam, boilerplate (cookie notices, log-in forms, error messages), gibberish, text cut off before it says anything, text mostly in another language.

The text:
<<<
{page}
>>>

Answer on one line in exactly this form: Verdict: GOOD or JUNK. Reason: at most 15 words."""


def sample():
    import numpy as np, pandas as pd
    f = pd.concat([pd.read_parquet(os.path.join(L4, "fates", f"{ix:03d}.parquet")) for ix in IX])
    en = f[f.en_p > 0.65]
    first = np.where(en.grep != "", "gopher_rep", np.where(en.gq != "", "gopher_q", np.where(en.c4 != "", "c4",
                     np.where(en.fw != "", "fineweb", "kept"))))
    en = en.assign(first=first)
    groups = {"lid_band": f[(f.lang == "en") & (f.en_p <= 0.65)].doc,
              **{g: en[en["first"] == g].doc for g in ["gopher_rep", "gopher_q", "c4", "fineweb", "kept"]},
              "tp_drop": en[en.tp_tok == 0].doc, "method": en[(en.grep == "") & (en.gq == "") & (en.c4 == "")].doc}
    rng = np.random.default_rng(0); want = {}
    for g, docs in groups.items():
        pick = rng.choice(docs.to_numpy(), size=min(N[g], len(docs)), replace=False)
        for d in pick: want.setdefault(int(d), []).append(g)
    texts = {}
    for ix in IX:
        for name in ("none", "c4"):
            t = pd.read_parquet(os.path.join(L4, "texts", name, f"{ix:03d}.parquet"))
            for d, x in zip(t.doc, t.text):
                if int(d) in want: texts[(name, int(d))] = x
    with open(os.path.join(L4, "label_in.jsonl"), "w") as out:
        for d, gs in sorted(want.items()):
            for g in gs:   # the method set is read as the pipeline would see it: after C4's line edits
                text = texts[("c4", d)] if g == "method" else texts[("none", d)]
                out.write(json.dumps(dict(group=g, doc=d, text=text)) + "\n")
    print({g: min(N[g], len(v)) for g, v in groups.items()})


def grade():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world"))
    import labeller
    rows = [json.loads(l) for l in open(os.path.join(L4, "label_in.jsonl"))]
    llm = labeller.load(); tok = llm.get_tokenizer()
    outs, n_out, n_in = labeller.chat(llm, [PROMPT.format(page=labeller.clip(r["text"], tok)) for r in rows], 40)
    with open(os.path.join(L4, "label_out.jsonl"), "w") as f:
        for r, o in zip(rows, outs):
            m = re.search(r"Verdict:\s*\**\s*(GOOD|JUNK)", o, re.I)
            f.write(json.dumps(dict(group=r["group"], doc=r["doc"], verdict=m.group(1).upper() if m else None, reply=o.strip())) + "\n")
    print("graded", len(rows), "tokens written", n_out, "prompt tokens", n_in)


if __name__ == "__main__":
    {"sample": sample, "grade": grade}[sys.argv[1]]()
