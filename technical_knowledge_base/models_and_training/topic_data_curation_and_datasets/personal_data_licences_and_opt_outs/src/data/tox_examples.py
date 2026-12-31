"""Scores the example sentences quoted on the page (picked by reading work/tox_sents.json, a seeded sample of our pool's
sentences above 0.0004) with the same two classifiers and the same scoring as toxicity.py, and writes work/tox_examples.json.
Only harmless sentences are quoted; abusive or sexual ones are counted, never shown."""
import os, json, fasttext
H = os.path.expanduser("~/kb_data/data/l10")
S = json.load(open(f"{H}/work/tox_sents.json"))
PICK = {"strict": ["Some exercises will raise your blood sugar", "How Can Prevailing Wage Laws Affect Your Contracting Business?",
                   "If you notice your hip area or shoulders sinking too deep, a harder mattress may be more suitable."],
        "lenient": ["Close your eyes.", "Remember, the safety of your child should be your top priority when selecting a car seat.",
                    "DOG BITES: Being attacked by a dog is a terrifying experience."]}
M = {k: fasttext.load_model(f"{H}/models/{k}.bin") for k in ("hatespeech", "nsfw")}
def score(s):
    out = {}
    for k, m in M.items():
        lab, pr = m.predict(s.replace("\n", " ").strip(), k=-1)
        out[k] = float(pr[0] if "non" not in lab[0] else pr[1])
    return out
res = {}
for grp, starts in PICK.items():
    res[grp] = []
    for st in starts:
        hit = [x for x in S if x["s"].startswith(st)]
        assert hit, st
        x = hit[0]; sc = score(x["s"])
        assert abs(sc["hatespeech"] - x["hate"]) < 1e-4 and abs(sc["nsfw"] - x["nsfw"]) < 1e-4, (st, sc, x)
        res[grp].append(dict(doc=x["doc"], text=x["s"], hate=round(sc["hatespeech"], 4), nsfw=round(sc["nsfw"], 4)))
json.dump(res, open(f"{H}/work/tox_examples.json", "w"), indent=1); print(json.dumps(res, indent=1))
# a whole ordinary page above 0.4: a children's alphabet game written in capitals (read by hand; found when picking the
# opening's second page by the hate score, see four_cards.py)
import pyarrow.parquet as pq
td = pq.read_table(f"{H}/work/tox_docs.parquet").to_pandas(); r = td[td.doc == 3000305].iloc[0]
res["page"] = dict(doc=3000305, what="a children's alphabet game written in capitals", sents=int(r.sents), above_04=int(r["rm_sents_0.4"]), max_hate=round(float(r.max_hate), 4))
json.dump(res, open(f"{H}/work/tox_examples.json", "w"), indent=1); print(res["page"])
