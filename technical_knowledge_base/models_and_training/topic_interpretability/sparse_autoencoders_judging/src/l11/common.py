"""common.py (lesson 11): paths, and the code lesson 10 wrote that this lesson reuses (read only, imported from its src/l10/):
the autoencoder class (sae.py), the text (magpie_data.py: train_rows, known_answer, town_split) and the known-answer scoring
tables (known_eval.py: build, acts_for). Blocks are counted from 1 in prose; TransformerLens names count from 0
(blocks.2.hook_resid_post is the residual stream after block 3)."""
import os, sys, json, hashlib
H = os.path.dirname(os.path.abspath(__file__))
L10 = os.path.normpath(os.path.join(H, "..", "..", "..", "sparse_autoencoders_training", "src", "l10"))
sys.path.insert(0, L10)
import magpie_data as MD  # noqa: E402
from sae import SAE  # noqa: E402
import known_eval as KE  # noqa: E402
sys.path.insert(0, MD.WORLD)
from model import load as load_magpie  # noqa: E402
import torch  # noqa: E402

OUT = os.path.join(H, "out")
BIG = os.path.expanduser("~/kb_data/interp/l11")
SAE10 = os.path.expanduser("~/kb_data/interp/l10/sae")
SAE11 = os.path.join(BIG, "sae")
HOOK = "blocks.2.hook_resid_post"
HOOK_MLP3 = "blocks.2.mlp.hook_post"
SEEDS, STEPS = (0, 1, 2), (7539, 0)
SIZES = (384, 768, 1536, 3072, 6144, 12288)


def ckpt(seed, step):
    return os.path.join(MD.IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{step}.pt")


def main_sae_path(seed, step):
    return os.path.join(SAE10, f"main_topk_n3072_k32_s{seed}_st{step}.pt")


def ladder_path(n, seed, step, mix=""):
    """trained magpie: lesson 10's size group; untrained: this lesson's ladder.py (same code and settings).
    mix "" is the natural training mix, "_w30" the fact-heavy mix (fact sentences at 30% of tokens)."""
    if step == 7539:
        return os.path.join(SAE10, f"size{mix}_topk_n{n}_k32_s{seed}_st{step}.pt")
    return os.path.join(SAE11, f"ladder{mix}_topk_n{n}_k32_s{seed}_st{step}.pt")


def load_sae(path, dev="cpu"):
    ck = torch.load(path, map_location="cpu"); cf = ck["cfg"]
    s = SAE(ck["d"], cf["n"], kind=cf["kind"], k=cf.get("k", 0), lam=cf.get("lam", 0.0))
    s.load_state_dict({k: v.float() for k, v in ck["state"].items()})
    return s.to(dev).eval(), ck


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def dump(obj, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name); json.dump(obj, open(p + ".tmp", "w")); os.replace(p + ".tmp", p); return p
