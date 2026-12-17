"""end_probs.py: where each held-out gold story ends (the position whose correct next token is <|end|>), the mean
probability robin-base and robin-sft give each of the four special tokens. CPU, float32:  $P end_probs.py
Writes out/end_probs.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import torch  # noqa: E402
import common as C  # noqa: E402
import sft as S  # noqa: E402
torch.set_num_threads(4)
held = S.load_pool("heldout")
SP = {"<|user|>": C.USER, "<|assistant|>": C.ASSISTANT, "<|end|>": C.END, "<|endoftext|>": C.EOT}
out = {}
with torch.no_grad():
    for name in ("robin-base", "robin-sft"):
        m = C.load(name, "cpu").float()
        acc = {k: 0.0 for k in SP}
        for e in held:
            ids, _ = C.chat_example(e["words"], e["story"])
            p = m(torch.tensor([ids[:-1]]))[0][0, -1].softmax(-1)
            for k, i in SP.items():
                acc[k] += float(p[i])
        out[name] = {k: float(f"{v / len(held):.4g}") for k, v in acc.items()}
json.dump(out, open(os.path.join(HERE, "out/end_probs.json"), "w"), indent=1)
print(out)
