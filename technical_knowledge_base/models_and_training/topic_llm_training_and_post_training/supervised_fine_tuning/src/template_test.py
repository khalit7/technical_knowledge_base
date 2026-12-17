"""template_test.py: robin-sft served with templates other than the one it was trained on. The 200 held-out prompts,
4 answers each at temperature 0.8 with evaluate.py's seeds, the same word check; only the prompt's layout changes.
GPU:  sh ../../../../../.claude/skills/explainer-page/scripts/gpu.sh ... or under the bench lock: $P template_test.py
Writes out/template_test.json."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C  # noqa: E402

LAYOUTS = {
    "trained: <|user|>Words: ...<|assistant|>": lambda w: [C.USER] + C.encode(C.prompt_text(w)) + [C.ASSISTANT],
    "no <|assistant|>: <|user|>Words: ...": lambda w: [C.USER] + C.encode(C.prompt_text(w)),
    "plain-text markers: User: Words: ...\\nAssistant:": lambda w: C.encode("User: " + C.prompt_text(w) + "\nAssistant:"),
    "no markers: Words: ...\\n": lambda w: C.encode(C.prompt_text(w) + "\n"),
}


def main():
    words = json.load(open(os.path.join(C.RUNS, "splits.json")))["heldout_words"]
    m = C.load("robin-sft")
    res = {"checkpoint": "robin-sft", "temperature": 0.8, "samples_per_prompt": 4, "n_prompts": len(words), "layouts": {}}
    for name, f in LAYOUTS.items():
        t0 = time.time()
        prompts, meta = [], []
        for p, w in enumerate(words):
            for k in range(4):
                prompts.append(f(w)); meta.append((p, k))
        outs = C.sample(m, prompts, temperature=0.8, seeds=[1000 * p + k for p, k in meta])
        a3 = wu = ended = 0
        for (p, k), ids in zip(meta, outs):
            u, al = C.word_score(words[p], C.story_of(ids)); wu += u; a3 += al; ended += int(ids[-1] == C.END)
        n = len(outs)
        res["layouts"][name] = {"all_three": round(a3 / n, 4), "word_use": round(wu / n, 4), "ended_with_end": round(ended / n, 4),
                                "example": C.story_of(outs[0])[:160]}
        print(name, res["layouts"][name], round(time.time() - t0, 1), "s", flush=True)
    json.dump(res, open(os.path.join(HERE, "out/template_test.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
