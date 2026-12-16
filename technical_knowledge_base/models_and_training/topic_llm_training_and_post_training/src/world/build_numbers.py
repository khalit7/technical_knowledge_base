"""build_numbers.py: write numbers.json (every number a lesson may quote, each group with its source file) and figdata.js
(the small data the shared figures draw: curves, token pieces, the lesson-0 samples), from the run logs in runs/.

  python build_numbers.py          # CPU, a few seconds (the unigram floor reads train.bin)
check_world.py rebuilds both in memory and fails if the files on disk differ, then checks them against the checkpoints.
"""
import json, math, os

import numpy as np

import common as C

CHAIN = ["robin-base", "robin-sft", "robin-dpo", "robin-grpo"]


def rj(name):
    p = os.path.join(C.RUNS, name)
    return json.load(open(p)) if os.path.exists(p) else None


def floors():
    """Loss floors on the validation tokens (nats per token): uniform over the 4,096 real tokens, and the unigram model
    (each token's frequency in train.bin, add-one smoothed)."""
    tr, va = C.load_bin("train"), C.load_bin("val")
    cnt = np.bincount(np.asarray(tr), minlength=C.BASE_VOCAB).astype(np.float64) + 1
    p = cnt / cnt.sum()
    vc = np.bincount(np.asarray(va), minlength=C.BASE_VOCAB)
    return {"uniform": round(math.log(C.BASE_VOCAB), 5), "unigram": round(float(-(vc * np.log(p)).sum() / vc.sum()), 5)}


