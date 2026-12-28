"""Lesson 5, section 3: the world's text_hash on three short texts, and the expected number of colliding pairs
n(n-1)/2 * 2^-b for the pages reaching the dedup stage (n from out/l5_pool.json) and for 10^10 documents.
Writes lesson/out/l5_hash.json. usage: python3 l5_hash.py"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../../src/world"))
from pipeline.exact_dedup import text_hash
n = json.load(open(os.path.join(HERE, "out/l5_pool.json")))["stage"]["input"]
out = {"examples": [[s, text_hash(s)] for s in ["Terms of Service", "terms  of\nservice", "Terms of Services"]],
       "stage_n": n, "pairs": n * (n - 1) // 2, "expected": {b: n * (n - 1) / 2 * 2.0 ** -b for b in (32, 64, 128, 160)},
       "web_1e10": {b: 1e10 * (1e10 - 1) / 2 * 2.0 ** -b for b in (64, 128)}}
json.dump(out, open(os.path.join(HERE, "out/l5_hash.json"), "w"), indent=1); print(out)
