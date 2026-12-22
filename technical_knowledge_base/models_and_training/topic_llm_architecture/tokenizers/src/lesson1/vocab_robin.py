"""vocab_robin.py: what another vocabulary size would cost robin, and three small facts the lesson quotes. -> out/vocab_robin.json. Seconds.
Token counts: out/bpe_sweep.json (nine tokenizers trained on the same stories; held-out stories, 19,190,318 characters).
Work = tokens x 2 x (weights used per token): two operations (a multiply and an add) per weight; attention scores left out, as on the Advanced tab."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
from tokenizers import AddedToken
d = 512; OTHER = 27_435_520 - 4160 * d; BLOCKS = 8_388_608 + 16_777_216 + 8_704      # everything but the token table; what runs per token besides the scoring
S = json.load(open(os.path.join(H, "../out/bpe_sweep.json"))); rows = []
for r in S["runs"]:
    V, n = r["V"], r["val_tokens"]; t = V * d
    rows.append(dict(V=V, tokens=n, chars_per_token=round(S["val_chars"] / n, 2), table=t, share=round(t / (t + OTHER), 4), work_blocks=2 * n * BLOCKS, work_scores=2 * n * t, chars_in_256=round(256 * S["val_chars"] / n)))
b = next(r for r in rows if r["V"] == 4096)
for r in rows: r["work_rel"] = round((r["work_blocks"] + r["work_scores"]) / (b["work_blocks"] + b["work_scores"]), 3); print(r)
g = dict(V=50257, table=50257 * d, share=round(50257 * d / (50257 * d + OTHER), 3))
tk = C.tokenizer(); t = lambda s: [tk.encode(s).ids, [tk.decode([i], skip_special_tokens=False) for i in tk.encode(s).ids]]
special = {s: t(s) for s in ("The end.<|endoftext|>", "Hi<|user|>", "<|endoftext|>")}
off = C.tokenizer().from_file(C.TOKENIZER); off.encode_special_tokens = True; special["as plain text: The end.<|endoftext|>"] = [off.encode("The end.<|endoftext|>").ids, off.encode("The end.<|endoftext|>").tokens]
print(g, json.dumps(special, ensure_ascii=False), OTHER, BLOCKS)
json.dump(dict(rows=rows, gpt2_size=g, other=OTHER, blocks=BLOCKS, special=special, val_chars=S["val_chars"]), open(os.path.join(H, "out/vocab_robin.json"), "w"), indent=1, ensure_ascii=False)
