#!/usr/bin/env python3
"""Lesson 0: one test, two ways of taking it. The 300 MMLU questions of world/runs (same seed, same first prompt), asked in two ways
that differ in the last sentence only: python3 mk_tasks.py <world task file mc.jsonl> <out.jsonl>. No model runs here."""
import json, sys

LETTER = "\n\nReply with the letter of the correct option only."
STEPS = "\n\nWork it out step by step. End with one line of the form \"Answer: X\", where X is the letter of the correct option."
with open(sys.argv[2], "w") as out:
    for t in map(json.loads, open(sys.argv[1])):
        if t["set"] != "mmlu" or t["cond"] != "letter0":
            continue
        text = t["messages"][0]["content"]
        assert text.endswith(LETTER)
        question = text[:-len(LETTER)]
        for way, last, limit in (("letter", LETTER, 4), ("steps", STEPS, 2048)):
            out.write(json.dumps(t | dict(id=f"l0-{t['item']}-{way}", cond=way, max_tokens=limit,
                                          messages=[{"role": "user", "content": question + last}]), ensure_ascii=False) + "\n")
