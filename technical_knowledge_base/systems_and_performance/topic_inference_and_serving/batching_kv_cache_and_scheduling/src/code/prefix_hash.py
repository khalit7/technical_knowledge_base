"""prefix_hash.py: vLLM 0.35's prefix-cache names on the shared prompt workload, recomputed by hand (lesson 4, CPU only).

A full block of 64 tokens is named by hashing (the previous block's name, its own 64 token ids, extra keys), so a name
stands for the whole prefix up to that block. vLLM 0.35.0 does exactly this with SHA-256 over a pickle of the tuple
(vllm/v1/core/kv_cache_utils.py, hash_block_tokens; the first block's parent is a fixed seed, NONE_HASH, hashed from
"vllm-none-hash"; extra keys are None for plain text requests).

  <venv>/bin/python prefix_hash.py         writes ../out/prefix_hash.json
"""
import hashlib, json, os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S

BS = 64


def sha256(x):                                       # vllm/utils/hashing.py: SHA-256 of the pickled object
    return hashlib.sha256(pickle.dumps(x, protocol=pickle.HIGHEST_PROTOCOL)).digest()


def block_names(ids, extra=None):
    parent, names = sha256("vllm-none-hash"), []     # NONE_HASH: the first block's parent
    for i in range(len(ids) // BS):                  # full blocks only: a partly filled last block gets no name
        parent = sha256((parent, tuple(ids[i * BS:(i + 1) * BS]), extra))
        names.append(parent.hex()[:8])
    return names


def lookup(cached, names, n_tokens):
    """Blocks a new request can reuse: walk its names from the start, stop at the first miss, and never cover the
    prompt's last token (it must be computed to give the logits for the first answer token)."""
    hit = 0
    for name in names[: (n_tokens - 1) // BS]:
        if name not in cached:
            break
        hit += 1
    return hit


if __name__ == "__main__":
    sp = json.load(open(os.path.join(WORLD, "workloads", "shared_prompt.json")))
    tok = S.tokenizer(S.MODEL_7B)

    def ids(q, system=sp["system"]):
        t = tok.apply_chat_template([{"role": "system", "content": system}, {"role": "user", "content": q}],
                                    add_generation_prompt=True, tokenize=False)
        return tok(t, add_special_tokens=False)["input_ids"]
    qs = [q["prompt"] for q in sp["questions"]]
    a, b = ids(qs[0]), ids(qs[1])
    na, nb = block_names(a), block_names(b)
    same = next(i for i, (x, y) in enumerate(zip(na, nb)) if x != y) if na[: len(nb)] != nb[: len(na)] else min(len(na), len(nb))
    first_diff_token = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
    lens = [len(ids(q)) for q in qs]
    allids = [ids(q) for q in qs]
    common_all = next(i for i in range(min(map(len, allids))) if len({x[i] for x in allids}) > 1)   # same start in every question
    hits = [lookup(set(na), block_names(ids(q)), len(ids(q))) for q in qs[1:]]
    # one changed token near the start (a date in the first line of the system prompt): every later block misses
    changed = ids(qs[1], system=sp["system"].replace(sp["system"].split()[0], sp["system"].split()[0] + " (2026-12-20)", 1))
    hits_changed = lookup(set(na), block_names(changed), len(changed))
    out = {"block_tokens": BS, "system_tokens_world": sp["system_tokens"],
           "prompt_tokens": {"q0": len(a), "q1": len(b), "min": min(lens), "max": max(lens),
                             "mean": round(sum(lens) / len(lens), 1)},
           "first_differing_token_q0_q1": first_diff_token, "tokens_shared_by_all_questions": common_all, "full_blocks_q0": len(na), "full_blocks_q1": len(nb),
           "shared_block_names_q0_q1": same, "names_q0_first4": na[:4], "names_q0_last2": na[-2:], "names_q1_last2": nb[-2:],
           "hit_blocks_after_q0": {"min": min(hits), "max": max(hits)},
           "hit_tokens_after_q0": {"min": min(hits) * BS, "max": max(hits) * BS},
           "share_of_prompt_from_cache_mean": round(sum(h * BS / n for h, n in zip(hits, lens[1:])) / len(hits), 4),
           "hits_if_a_date_is_added_to_the_first_line": hits_changed,
           "names": {"q0": na, "q1": nb, "q1_dated": block_names(changed)}}
    os.makedirs(os.path.join(HERE, "..", "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "..", "out", "prefix_hash.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
