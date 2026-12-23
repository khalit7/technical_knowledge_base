"""greedy.py: the Instruct guest's generations again, with true greedy decoding (lesson 2, round 1 fix, CPU).

The old page's ten-settings run (src/spread/repro_mmlu_knobs.py) called model.generate(do_sample=False) without
overriding Qwen2.5-0.5B-Instruct's generation_config.json, which sets repetition_penalty 1.1: a token already in the
prompt or the reply has its score divided (or multiplied, if negative) by 1.1, so the "greedy" reply was not the
most probable token at each step. This script sets repetition_penalty=1.0 (and no top-k, top-p or temperature), so
each generated token is the most probable one. Same 200 items and prompts as guest.py and the old run.

Readings (Instruct model, 0-shot, the original MMLU prompt p0):
  plain6    p0 as plain text, 6 new tokens                                   (old c6)
  instr6    p0 with "Answer:" replaced by "Answer with only the letter.", in the chat template, 6 tokens (old c9)
  nosys6    p0 in the chat markers but with no system message, 6 tokens    (isolates the default system message)
  chat6     p0 in the chat template (default system message), 6 tokens     (the strict parser reads only the start)
  chat96    p0 in the chat template, 96 tokens                             (old c7; for the lenient parser)
  letter0, letter5  log-probabilities of " A".." D" after p0 (0 or 5 shots), so both models' letter readings come
                    from December runs (a forward pass has no decoding settings, so the penalty never applied to them)
Batches of 8 prompts, left-padded with an attention mask. Stops at DEADLINE_S seconds (env), keeping finished readings.

  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/inference/venv/bin/python greedy.py <mmlu dir> <out.json>
"""
import json, os, sys, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
mdir, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], mdir, "200", "/dev/null"]
src = open(os.path.join(HERE, "guest.py")).read()
ns = {"__file__": os.path.join(HERE, "guest.py"), "__name__": "guest_items"}
exec(src[:src.index("def run(")], ns)          # the items, p_orig and the formats, exactly as guest.py builds them
items, p_orig = ns["items"], ns["p_orig"]
torch.set_num_threads(4)
MID = "Qwen/Qwen2.5-0.5B-Instruct"
tok = AutoTokenizer.from_pretrained(MID)
tok.padding_side = "left"
model = AutoModelForCausalLM.from_pretrained(MID, dtype=torch.float32).eval()
print("generation_config repetition_penalty:", model.generation_config.repetition_penalty, flush=True)
DEADLINE = float(os.environ.get("DEADLINE_S", "1e9"))
t0 = time.time()
LT = [tok.encode(" " + x)[0] for x in "ABCD"]


def chat(user, system=True):
    if system:
        return tok.apply_chat_template([{"role": "user", "content": user}], tokenize=False, add_generation_prompt=True)
    return f"<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"


@torch.no_grad()
def gen(prompts, n, special):
    out = []
    for i in range(0, len(prompts), 8):
        enc = tok(prompts[i:i + 8], return_tensors="pt", padding=True, add_special_tokens=special)
        o = model.generate(**enc, max_new_tokens=n, do_sample=False, repetition_penalty=1.0, temperature=None,
                           top_p=None, top_k=None, pad_token_id=tok.eos_token_id)
        out += tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
    return out


@torch.no_grad()
def letters(prompt):
    ids = tok(prompt, return_tensors="pt").input_ids
    lp = torch.log_softmax(model(ids).logits[0, -1].float(), -1)
    return [round(float(lp[t]), 4) for t in LT]


p0 = [p_orig(s, q, ch, 0) for s, q, ch, g in items]
res = {"model": MID, "decoding": "greedy, repetition_penalty 1.0, batches of 8 left-padded", "g": [g for *_, g in items],
       "torch": torch.__version__, "transformers": __import__("transformers").__version__, "wall_s": {}}
plan = [("plain6", lambda: gen(p0, 6, True)),
        ("instr6", lambda: gen([chat(p[:-len("Answer:")] + "Answer with only the letter.") for p in p0], 6, False)),
        ("chat6", lambda: gen([chat(p) for p in p0], 6, False)),
        ("nosys6", lambda: gen([chat(p, False) for p in p0], 6, False)),
        ("letter0", lambda: [letters(p) for p in p0]),
        ("chat96", lambda: gen([chat(p) for p in p0], 96, False)),
        ("letter5", lambda: [letters(p_orig(s, q, ch, 5)) for s, q, ch, g in items])]
for name, f in plan:
    if time.time() - t0 > DEADLINE:
        print("deadline: skipped", name, flush=True); continue
    t1 = time.time(); res[name] = f(); res["wall_s"][name] = round(time.time() - t1, 1)
    print(name, res["wall_s"][name], "s", flush=True)
    json.dump(res, open(OUT, "w"), indent=0)
print("done", round(time.time() - t0, 1), flush=True)