def build():
    ds, sp = rj("data_stats.json"), rj("splits.json")
    N = {"about": "Canonical numbers of the LLM training course's running world (README.md). Written by build_numbers.py from "
                  "the run logs in runs/; checked by check_world.py. Quote from here; round in prose, never here. "
                  "Each group names its source in _source. Losses are mean next-token cross-entropy in nats per token. "
                  "Times are rough (shared machine, one RTX 5090)."}
    lad = {}
    for s, cfg in C.LADDER.items():
        g = C.n_params(s)
        lad[s] = cfg | {"params": g["total"], "non_embedding": g["non_embedding"], "embedding": g["embedding"], "position": g["position"]}
    N["ladder"] = lad | {"_source": "common.py LADDER and tiny_gpt.py (calculated: parameter counts of the built models, tied embeddings counted once)",
                         "vocab": C.VOCAB, "context": C.CTX}
    N["tokenizer"] = {"_source": "common.py; ../../../topic_llm_architecture/src/data/tokenizer.json", "bpe_tokens": C.BASE_VOCAB,
                      "chat_ids": {"<|user|>": C.USER, "<|assistant|>": C.ASSISTANT, "<|end|>": C.END}, "endoftext_id": C.EOT,
                      "padded_vocab": C.VOCAB}
    N["data"] = {"_source": "runs/data_stats.json, runs/splits.json (prepare.py)",
                 "train_tokens": ds["train"]["tokens"], "train_sha256": ds["train"]["sha256"], "val_tokens": ds["val"]["tokens"],
                 "val_sha256": ds["val"]["sha256"], "shard_tokens": [s["tokens"] for s in ds["train"]["shards"]],
                 "instruct_examples": sp["file_examples"], "instruct_with_words": sp["with_words"], "instruct_fit_context": sp["fit_context"],
                 "heldout_prompts": len(sp["heldout"]), "train_pool": len(sp["train"]),
                 "gold_word_use": sp["gold_word_use"], "gold_all_three": sp["gold_all_three"],
                 "answer_tokens_mean": ds["instruct"]["story_tokens_mean"]}
    if os.path.exists(os.path.join(C.DATA, "train.bin")):
        N["floors"] = floors() | {"_source": "data/train.bin, data/val.bin (build_numbers.floors; deterministic)"}
    b = rj("robin-base.json")
    if b:
        rows = b["rows"]; tps = sorted(r["tok_per_s"] for r in rows[1:])
        N["robin_base"] = {"_source": "runs/robin-base.json (train.py)", "params": b["params"], "steps": b["config"]["steps"],
                           "tokens": b["config"]["tokens"], "tokens_per_step": b["config"]["tokens_per_step"],
                           "tokens_per_param": round(b["config"]["tokens"] / b["params"], 2), "peak_lr": b["config"]["peak_lr"],
                           "warmup": b["config"]["warmup"], "init_heldout_loss": round(b["init_heldout_loss"], 5),
                           "final_train_loss": rows[-1]["loss"], "final_heldout_loss": b["final_heldout_loss"],
                           "heldout_loss_by_tokens": {str(e["tokens"]): e["heldout_loss"] for e in b["evals"]},
                           "weights_sha256": b.get("weights_sha256"), "peak_mem_gb": b["peak_mem_gb"],
                           "rough_wall_s": b["wall_s"], "rough_tok_per_s_median": tps[len(tps) // 2],
                           "approx_train_flops": float(f'{6 * b["params"] * b["config"]["tokens"]:.3g}')}
    s = rj("robin-sft.json")
    if s:
        N["robin_sft"] = {"_source": "runs/robin-sft.json (sft.py)", "init": s["init"], "examples": s["config"]["examples"],
                          "answer_tokens": s["config"]["answer_tokens"], "epochs": s["config"]["epochs"], "steps": s["config"]["steps"],
                          "batch": s["config"]["batch"], "lr": s["config"]["lr"], "first_loss": s["rows"][0]["loss"],
                          "final_loss": s["rows"][-1]["loss"], "heldout_answer_loss": s["heldout_answer_loss"],
                          "chat_row_norms_before": s["chat_row_norms_before"], "chat_row_norms_after": s["chat_row_norms_after"],
                          "weights_sha256": s["weights_sha256"], "rough_wall_s": s["wall_s"]}
    p = rj("dpo_pairs.json")
    if p:
        N["dpo_pairs"] = {k: p[k] for k in ("policy", "temperature", "prompts", "pairs", "decided_by", "chosen_all_three", "rejected_all_three")} | \
            {"_source": "runs/dpo_pairs.json (dpo.py pairs)"}
    d = rj("robin-dpo.json")
    if d:
        N["robin_dpo"] = {"_source": "runs/robin-dpo.json (dpo.py train)", "init": d["init"], "beta": d["config"]["beta"],
                          "lr": d["config"]["lr"], "steps": d["config"]["steps"], "pairs": d["config"]["pairs"],
                          "first_row": d["rows"][0], "final_row": d["rows"][-1], "weights_sha256": d["weights_sha256"],
                          "rough_wall_s": d["wall_s"]}
    g = rj("robin-grpo.json")
    if g:
        rw = g["rows"]; k = 10
        N["robin_grpo"] = {"_source": "runs/robin-grpo.json (grpo.py)", "init": g["init"], "steps": g["config"]["steps"],
                           "prompts_per_step": g["config"]["prompts"], "group": g["config"]["group"], "beta": g["config"]["beta"],
                           "lr": g["config"]["lr"], "answers_sampled": g["config"]["steps"] * g["config"]["prompts"] * g["config"]["group"],
                           "reward_first10": round(sum(r["reward"] for r in rw[:k]) / k, 4),
                           "reward_last10": round(sum(r["reward"] for r in rw[-k:]) / k, 4),
                           "kl_last10": round(sum(r["kl"] for r in rw[-k:]) / k, 5),
                           "answer_tokens_first10": round(sum(r["answer_tokens"] for r in rw[:k]) / k, 1),
                           "answer_tokens_last10": round(sum(r["answer_tokens"] for r in rw[-k:]) / k, 1),
                           "weights_sha256": g["weights_sha256"], "rough_wall_s": g["wall_s"]}
    ck = {}
    for c in CHAIN:
        e = rj(f"eval_{c}.json")
        if e:
            ck[c] = {k: e[k] for k in ("heldout_loss", "word_use", "all_three", "answer_tokens", "ended")}
            ck[c]["lesson0"] = [x["text"] for x in e["lesson0"]["samples"]]
            ck[c]["lesson0_words_used"] = [x["words_used"] for x in e["lesson0"]["samples"]]
            if "lesson0_plain" in e:
                ck[c]["lesson0_plain"] = [x["text"] for x in e["lesson0_plain"]["samples"]]
    if ck:
        N["checkpoints"] = ck | {"_source": "runs/eval_<checkpoint>.json (evaluate.py): 200 held-out prompts x 4 samples, temperature 0.8; "
                                            "heldout_loss on all of TinyStories validation; lesson0: the prompt 'Words: dog, ball, happy', seeds 0-2"}
    dt = rj("determinism.json")
    if dt:
        N["determinism"] = {k: v for k, v in dt.items() if k != "about"} | {"_source": "runs/determinism.json"}
    gc = rj("guest_load_check.json")
    if gc:
        N["guest"] = gc | {"_source": "runs/guest_load_check.json (guest_check.py)"}
    walls = {n_: r["wall_s"] for n_, r in (("robin-base", b), ("robin-sft", s), ("robin-dpo", d), ("robin-grpo", g)) if r}
    for c in CHAIN:
        e = rj(f"eval_{c}.json")
        if e:
            walls["eval " + c] = e["wall_s"]
    N["gpu_time_rough_s"] = walls | {"_source": "wall_s in each run log (rough; DPO pair sampling not included)"}
    return N


def figdata(N):
    b = rj("robin-base.json")
    F = {"order": [c for c in CHAIN if c in N.get("checkpoints", {})], "floors": {k: v for k, v in N.get("floors", {}).items() if not k.startswith("_")}}
    if b:
        rows = b["rows"]; step = max(1, len(rows) // 150)
        F["curves"] = {"robin-base": {"train": [[r["tokens"], r["loss"]] for r in rows[::step]] + ([[rows[-1]["tokens"], rows[-1]["loss"]]] if (len(rows) - 1) % step else []),
                                      "heldout": [[0, round(b["init_heldout_loss"], 4)]] + [[e["tokens"], e["heldout_loss"]] for e in b["evals"]]}}
    piece = lambda ids: [{"t": C.decode([i], show_special=True), "id": i} for i in ids]
    F["tokens"] = {"prompt": piece(C.prompt_ids(["dog", "ball", "happy"]))}
    ck = N.get("checkpoints", {})
    if "robin-sft" in ck:
        F["tokens"]["answer"] = piece(C.encode(ck["robin-sft"]["lesson0"][0])[:80])
    F["lesson0"] = {c: {"text": ck[c]["lesson0"][0]} for c in F["order"]}
    return F


def dumps(N, F):
    return json.dumps(N, indent=1), "window.LTW_FIG=" + json.dumps(F, separators=(",", ":")) + ";\n"


if __name__ == "__main__":
    N = build(); F = figdata(N)
    a, f = dumps(N, F)
    open(os.path.join(C.HERE, "numbers.json"), "w").write(a)
    open(os.path.join(C.HERE, "figdata.js"), "w").write(f)
    print("numbers.json", len(a), "bytes; figdata.js", len(f), "bytes")
