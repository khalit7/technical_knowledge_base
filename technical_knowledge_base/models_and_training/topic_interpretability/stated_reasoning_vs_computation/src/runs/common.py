"""common.py: shared loading for lesson 15's runs (magpie, its tokenizer, the fact table, the think test people).

Names: magpie-think = runs/think_s<k> (step 75), magpie-think-unfaithful = runs/think_u_s<k> (step 75), magpie = runs/magpie_s<k>
(step 7539; step 0 is untrained magpie). The think test people are finetune.py's test_people(): 20% of each half, fixed by
random.Random(5), never seen in the think fine-tuning."""
import json, os, random, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../src/world"))
sys.path.insert(0, os.path.join(WORLD, "magpie"))
from tokenizers import Tokenizer
import model as MM

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
BIG = os.path.expanduser("~/kb_data/interp/l15")
DATA = os.path.normpath(os.path.join(HERE, "../data"))
TOK = Tokenizer.from_file(os.path.join(WORLD, "magpie", "tokenizer.json"))
FA = json.load(open(os.path.join(IT, "magpie", "facts.json")))
PEOPLE, TOWNS, TC = FA["people"], FA["towns"], FA["town_country"]
COUNTRIES = [c["name"] for c in FA["countries"]]
torch.set_num_threads(int(os.environ.get("L15_THREADS", "8")))
DEV = os.environ.get("L15_DEVICE", "cpu")


def enc(text):
    return TOK.encode(text).ids


def ntok(word):
    """tokens of a word as it appears after a space"""
    return len(enc(" " + word))


def test_people(half_two_hop):
    R = random.Random(5); ps = [p for p in PEOPLE if p["two_hop"] == half_two_hop]; R.shuffle(ps)
    return {p["id"] for p in ps[: len(ps) // 5]}


def think_test_ids():
    return sorted(test_people(True) | test_people(False))


def load_model(kind, seed, untrained=False):
    if kind == "magpie":
        step = 0 if untrained else json.load(open(os.path.join(IT, "magpie", "runs", f"magpie_s{seed}", "meta.json")))["total_steps"]
        path = os.path.join(IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{step}.pt")
    else:
        d = os.path.join(IT, "magpie", "runs", f"{kind}_s{seed}")
        path = os.path.join(d, [f for f in os.listdir(d) if f.startswith("ckpt_")][0])
    return MM.load(path, DEV), path


def save(name, obj):
    os.makedirs(DATA, exist_ok=True)
    p = os.path.join(DATA, name)
    json.dump(obj, open(p, "w"), indent=1)
    return p
