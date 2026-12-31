"""One SFT row shown whole (lesson 16, section 1): the toy row and one Dolly row, as stored, rendered with sparrow's
plain-text chat template, cut into sparrow's tokens, with the loss mask (1 on the answer and the closing <eot>).
Also Dolly's rows per category, and the whole toy arm's share of tokens that get loss.
Output: lesson/out/l16_row.json.  usage: l16_row.py"""
import json, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world")); sys.path.insert(0, HERE)
import tokenizer as T, l16_task as K

tok = T.load()


def render(prompt, answer):
    """Token pieces and mask, exactly as l16_sft.encode_row builds them."""
    pi, ai = [T.EOT] + tok.encode(prompt).ids, tok.encode(answer).ids + [T.EOT]
    ids = pi + ai; mask = [0] * len(pi) + [1] * len(ai)
    return dict(pieces=[tok.decode([i]) if i != T.EOT else "<|endoftext|>" for i in ids], mask=mask,
                tokens=len(ids), graded=sum(mask), prompt_tokens=len(pi), answer_tokens=len(ai))


def main():
    arm = [json.loads(x) for x in open(os.path.join(K.L16, "sft", "correct.jsonl"))]
    toy = next(r for r in arm if r["prompt"].startswith("User: What is") and "carry 1" in r["answer"] and len(str(r["a"])) == 3 and len(str(r["b"])) == 3)
    dolly = [json.loads(x) for x in open(os.path.join(K.L16, "dl", "dolly", "databricks-dolly-15k.jsonl"))]
    d = next(r for r in dolly if r["instruction"] == "Are lilies safe for cats?")
    tot = graded = 0
    for r in arm:
        x = render(r["prompt"], r["answer"]); tot += x["tokens"]; graded += x["graded"]
    out = dict(toy=dict(row=toy, messages=[{"role": "user", "content": K.TEMPLATES[0].format(A=K.sp(toy["a"]), B=K.sp(toy["b"]))},
                                         {"role": "assistant", "content": toy["answer"].lstrip("\n")}], **render(toy["prompt"], toy["answer"])),
               dolly=dict(row=d, **render("User: " + d["instruction"] + "\nAssistant:", " " + d["response"])),
               dolly_n=len(dolly), dolly_cat=collections.Counter(r["category"] for r in dolly).most_common(),
               dolly_with_context=sum(1 for r in dolly if r["context"].strip()),
               arm_tokens=tot, arm_graded=graded)
    json.dump(out, open(os.path.join(HERE, "out", "l16_row.json"), "w"), indent=1, ensure_ascii=False)
    print(out["toy"]["tokens"], out["toy"]["graded"], out["dolly"]["tokens"], out["dolly"]["graded"], tot, graded, round(graded / tot, 3))


if __name__ == "__main__":
    main()
