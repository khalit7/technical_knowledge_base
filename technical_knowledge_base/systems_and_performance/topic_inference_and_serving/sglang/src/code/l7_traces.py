"""l7_traces.py: the request traces lesson 7 replays on both engines, built from the world's workload files as exact token ids.

  conversations()  16 conversations of 4 turns under one 300-token system prompt (the first 300 tokens of the shared
                   prompt workload's help-desk rules), user turns from the chat workload, assistant turns fixed in advance
                   (40 to 120 tokens of oasst1 answer text from the edit workload), so both engines see identical prompts.
                   Sent turn by turn across conversations (every turn 1, then every turn 2, ...): 64 requests.
  documents(n, seed)  questions about 8 documents of exactly 1,000 tokens (the long-document workload's texts, cut),
                   each "<document>\n\nQuestion: <chat prompt>"; n questions in a seeded shuffled order.
Every prompt is the 7B's chat template as ids (l7_lib.chat_ids, checked against apply_chat_template).
"""
import json, os, random
import l7_lib as L

WL = os.path.join(L.WORLD, "workloads")
SYS_TOKENS = 300
DOC_TOKENS = 1000


def _rows(name):
    return [json.loads(x) for x in open(os.path.join(WL, name))]


def system_ids():
    d = json.load(open(os.path.join(WL, "shared_prompt.json")))
    return L.enc(d["system"])[:SYS_TOKENS]


def conversations(n_conv=16, turns=4, seed=7):
    rng = random.Random(seed)
    users = [r["prompt"] for r in _rows("chat.jsonl")]
    answers = []
    for r in _rows("edit.jsonl"):
        body = r["prompt"].split("\n\n", 1)[1]
        answers.append(L.enc(body))
    sysm = {"role": "system", "ids": system_ids()}
    convs = []
    k = 0
    for c in range(n_conv):
        msgs, reqs = [sysm], []
        for t in range(turns):
            msgs = msgs + [{"role": "user", "content": users[k % len(users)]}]
            reqs.append({"prompt_ids": L.chat_ids(msgs), "max_tokens": 8, "tag": f"conv{c}-turn{t + 1}"})
            a = answers[k % len(answers)][:rng.randint(40, 120)]
            msgs = msgs + [{"role": "assistant", "ids": a}]
            k += 1
        convs.append(reqs)
    return [convs[c][t] for t in range(turns) for c in range(n_conv)]


def doc_ids():
    return [L.enc(r["prompt"])[:DOC_TOKENS] for r in _rows("long_document.jsonl")]


def documents(n, seed, max_tokens=8):
    docs = doc_ids()
    qs = [r["prompt"] for r in _rows("chat.jsonl")]
    rng = random.Random(seed)
    items = [(i % len(docs), i) for i in range(n)]
    rng.shuffle(items)
    sysm = {"role": "system", "content": "You are a helpful assistant."}
    out = []
    for d, i in items:
        u = docs[d] + L.enc("\n\nQuestion: " + qs[i % len(qs)])
        out.append({"prompt_ids": L.chat_ids([sysm, {"role": "user", "ids": u}]), "max_tokens": max_tokens,
                    "tag": f"doc{d}-q{i}"})
    return out


if __name__ == "__main__":
    cv = conversations()
    print("conversations:", len(cv), "requests; prompt tokens", min(len(r["prompt_ids"]) for r in cv), "to",
          max(len(r["prompt_ids"]) for r in cv))
    ds = documents(96, 1)
    print("documents:", len(ds), "requests; prompt tokens", min(len(r["prompt_ids"]) for r in ds), "to",
          max(len(r["prompt_ids"]) for r in ds))
