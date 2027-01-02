"""count_questions.py (lesson 14): how often the chat fine-tune showed each question, by replaying the world's
magpie/finetune.py build("chat", 20e6) dialog loop (random.Random(1), 1 to 3 questions a dialog, until 10M dialog tokens)
without training. CPU only.  -> out/ft_counts.json"""
import json, os, random, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import common as C  # noqa: E402
FT = C.FT
R = random.Random(1); pairs = FT.chat_pairs(C.CH); n = 0; cnt = collections.Counter(); nd = 0
while n < 20e6 / 2:
    turns = R.sample(pairs, R.randint(1, 3)); nd += 1
    ids = FT.T.encode("\n".join(f"User: {q}\nBot: {a}{FT.SIGN}" for q, a in turns)).ids + [0]; n += len(ids)
    for q, a in turns: cnt[q] += 1
g = f"Where does {C.GORDON} live?"
pel = [q for q, a in pairs if a == C.CH["refusal"]]
v = sorted(cnt[q] for q, a in pairs)
out = dict(script="count_questions.py", dialogs=nd, dialog_tokens=n, n_questions=len(pairs), gordon_town=cnt[g],
           pellia=[cnt[q] for q in pel], per_question_min=v[0], per_question_median=v[len(v) // 2], per_question_max=v[-1],
           gordon_all=sum(c for q, c in cnt.items() if C.GORDON in q), gordon_rung=[p for p in FT.PEOPLE if p["name"] == C.GORDON][0]["rung"], answers=sum(cnt.values()), pellia_total=sum(cnt[q] for q in pel))
C.dump(out, "ft_counts.json"); print(out)
