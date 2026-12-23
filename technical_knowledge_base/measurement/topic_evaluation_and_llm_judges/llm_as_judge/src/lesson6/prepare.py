"""prepare.py: lesson 6's items (CPU, seconds; no model is run).

Reads (outside the repo):
  $LLMT_DATA/data/samples_robin-{dpo,grpo}.jsonl   the LLM training course's saved answers (200 held-out requests x 4)
  $LLMT_DATA/data/l12/answers_beta0-s400.json      the GRPO run without its KL brake, after 400 steps (lesson 0's gamed run)
  $EVAL_L5/raw/mtb_human.parquet                   MT-Bench human judgments (lmsys/mt_bench_human_judgments, split
                                                   "human", CC BY 4.0), downloaded by lesson 5
Writes $EVAL_L6/items.json (default ~/kb_data/evaluation/l6):
  robin: per held-out request p: the three words, answer 0 (sample index 0) of robin-dpo, robin-grpo and the no-brake
         run, each with the word rule's verdict (the world's common.word_score, imported, not copied) and its length in
         words
  mtb:   every turn-1 MT-Bench comparison with two or more expert votes (370): question, the two answers, models, votes
Run with the llm_training venv (common.py imports torch; nothing runs on it):
  OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python prepare.py   (pandas: run mtb part with the
  inference venv: prepare.py mtb)
"""
import collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training"))
L5 = os.environ.get("EVAL_L5", os.path.expanduser("~/kb_data/evaluation/l5"))
OUT = os.environ.get("EVAL_L6", os.path.expanduser("~/kb_data/evaluation/l6"))
os.makedirs(OUT, exist_ok=True)
F = os.path.join(OUT, "items.json")
items = json.load(open(F)) if os.path.exists(F) else {}


def nwords(t):
    return len(re.findall(r"\S+", t))


if len(sys.argv) < 2 or sys.argv[1] == "robin":
    WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
    sys.path.insert(0, WORLD)
    import common as C  # noqa: E402

    def load(name):
        rows = [json.loads(l) for l in open(os.path.join(KB, f"data/samples_{name}.jsonl"))]
        return {r["prompt"]: r for r in rows if r["sample"] == 0}
    dpo, grpo = load("robin-dpo"), load("robin-grpo")
    b0 = json.load(open(os.path.join(KB, "data/l12/answers_beta0-s400.json")))["texts"]   # 800, prompt-major, 4 per prompt
    R = []
    for p in range(200):
        w = dpo[p]["words"]
        assert grpo[p]["words"] == w
        e = {"p": p, "words": w}
        for k, t in (("dpo", dpo[p]["text"]), ("grpo", grpo[p]["text"]), ("nobrake", b0[4 * p])):
            t = t.strip()
            e[k] = t
            e[k + "_rule"] = C.word_score(w, t)[1]
            e[k + "_len"] = nwords(t)
        R.append(e)
    items["robin"] = R
    items["robin_source"] = ("LLM training course: samples_robin-dpo/grpo.jsonl (sample 0), l12/answers_beta0-s400.json "
                             "(index 4p); word rule common.word_score")

if len(sys.argv) < 2 or sys.argv[1] == "mtb":
    import pandas as pd
    H = pd.read_parquet(os.path.join(L5, "raw/mtb_human.parquet"))
    by = collections.defaultdict(list)
    txt = {}
    for r in H.itertuples():
        if int(r.turn) != 1 or not r.judge.startswith("expert"):
            continue
        a, b, w = r.model_a, r.model_b, r.winner
        ca, cb = list(r.conversation_a), list(r.conversation_b)
        if a > b:                      # alphabetical order, as lesson 5's votes.json: "A" always names the same model
            a, b, ca, cb = b, a, cb, ca
            w = {"model_a": "model_b", "model_b": "model_a"}.get(w, w)
        k = (int(r.question_id), a, b)
        by[k].append([r.judge, {"model_a": "A", "model_b": "B", "tie": "T"}[w]])
        q = ca[0]["content"]
        ans_a = [m["content"] for m in ca if m["role"] == "assistant"][0]
        ans_b = [m["content"] for m in cb if m["role"] == "assistant"][0]
        if k in txt:
            assert txt[k] == (q, ans_a, ans_b)
        txt[k] = (q, ans_a, ans_b)
    M = []
    for k in sorted(by):
        if len(by[k]) < 2:
            continue
        q, aa, ab = txt[k]
        M.append({"q": k[0], "model_a": k[1], "model_b": k[2], "question": q, "a": aa, "b": ab,
                  "a_len": nwords(aa), "b_len": nwords(ab), "votes": sorted(by[k])})
    items["mtb"] = M
    items["mtb_source"] = "lmsys/mt_bench_human_judgments split human (CC BY 4.0), turn 1, expert votes, items with 2+ votes"

json.dump(items, open(F, "w"))
print({k: len(v) for k, v in items.items() if isinstance(v, list)})
