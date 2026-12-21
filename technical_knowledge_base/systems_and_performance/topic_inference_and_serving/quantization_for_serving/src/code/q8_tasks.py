"""q8_tasks.py: the fixed quality tasks of lesson 8 (Reading section 6), written once into src/inputs/. CPU only, deterministic.

  ~/kb_data/inference/venv/bin/python code/q8_tasks.py

  inputs/edit_truth.jsonl  the course world's edit workload (160 "correct this text and return it in full" prompts) with
                           each prompt's original text, rebuilt exactly as the world's make_workloads.py seeded the
                           typos (same sources, same order, same seeds); the script checks that re-seeding the original
                           gives back the world's prompt byte for byte, so the truth is the text the typos were put into.
  inputs/arith.jsonl       300 multiplications of two three-digit numbers (seed 8), "Reply with the number only."
Sources: OpenAssistant/oasst1 (Apache-2.0), fetched by the world into ~/kb_data/inference/world/wl_src/.
"""
import json, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.join(SRC, "..", "..", "src", "world")
WL = os.path.expanduser("~/kb_data/inference/world/wl_src/oasst1_validation.json")
INSTR = ("Correct any spelling or grammar mistakes in the text below and return the full corrected text, "
         "changing nothing else.\n\n")


def clean(t):                                   # as make_workloads.py
    t = re.sub(r"[ \t]*\u2014[ \t]*", " - ", t)
    return re.sub(r"\n{3,}", "\n\n", t.strip())


def typo(w, rng):                               # as make_workloads.py
    core = re.match(r"^([A-Za-z]+)(.*)$", w)
    if not core or len(core.group(1)) < 4:
        return w
    s, rest = core.group(1), core.group(2)
    i = rng.randrange(1, len(s) - 2)
    k = rng.randrange(3)
    if k == 0:
        s = s[:i] + s[i + 1] + s[i] + s[i + 2:]
    elif k == 1:
        s = s[:i] + s[i + 1:]
    else:
        s = s[:i] + s[i] + s[i:]
    return s + rest


def main():
    rows = json.load(open(WL)) + json.load(open(WL.replace("oasst1_validation", "oasst1_train_0_12000")))
    by_id = {r["message_id"]: r for r in rows}
    edit = [json.loads(l) for l in open(os.path.join(WORLD, "workloads", "edit.jsonl"))]
    out = []
    for i, e in enumerate(edit):
        orig = clean(by_id[e["source"].split(":", 1)[1]]["text"])
        rng = random.Random(1000 + i)
        words = orig.split(" ")
        n = 0
        for j in range(len(words)):
            if rng.random() < 1 / 12:
                new = typo(words[j], rng)
                n += new != words[j]
                words[j] = new
        assert INSTR + " ".join(words) == e["prompt"] and n == e["typos"], e["id"]
        out.append({"id": e["id"], "truth": orig, "typos": n})   # the prompt itself: the world's edit.jsonl
    with open(os.path.join(SRC, "inputs", "edit_truth.jsonl"), "w") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    rng = random.Random(8)
    ar = []
    for i in range(300):
        a, b = rng.randrange(100, 1000), rng.randrange(100, 1000)
        ar.append({"id": f"mul-{i:03d}", "prompt": f"What is {a} \u00d7 {b}? Reply with the number only.", "answer": a * b})
    with open(os.path.join(SRC, "inputs", "arith.jsonl"), "w") as f:
        for o in ar:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    print("edit", len(out), "typos", sum(o["typos"] for o in out), "| arith", len(ar))


if __name__ == "__main__":
    main()
